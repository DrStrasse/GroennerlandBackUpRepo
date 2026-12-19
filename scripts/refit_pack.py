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

    # ---- headwear: enclose the (fitted) hair, lift the crown --------------- #
    for d in depts:
        ref_hair = hair_out.get(d) or hair_out.get("common")
        for name in sorted(os.listdir(os.path.join(src, d))):
            low = name.lower()
            if not low.endswith(".smd") or not (low.startswith("hat_") or "beret" in low):
                continue
            sp = os.path.join(src, d, name)
            tp = os.path.join(out, d, name)
            lines = R.read_smd(sp)
            idx = R.vertex_indices(lines)
            pts = R.positions(lines, idx)
            if not len(pts):
                continue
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
            out_lines = R.write_positions(lines, idx, final)
            with open(tp, "w", encoding="utf-8", newline="\n") as fh:
                fh.write("\n".join(out_lines) + "\n")
            holder.append({"role": "headwear", "department": d, "file": name,
                           "sha1_before": sha(sp), "sha1_after": sha(tp),
                           "out_path": tp, "wrap": st, "zscale": st2,
                           "zscale_factor": k})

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
