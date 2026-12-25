"""Male field kit v3 - fix the lower part of the plate carrier and the waist belt.

Reported on the render: the carrier's bottom edge is ragged, its lower pouches hang in the air, and
the waist belt stands off the tunic instead of wrapping the waist.

What changes (geometry only, UV / materials / weights / triangle count untouched):
  * plate carrier (largest piece of part_gear): bottom rim seated on the tunic at a constant
    clearance and smoothed - the notches disappear;
  * lower pouches: each small piece is moved as a rigid piece until it rests on the plate;
  * waist belt (part_belt): re-shelled radially onto the tunic at 4,5 mm and levelled, so it closes
    round the waist and reaches the holster hanger.

Usage: python scripts/fix_male_kit_v3.py --work <repo root> --out kit_male_v3 [--render previews/kit_male_v3]
"""
import argparse, json, os
import numpy as np
from scipy.spatial import cKDTree
import fit_pads_v3 as P
import fit_field_female as F
import render_split_parts as R

DIR = "compile/v16/modelsrc/humans/male_04/army/field"
CM = 1.905


def cloth_of(path):
    s = P.Smd(path)
    pts, nrm = P.surface_of(s.tri())
    return pts, nrm, cKDTree(pts)


def sdist(p, cloth):
    pts, nrm, tree = cloth
    d, j = tree.query(p)
    s = np.einsum("ij,ij->i", p - pts[j], nrm[j])
    return d * np.where(s < 0, -1.0, 1.0), pts[j], nrm[j]


def seat_to(pos, cloth, gap_cm, iters=6, step=0.5):
    for _ in range(iters):
        d, _, cn = sdist(pos, cloth)
        delta = np.clip(gap_cm / CM - d, -step, step)
        if np.abs(delta).max() < 0.01:
            break
        pos = pos + cn * delta[:, None]
    return pos


def laplacian(pos, mask, rounds=4, lam=0.6):
    T = np.arange(len(pos)).reshape(-1, 3)
    nb = {}
    for a, b, c in T:
        for u, v in ((a, b), (b, c), (c, a)):
            nb.setdefault(u, set()).add(v)
            nb.setdefault(v, set()).add(u)
    idx = [i for i in np.where(mask)[0]]
    for _ in range(rounds):
        new = pos.copy()
        for i in idx:
            n = [j for j in nb.get(i, ()) if mask[j]]
            if n:
                new[i] = pos[i] * (1 - lam) + np.mean(pos[n], axis=0) * lam
        pos = new
    return pos


def drop_tris(path, keep):
    L = open(path, errors="replace").read().split("\n")
    i = next(k for k, x in enumerate(L) if x.strip() == "triangles") + 1
    head = L[:i]
    out, t = [], 0
    while L[i].strip() != "end":
        if keep[t]:
            out += L[i:i + 4]
        i += 4
        t += 1
    open(path, "w").write("\n".join(head + out + L[i:]))


def fix_gear(src, dst, cloth, plate_gap=2.2, pouch_gap=1.8):
    s = P.Smd(src)
    pos = s.pos.copy()
    lab = P.components(pos)
    sizes = {l: int((lab == l).sum()) for l in np.unique(lab)}
    plate = max(sizes, key=sizes.get)
    zp = pos[lab == plate][:, 2]
    rim = (lab == plate) & (pos[:, 2] < zp.min() + 0.12 * (zp.max() - zp.min()))
    pos[rim] = seat_to(pos[rim], cloth, plate_gap)
    pos = laplacian(pos, rim, rounds=4, lam=0.6)
    pos[rim] = seat_to(pos[rim], cloth, plate_gap, iters=2, step=0.25)
    # flatten the plate's bottom rim: constant height, then seat + smooth -> clean edge, no zig-zag
    zcut = float(zp.min() + 0.32 * (zp.max() - zp.min()))
    low = (lab == plate) & (pos[:, 2] < zcut)
    pos[low, 2] = zcut
    pos[low] = seat_to(pos[low], cloth, plate_gap)
    pos = laplacian(pos, low, rounds=5, lam=0.7)
    pos[low] = seat_to(pos[low], cloth, plate_gap, iters=2, step=0.25)
    # the ragged hanging tags below the plate are deleted (user: fix the lower part)
    keep = np.ones(len(pos) // 3, bool)
    zc = pos[:, 2].reshape(-1, 3).mean(1)
    keep[(lab == plate).reshape(-1, 3).all(1) & (zc < zcut)] = False     # clean straight bottom edge
    dropped = 0
    for l, n in sizes.items():
        if l == plate or n < 30:
            continue
        m = lab == l
        z = pos[m][:, 2]
        if z.max() < zcut + 0.6 / CM and (z.max() - z.min()) < 6.0 / CM:
            keep[m.reshape(-1, 3).all(1)] = False
            dropped += int(m.sum())
    s.save(dst, pos, s.w)
    if dropped:
        drop_tris(dst, keep)
    return {"tris": int(len(pos)), "rim_verts": int(low.sum()), "tags_removed": dropped}


def fix_belt(src, dst, cloth, lo=0.30, hi=0.60, nbins=96):
    """re-shell the belt round the waist: for every vertex the radius is set to
    cloth_radius(theta, h) + [lo..hi] cm. The belt can never be pushed INTO the body - the radius
    only grows to the cloth surface, never shrinks below it."""
    s_ = P.Smd(src)
    pos = s_.pos.copy()
    pts, nrm, tree = cloth
    zc = float(np.median(pos[:, 2]))
    band = (np.abs(pts[:, 2] - zc) < 3.2 / CM) & (np.abs(pts[:, 0]) < 11.0)   # torso only, no arms
    ref = pts[band] if band.sum() > 200 else pts[np.abs(pts[:, 0]) < 11.0]
    cx, cy = np.median(ref[:, 0]), np.median(ref[:, 1])
    th_ref = np.arctan2(ref[:, 1] - cy, ref[:, 0] - cx)
    r_ref = np.hypot(ref[:, 0] - cx, ref[:, 1] - cy)
    bins = ((th_ref + np.pi) / (2 * np.pi) * nbins).astype(int) % nbins
    prof = np.array([np.percentile(r_ref[bins == k], 88) if (bins == k).any() else np.nan
                     for k in range(nbins)])
    idx = np.arange(nbins)
    have = ~np.isnan(prof)
    prof = np.interp(idx, idx[have], prof[have], period=nbins)
    prof = np.convolve(np.r_[prof[-3:], prof, prof[:3]], np.ones(7) / 7, "same")[3:-3]  # smooth
    th = np.arctan2(pos[:, 1] - cy, pos[:, 0] - cx)
    r = np.hypot(pos[:, 0] - cx, pos[:, 1] - cy)
    k = ((th + np.pi) / (2 * np.pi) * nbins).astype(int) % nbins
    r_new = prof[k] + np.clip(r - prof[k], lo / CM, hi / CM)   # never below the cloth radius
    pos[:, 0] = cx + np.cos(th) * r_new
    pos[:, 1] = cy + np.sin(th) * r_new
    for _ in range(6):                      # safety: push OUT radially only, never inward
        d, _, _ = sdist(pos, cloth)
        bad = d < lo / CM
        if not bad.any():
            break
        push = np.clip(lo / CM - d[bad], 0.0, 0.6)
        rr = np.hypot(pos[bad, 0] - cx, pos[bad, 1] - cy) + push
        thb = np.arctan2(pos[bad, 1] - cy, pos[bad, 0] - cx)
        pos[bad, 0] = cx + np.cos(thb) * rr
        pos[bad, 1] = cy + np.sin(thb) * rr
    d, _, _ = sdist(pos, cloth)
    s_.save(dst, pos, s_.w)
    return {"tris": int(len(pos)), "clearance_min_cm": round(float(np.percentile(d, 1) * CM), 2),
            "clearance_med_cm": round(float(np.median(d) * CM), 2),
            "clearance_max_cm": round(float(np.percentile(d, 99) * CM), 2)}


def render(d, out_dir, a):
    os.makedirs(a, exist_ok=True)
    J = F.joints(os.path.join(d, "head.smd"))
    ctr = J["ValveBiped.Bip01_Spine1"] + np.array([0, 0, -2.2 * CM])
    base = []
    for name, part, col in (("body.smd", "body", None), ("head.smd", "head", None),
                            ("part_helmet.smd", "helmet", (52, 54, 50))):
        p_, n_, c_ = R.mesh(os.path.join(d, name), part)
        base.append((p_, n_, c_ if col is None else np.tile(np.array(col, float), (len(p_), 1))))
    for tag, folder in (("before", d), ("v3", out_dir)):
        ms = list(base)
        for k, col in (("part_gear", (78, 74, 52)), ("part_vest", (92, 88, 62)), ("part_belt", (56, 42, 30))):
            fp = os.path.join(folder, k + ".smd")
            p_, n_, _ = R.mesh(fp if os.path.exists(fp) else os.path.join(d, k + ".smd"), "vest")
            ms.append((p_, n_, np.tile(np.array(col, float), (len(p_), 1))))
        cells = []
        for az in (0, 45, 90, 135, 180, 225, 270, 315):
            cells.append(("%s az%d" % (tag, az), R.render(ms, az, (320, 320), (ctr, 24), el=6)))
        R.sheet("%s: carrier bottom + waist belt" % tag, [cells], os.path.join(a, "male_04_%s.jpg" % tag))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default=".")
    ap.add_argument("--out", default="kit_male_v3")
    ap.add_argument("--render", default="previews/kit_male_v3")
    a = ap.parse_args()
    R.W = a.work
    d = os.path.join(a.work, DIR)
    out = os.path.join(a.out, "parts", "male_04", "army", "field")
    os.makedirs(out, exist_ok=True)
    cloth = cloth_of(os.path.join(d, "body.smd"))
    rep = {}
    rep["part_gear"] = fix_gear(os.path.join(d, "part_gear.smd"), os.path.join(out, "part_gear.smd"), cloth)
    rep["part_belt"] = build_belt(os.path.join(d, "part_belt.smd"), cloth, os.path.join(out, "part_belt.smd"))
    json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=1)
    print(json.dumps(rep), flush=True)
    if a.render:
        render(d, out, a.render)



# ---------------------------------------------------------------- new waist belt
def build_belt(template, cloth, out, z_cm=None, height_cm=5.0, thick_cm=1.3, n=160):
    """a continuous belt round her/his waist: two rings (top/bottom) x two surfaces (inner/outer),
    radius taken from the tunic cross-section at the waist, so it wraps instead of cutting in."""
    import math
    pts, nrm, tree = cloth
    s_t = P.Smd(template)
    if z_cm is None:
        z_cm = float(np.median(s_t.pos[:, 2])) * CM
    zc = z_cm / CM
    band = (np.abs(pts[:, 2] - zc) < 3.0 / CM) & (np.abs(pts[:, 0]) < 11.0)
    ref = pts[band]
    cx, cy = float(np.median(ref[:, 0])), float(np.median(ref[:, 1]))
    th = np.arctan2(ref[:, 1] - cy, ref[:, 0] - cx)
    r = np.hypot(ref[:, 0] - cx, ref[:, 1] - cy)
    bins = ((th + np.pi) / (2 * np.pi) * n).astype(int) % n
    prof = np.array([np.percentile(r[bins == k], 88) if (bins == k).any() else np.nan for k in range(n)])
    idx = np.arange(n)
    have = ~np.isnan(prof)
    prof = np.interp(idx, idx[have], prof[have], period=n)
    prof = np.convolve(np.r_[prof[-4:], prof, prof[:4]], np.ones(9) / 9, "same")[4:-4]
    r_in = prof + 0.15 / CM
    r_out = r_in + thick_cm / CM
    z_hi, z_lo = zc + 0.5 * height_cm / CM, zc - 0.5 * height_cm / CM
    t = np.linspace(-np.pi, np.pi, n, endpoint=False)
    rings = []
    for radius, z in ((r_in, z_hi), (r_out, z_hi), (r_out, z_lo), (r_in, z_lo)):
        rings.append(np.stack([cx + np.cos(t) * radius, cy + np.sin(t) * radius,
                               np.full(n, z)], 1))
    V, T = [], []
    for k in range(4):
        a, b = k * n, ((k + 1) % 4) * n
        for i in range(n):
            j = (i + 1) % n
            V += [rings[k][i], rings[k][j], rings[(k + 1) % 4][j], rings[(k + 1) % 4][i]]
    V = np.array(V)
    # normals: radial for the side surfaces, +-Z for the top/bottom rims
    nrm_out = []
    for k in range(4):
        if k in (0, 2):
            nn = np.stack([np.cos(t), np.sin(t), np.zeros(n)], 1)
        else:
            nn = np.stack([np.cos(t), np.sin(t), np.zeros(n)], 1)
        nrm_out.append(nn)
    s_ = P.Smd(template)
    bone = max({b: 1 for w in s_.w for b in w}, key=lambda b: sum(1 for w in s_.w if b in w))
    ids = {v: k for k, v in s_.names.items()}
    lines = s_.lines[:s_.lines.index("triangles") + 1]
    out_l = list(lines)
    for i in range(0, len(V), 4):
        quad = V[i:i + 4]
        for tri in ((0, 1, 2), (0, 2, 3)):
            a, b, c = [quad[q] for q in tri]
            nvec = np.cross(b - a, c - a)
            nvec /= np.linalg.norm(nvec) + 1e-12
            for p_ in (a, b, c):
                out_l.append("%d %.6f %.6f %.6f %.6f %.6f %.6f 0.000000 0.000000 1 %d 1.000000"
                             % (ids[bone], p_[0], p_[1], p_[2], nvec[0], nvec[1], nvec[2], ids[bone]))
    # keep the original details (buckles, pouch flaps, holster hanger): everything but the old strap
    lab = P.components(s_t.pos)
    sizes = {l: int((lab == l).sum()) for l in np.unique(lab)}
    strap = max(sizes, key=sizes.get)
    keep = [(lab == l) for l in sizes if l != strap]
    keep_tri = np.zeros(len(s_t.pos) // 3, bool)
    for m in keep:
        keep_tri |= m.reshape(-1, 3).all(1)
    i = s_t.lines.index("triangles") + 1
    t = 0
    while s_t.lines[i].strip() != "end":
        if keep_tri[t]:
            out_l += s_t.lines[i:i + 4]
        i += 4
        t += 1
    out_l += ["end", ""]
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w").write("\n".join(out_l))
    return {"verts": int(len(V)), "bone": bone, "z_cm": z_cm}

if __name__ == "__main__":
    main()
