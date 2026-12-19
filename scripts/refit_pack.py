#!/usr/bin/env python3
"""Apply the accessory-fit recipe to a whole Source model pack.

Recipe (female civil-service packs, verified against renders):

  belt      radial offset fit onto the tunic — the band keeps its buckles and
            loops, but follows the body silhouette instead of standing off the
            waist like a plank (offset was up to 2.4 units = 6 cm).
  holster   radial offset fit per z-slice (the pouch spans ~10 units, so a
            single offset would tilt it) onto tunic + skirt, leaving 0.1 unit.
  headwear  lowered by 1.2 units and scaled to 0.96 in XY, so a cap/beret sits
            on the skull without hair and does not swallow the hair when the
            Hair bodygroup is on.

The reference for the shared files (`common/holster_*.smd`, one `belt.smd`
repeated in every department) is the *union* of every department's tunic and
skirt, so the shared assets cannot sink into any one variant.

Usage:
  python refit_pack.py --src /tmp/gr/female_01/female_01 --out /tmp/refit/female_01 \
      --report /tmp/refit_report.json
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import shutil
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refit_smd as R  # noqa: E402

SKIRT_CANDIDATES = ("native_f_skirt_pumps.smd", "native_f_skirt_boots.smd",
                    "native_f_pants.smd", "native_f_pants_in_boots.smd")
TUNIC_CANDIDATES = ("upper_long.smd", "upper_short.smd")


def sha(path):
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verts(path):
    lines = R.read_smd(path)
    return R.positions(lines, R.vertex_indices(lines))


def first_existing(base, names):
    for n in names:
        p = os.path.join(base, n)
        if os.path.exists(p):
            return p
    return None


def apply(smd, out_path, stats_holder, transform=None, wrap_args=None):
    lines = R.read_smd(smd)
    idx = R.vertex_indices(lines)
    pts = R.positions(lines, idx)
    if not len(pts):
        return None
    if wrap_args is not None:
        new, stats = R.wrap(pts, **wrap_args)
    else:
        new, stats = R.transform(pts, **transform)
    out_lines = R.write_positions(lines, idx, new)
    os.makedirs(os.path.dirname(os.path.abspath(out_path)), exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out_lines) + "\n")
    stats_holder.append({
        "file": os.path.basename(out_path),
        "sha1_before": sha(smd),
        "sha1_after": sha(out_path),
        **stats,
    })
    return stats



def _polar(pts):
    r = np.hypot(pts[:, 0], pts[:, 1])
    a = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360.0
    return r, a


def _ref_radius(p, ref, dz=1.2, da=6.0, slab=0.5):
    """Max reference radius around (z, angle) of every point of p (z-slabbed)."""
    r_ref, a_ref = _polar(ref)
    z_ref = ref[:, 2]
    r_p, a_p = _polar(p)
    z0 = float(z_ref.min())
    slabs = {}
    idx = np.floor((z_ref - z0) / slab).astype(int)
    order = np.argsort(idx)
    idx_sorted = idx[order]
    bounds = np.searchsorted(idx_sorted, np.arange(idx.max() + 2))
    out = np.full(len(p), np.nan)
    span = int(np.ceil(dz / slab)) + 1
    for i in range(len(p)):
        k = int(np.floor((p[i, 2] - z0) / slab))
        lo, hi = max(0, k - span), min(idx.max() + 1, k + span + 1)
        if hi <= lo:
            continue
        sel = order[bounds[lo]:bounds[hi]]
        if not len(sel):
            continue
        m = np.abs(z_ref[sel] - p[i, 2]) <= dz
        if not m.any():
            continue
        sel = sel[m]
        da_v = np.abs(((a_ref[sel] - a_p[i] + 180.0) % 360.0) - 180.0)
        ok = da_v <= da
        if ok.any():
            out[i] = r_ref[sel][ok].max()
    return out


def _ring_smooth(values, z, ang, rings=0.5, bins=60, iters=18, zpass=3):
    zb = np.floor((z - z.min()) / rings).astype(int)
    ab = np.floor(ang / 3.0).astype(int) % bins
    rows = int(zb.max()) + 1
    key = zb * bins + ab
    acc = np.zeros(rows * bins)
    cnt = np.zeros(rows * bins)
    np.add.at(acc, key, values)
    np.add.at(cnt, key, 1)
    m = (acc / np.maximum(cnt, 1)).reshape(rows, bins)
    for _ in range(iters):
        m = (np.roll(m, 1, 1) + 2.0 * m + np.roll(m, -1, 1)) / 4.0
    for _ in range(zpass):
        up = np.vstack([m[:1], m[:-1]])
        dn = np.vstack([m[1:], m[-1:]])
        m = (up + 2.0 * m + dn) / 4.0
    return m.reshape(-1)[key]


def expand_over_ref(pts, ref, margin=0.20, cap=0.8, iters=2, rings=1.0, bins=60,
                    ang_iters=20, z_iters=10):
    """Widen the shell where the reference (hair) sticks out of it.

    The offset is a smoothly varying radial field (angle x height), never a
    per-vertex clamp, so the surface stays smooth instead of getting striped.
    """
    out = pts.copy()
    for _ in range(iters):
        r, a = _polar(out)
        rr = _ref_radius(out, ref)
        need = np.where(np.isfinite(rr), rr + margin - r, 0.0)
        need = np.clip(need, 0.0, cap)
        if need.max() <= 0.02:
            break
        zb = np.floor((out[:, 2] - out[:, 2].min()) / rings).astype(int)
        ab = np.floor(a / (360.0 / bins)).astype(int) % bins
        rows = int(zb.max()) + 1
        acc = np.zeros(rows * bins)
        cnt = np.zeros(rows * bins)
        np.add.at(acc, zb * bins + ab, need)
        np.add.at(cnt, zb * bins + ab, 1)
        m = (acc / np.maximum(cnt, 1)).reshape(rows, bins)
        for _ in range(ang_iters):
            m = (np.roll(m, 1, 1) + 2.0 * m + np.roll(m, -1, 1)) / 4.0
        for _ in range(z_iters):
            up = np.vstack([m[:1], m[:-1]])
            dn = np.vstack([m[1:], m[-1:]])
            m = (up + 2.0 * m + dn) / 4.0
        m = np.maximum(m, 0.0)
        r = r + m.reshape(-1)[zb * bins + ab]
        out[:, 0] = np.cos(np.radians(a)) * r
        out[:, 1] = np.sin(np.radians(a)) * r
    return out



def _residual_poke(pts, ref, margin=0.1):
    r, _ = _polar(pts)
    rr = _ref_radius(pts, ref)
    d = np.where(np.isfinite(rr), rr + margin - r, -9.0)
    return float(d.max())


def expand_profile(pts, ref, margin=0.20, cap=1.2, iters=2, bins=60):
    """Widen the whole shell by one smoothed offset per angle."""
    out = pts.copy()
    for _ in range(iters):
        r, a = _polar(out)
        rr = _ref_radius(out, ref)
        need = np.clip(np.where(np.isfinite(rr), rr + margin - r, 0.0), 0.0, cap)
        if need.max() <= 0.02:
            break
        ab = np.floor(a / (360.0 / bins)).astype(int) % bins
        maxp = np.zeros(bins)
        np.maximum.at(maxp, ab, need)
        m = maxp.copy()
        for _ in range(40):
            m = (np.roll(m, 1) + 2.0 * m + np.roll(m, -1)) / 4.0
        m = np.maximum(m, maxp)
        m = np.minimum(m, 0.9)
        r = r + m[ab]
        out[:, 0] = np.cos(np.radians(a)) * r
        out[:, 1] = np.sin(np.radians(a)) * r
    return out


def _outer_poke(hat, ref):
    """How far the reference sticks out of the hat's outer surface (Source units)."""
    import check_hat_fit as C
    res = C.analyse(hat, {"ref": ref}, "ref")
    return res.get("poke_ref", {}).get("max", -9.0)


def clear_hair(pts, hair, margin=0.20, cap=0.8, limit=0.05):
    """No hair outside the hat: smooth widening, wider per-angle profile if needed."""
    out = expand_over_ref(pts, hair, margin=margin, cap=cap, iters=2)
    if _outer_poke(out, hair) > limit:
        out = expand_profile(out, hair, margin=margin, cap=0.9, iters=2)
    return out

def fit_bald_variant(pts, skull, margin=0.10, pull=None, floor=0.05, band=0.8,
                     band_frac=0.55, push=1.2):
    """Hat for a bare head: a single uniform scale about the head axis.

    A pure scale cannot fold, crease or self-intersect the shell, so the hat
    keeps its authored shape; the factor is the smallest one that makes the
    band clear the skull by `margin` everywhere.
    """
    s = 1.0
    for _ in range(8):
        q = pts * np.array([s, s, 1.0])
        r, _ = _polar(q)
        ref = _ref_radius(q, skull, dz=0.6, da=4.0)
        zrim = q[:, 2].min() + band
        need = [(ref[i] + margin) / r[i] for i in np.where((q[:, 2] <= zrim) & np.isfinite(ref))[0]
                if r[i] > 1e-6]
        if not need or max(need) <= 1.001:
            break
        s *= max(need)
    out = pts * np.array([s, s, 1.0])
    return out, {"scale": round(s, 4), "margin": margin}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, help="source pack folder (with department subfolders)")
    ap.add_argument("--out", required=True, help="output pack folder")
    ap.add_argument("--belt-margin", type=float, default=0.15)
    ap.add_argument("--belt-smooth", type=int, default=6)
    ap.add_argument("--holster-margin", type=float, default=0.1)
    ap.add_argument("--holster-z-step", type=float, default=2.0)
    ap.add_argument("--headwear-margin", type=float, default=0.35)
    ap.add_argument("--headwear-beret-xy", type=float, default=1.03)
    ap.add_argument("--headwear-zscale", type=float, default=1.18)
    ap.add_argument("--hair-shrink", type=float, default=0.82)
    ap.add_argument("--hair-floor", type=float, default=0.35)
    ap.add_argument("--hair-z0", type=float, default=65.5)
    ap.add_argument("--hair-z1", type=float, default=68.0)
    ap.add_argument("--hair-squash-z0", type=float, default=68.0)
    ap.add_argument("--hair-squash-factor", type=float, default=0.75)
    ap.add_argument("--hair-clear-margin", type=float, default=0.20)
    ap.add_argument("--hair-clear-cap", type=float, default=0.8)
    ap.add_argument("--bald-margin", type=float, default=0.10)
    ap.add_argument("--bald-pull", type=float, default=0.60)
    ap.add_argument("--bald-floor", type=float, default=0.05)
    ap.add_argument("--bald-crown", type=float, default=0.35)
    ap.add_argument("--report")
    args = ap.parse_args()

    src = os.path.abspath(args.src)
    out = os.path.abspath(args.out)
    if os.path.exists(out):
        shutil.rmtree(out)
    shutil.copytree(src, out)

    depts = [d for d in sorted(os.listdir(src))
             if os.path.isdir(os.path.join(src, d))
             and any(f.lower().endswith(".qc") for f in os.listdir(os.path.join(src, d)))]
    if not depts:
        print("no department folders with a .qc found", file=sys.stderr)
        return 1

    # union reference: tunic + skirt of every department
    ref_arrays = []
    for d in depts:
        for cands in (TUNIC_CANDIDATES, SKIRT_CANDIDATES):
            p = first_existing(os.path.join(src, d), cands)
            if p:
                ref_arrays.append(verts(p))
    ref = np.vstack(ref_arrays) if ref_arrays else np.zeros((0, 3))

    report = {"src": src, "out": out, "departments": depts,
              "reference_vertices": int(len(ref)), "files": []}
    holder = report["files"]

    # ---- belt (identical file copied into every department) -------------- #
    belt_done = set()
    for d in depts:
        p = os.path.join(src, d, "belt.smd")
        if not os.path.exists(p):
            continue
        key = sha(p)
        if key in belt_done:
            # same bytes in another department: copy the fitted result
            for prev, prev_stats in zip(report["files"], list(report["files"])):
                if prev.get("role") == "belt" and prev["sha1_before"] == key:
                    shutil.copyfile(prev["out_path"], os.path.join(out, d, "belt.smd"))
                    break
            continue
        stats = apply(p, os.path.join(out, d, "belt.smd"), holder,
                      wrap_args=dict(ref_pts=ref, margin=args.belt_margin,
                                     max_ref_radius=8.5, smooth_angle=args.belt_smooth,
                                     by_z=False))
        if stats is None:
            continue
        holder[-1].update({"role": "belt", "department": d, "out_path": os.path.join(out, d, "belt.smd")})
        belt_done.add(key)

    # ---- holsters (shared in common/) ------------------------------------- #
    common_src = os.path.join(src, "common")
    if os.path.isdir(common_src):
        for name in sorted(os.listdir(common_src)):
            if not name.startswith("holster_") or not name.lower().endswith(".smd"):
                continue
            stats = apply(os.path.join(common_src, name), os.path.join(out, "common", name), holder,
                          wrap_args=dict(ref_pts=ref, margin=args.holster_margin,
                                         max_ref_radius=9.5, smooth_angle=1, by_z=True,
                                         z_step=args.holster_z_step))
            if stats is None:
                continue
            holder[-1].update({"role": "holster", "department": "common",
                               "out_path": os.path.join(out, "common", name)})

    # ---- hair: slim what a cap covers, keep it outside the skull ---------- #
    hair_out = {}
    hair_files = []
    for d in depts:
        for name in sorted(os.listdir(os.path.join(src, d))):
            if "hair" in name.lower() and name.lower().endswith(".smd"):
                hair_files.append((d, name))
    if os.path.isdir(common_src):
        for name in sorted(os.listdir(common_src)):
            if "hair" in name.lower() and name.lower().endswith(".smd"):
                hair_files.append(("common", name))
    skull = verts(os.path.join(src, "common", "head.smd"))
    for d, name in hair_files:
        sp = os.path.join(src, d, name)
        tp = os.path.join(out, d, name)
        lines = R.read_smd(sp)
        idx = R.vertex_indices(lines)
        pts = R.positions(lines, idx)
        if not len(pts):
            continue
        slim, st1 = R.shrink_floored(pts, skull, args.hair_shrink, args.hair_floor,
                                     args.hair_z0, args.hair_z1)
        squash, st2 = R.squash_z(slim, args.hair_squash_z0, args.hair_squash_factor)
        out_lines = R.write_positions(lines, idx, squash)
        with open(tp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out_lines) + "\n")
        holder.append({"role": "hair", "department": d, "file": name,
                       "sha1_before": sha(sp), "sha1_after": sha(tp),
                       "out_path": tp, "shrink": st1, "squash": st2})
        hair_out[d] = tp

    # ---- headwear: two variants per hat ----------------------------------- #
    # hat_X.smd        -> fitted to the hair (headwear bodygroup index 1..3)
    # bald/hat_X.smd   -> fitted to the bare skull (index 4..6)
    # Same basenames, so the existing hat_*.vmt materials are reused and no new
    # materials have to be shipped.
    def qc_headwear_entries(dept):
        """studio entries of $bodygroup "headwear" as written in the QC."""
        for fname in sorted(os.listdir(os.path.join(src, dept))):
            if not fname.lower().endswith(".qc"):
                continue
            txt = open(os.path.join(src, dept, fname), encoding="utf-8").read()
            m = re.search(r'\$bodygroup\s+"headwear"\s*\{(.*?)\}', txt, re.S)
            if not m:
                continue
            return re.findall(r'studio\s+"([^"]+)"', m.group(1))
        return []

    hat_names = []
    for d in depts:
        ref_hair = hair_out.get(d) or hair_out.get("common")
        for name in qc_headwear_entries(d):
            base_name = os.path.basename(name)
            if not base_name.lower().endswith(".smd"):
                continue
            if not os.path.exists(os.path.join(src, d, base_name)):
                continue
            name = base_name
            low = name.lower()
            sp = os.path.join(src, d, name)
            lines = R.read_smd(sp)
            idx = R.vertex_indices(lines)
            pts = R.positions(lines, idx)
            if not len(pts):
                continue
            hat_names.append(name)

            # --- variant A: on the hair ---
            refs = [skull]
            if ref_hair:
                refs.append(verts(ref_hair))
            wrapped, st = R.wrap_graded(pts, np.vstack(refs), args.headwear_margin,
                                        upto=1.0, max_ref_radius=9.5, smooth_angle=2,
                                        only_out=True)
            zmin = float(wrapped[:, 2].min())
            k = args.headwear_zscale if ("cap" in low or "beret" in low) else 1.0
            xy = args.headwear_beret_xy if "beret" in low else 1.0
            final, st2 = R.transform(wrapped, (0, 0, 0), (xy, xy, k), (0.0, 0.0, zmin))
            if ref_hair:
                # measured in the final pose, after the crown is stretched
                final = clear_hair(final, refs[-1], margin=args.hair_clear_margin,
                                   cap=args.hair_clear_cap)
            tp = os.path.join(out, d, name)
            out_lines = R.write_positions(lines, idx, final)
            with open(tp, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(out_lines) + "\n")
            holder.append({"role": "headwear", "variant": "hair", "department": d,
                           "file": name, "out_path": tp,
                           "sha1_before": sha(sp), "sha1_after": sha(tp),
                           "wrap": st, "zscale": st2, "zscale_factor": k, "xy": xy})

            # --- variant B: on the bare skull ---
            bw, bst = fit_bald_variant(pts, skull, margin=args.bald_margin,
                                       pull=args.bald_pull, floor=args.bald_floor)
            zmin_b = float(bw[:, 2].min())
            clear = float(bw[:, 2].max() - skull[:, 2].max())
            # the crown lift exists only to clear the hair; a bare head needs none
            kb = 1.0
            if clear < args.bald_crown:
                span = float(bw[:, 2].max()) - zmin_b
                kb *= max(1.0, (args.bald_crown + 0.05 - clear) / max(span, 1e-6) + 1.0)
            bw2, bst2 = R.transform(bw, (0, 0, 0), (1.0, 1.0, kb), (0.0, 0.0, zmin_b))
            bp = os.path.join(out, d, "bald", name)
            os.makedirs(os.path.dirname(bp), exist_ok=True)
            out_lines = R.write_positions(lines, idx, bw2)
            with open(bp, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(out_lines) + "\n")
            holder.append({"role": "headwear-bald", "variant": "bald", "department": d,
                           "file": "bald/" + name, "out_path": bp,
                           "sha1_before": sha(sp), "sha1_after": sha(bp),
                           "wrap": bst, "zscale": bst2, "zscale_factor": kb})

    # ---- QC + BODYGROUPS.json: register the bald variants ------------------ #
    seen = []
    for name in hat_names:
        if name not in seen:
            seen.append(name)
    for d in depts:
        for fname in sorted(os.listdir(os.path.join(out, d))):
            if not fname.lower().endswith(".qc"):
                continue
            qp = os.path.join(out, d, fname)
            txt = open(qp, encoding="utf-8").read()
            if "bald/hat_" in txt:
                continue
            m = re.search(r'(\$bodygroup\s+"headwear"\s*\{)(.*?)(\})', txt, re.S)
            if not m:
                continue
            body = m.group(2)
            stripped = body.rstrip()
            tail = body[len(stripped):]
            extra = "".join('\n studio "bald/%s"' % n for n in seen)
            txt = txt[:m.start(2)] + stripped + extra + "\n" + txt[m.start(2) + len(body):]
            open(qp, "w", encoding="utf-8", newline="\n").write(txt)
            holder.append({"role": "qc-bodygroup", "department": d, "file": fname,
                           "change": "headwear: +3 entries (bald variants, indices 4..6)"})
        jp = os.path.join(out, d, "BODYGROUPS.json")
        if os.path.exists(jp):
            data = json.load(open(jp, encoding="utf-8"))
            changed = False
            for bg in data.get("bodygroups", []):
                if bg.get("name") != "headwear":
                    continue
                have = {st.get("file") for st in bg["states"]}
                for n in seen:
                    if "bald/" + n in have:
                        continue
                    base = os.path.splitext(n)[0]
                    label = None
                    for st in bg["states"]:
                        if st.get("file") == n:
                            label = st.get("label")
                    bg["states"].append({"index": len(bg["states"]),
                                         "file": "bald/" + n,
                                         "label": (label + " (bald)") if label else (base + " (bald)")})
                    changed = True
            if changed:
                json.dump(data, open(jp, "w", encoding="utf-8"), indent=2, ensure_ascii=False)
                open(jp, "a", encoding="utf-8").write("\n")
                holder.append({"role": "bodygroups-json", "department": d,
                               "file": "BODYGROUPS.json",
                               "change": "headwear: +3 states (bald variants, indices 4..6)"})

    blob = json.dumps(report, indent=2, ensure_ascii=False)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            fh.write(blob)
    summary = {}
    for f in report["files"]:
        summary.setdefault(f["role"], 0)
        summary[f["role"]] += 1
    print(json.dumps({"files_fixed": len(report["files"]), "by_role": summary,
                      "report": args.report}, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
