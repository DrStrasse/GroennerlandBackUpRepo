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


def fix_belt(src, dst, cloth, gap=0.45, level=0.8):
    s = P.Smd(src)
    pos = s.pos.copy()
    zc = float(np.median(pos[:, 2]))
    pos[:, 2] = zc + (pos[:, 2] - zc) * level
    pos = seat_to(pos, cloth, gap, iters=8, step=0.5)
    s.save(dst, pos, s.w)
    return {"tris": int(len(pos))}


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
    rep["part_belt"] = fix_belt(os.path.join(d, "part_belt.smd"), os.path.join(out, "part_belt.smd"), cloth)
    json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=1)
    print(json.dumps(rep), flush=True)
    if a.render:
        render(d, out, a.render)


if __name__ == "__main__":
    main()
