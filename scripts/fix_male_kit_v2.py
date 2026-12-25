"""Male field kit v2 - finish the loose webbing on the plate carrier and seat the waist belt.

The male field set is approved apart from two defects reported on the renders:
  * a strap end of part_vest hangs in the air, far from the carrier (part_gear) / tunic;
  * the waist belt (part_belt) rides off the tunic, so the holster looks detached.

Nothing is re-designed: only vertices that float (further than the given clearance) are pulled
onto the cloth/plate surface, keeping the rest of the mesh, UV and weights as they are.

Usage: python scripts/fix_male_kit_v2.py --work /tmp/w --out kit_male_v2 [--render previews/kit_male_v2]
"""
import argparse, json, os
import numpy as np
from scipy.spatial import cKDTree
import fit_pads_v3 as P
import fit_field_female as F
import render_split_parts as R

DIR = "compile/v16/modelsrc/humans/male_04/army/field"
PARTS = ("part_vest", "part_belt", "part_gear")
CM = 1.905


def surface(path):
    s = P.Smd(path)
    pts, nrm = P.surface_of(s.tri())
    return pts, nrm


def snap(pos, refs, limit, keep=0.35):
    """pull every vertex that is further than `limit` (cm) from all reference surfaces onto the
    nearest of them, leaving `keep` cm of clearance"""
    trees = [(cKDTree(p), p, n) for p, n in refs]
    moved = 0
    for i in range(len(pos)):
        best = None
        for t, p, n in trees:
            d, j = t.query(pos[i])
            if best is None or d < best[0]:
                best = (d, p[j], n[j])
        d, cp, cn = best
        dcm = d * CM
        if abs(dcm) <= limit:
            continue
        target = cp + cn * (keep / CM) * (1 if (pos[i] - cp) @ cn >= 0 else -1)
        pos[i] = pos[i] + (target - pos[i]) * 0.75
        moved += 1
    return moved


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="/tmp/w")
    ap.add_argument("--out", default="kit_male_v2")
    ap.add_argument("--render", default="previews/kit_male_v2")
    a = ap.parse_args()
    R.W = a.work
    d = os.path.join(a.work, DIR)
    body = surface(os.path.join(d, "body.smd"))
    gear = surface(os.path.join(d, "part_gear.smd"))
    out = os.path.join(a.out, "parts", "male_04", "army", "field")
    rep = {}
    for k in PARTS:
        s = P.Smd(os.path.join(d, k + ".smd"))
        pos = s.pos.copy()
        if k == "part_gear":                 # the carrier itself is the reference: untouched
            moved = 0; limit = 0.0
        else:
            limit, keep = (0.9, 0.30) if k == "part_vest" else (1.0, 0.40)
            moved = snap(pos, [body, gear], limit, keep)
        s.save(os.path.join(out, k + ".smd"), pos, s.w)
        rep[k] = {"verts": int(len(pos)), "moved": int(moved), "limit_cm": limit}
        print(k, rep[k], flush=True)
    json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=1)

    if a.render:
        os.makedirs(a.render, exist_ok=True)
        ms0 = []
        for name, part in (("body.smd", "body"), ("head.smd", "head"), ("part_helmet.smd", "helmet")):
            p_, n_, c_ = R.mesh(os.path.join(d, name), part)
            ms0.append((p_, n_, c_ if part != "helmet" else np.tile((52, 54, 50), (len(p_), 1))))
        for tag, folder in (("before", d), ("v2", out)):
            ms = list(ms0)
            for k, col in (("part_gear", (78, 74, 52)), ("part_vest", (92, 88, 62)),
                           ("part_belt", (56, 42, 30))):
                p_, n_, _ = R.mesh(os.path.join(folder, k + ".smd"), "vest")
                ms.append((p_, n_, np.tile(np.array(col, float), (len(p_), 1))))
            J = F.joints(os.path.join(d, "head.smd"))
            centre = {k: J["ValveBiped.Bip01_" + k] for k in ("Spine1", "Spine2", "Neck1")}
            rows = []
            for el, dist, ctr in ((10, 26, "Spine2"), (30, 24, "Spine1"), (-25, 24, "Spine1")):
                cells = []
                for az in (0, 45, 90, 135, 180, 225):
                    img = R.render(ms, az, (300, 300), (centre[ctr], dist), el=el)
                    cells.append(("%s %s az%d" % (tag, ctr, az), img))
                rows.append(cells)
            R.sheet("%s: male_04 carrier + belt" % tag, rows, os.path.join(a.render, "male_04_%s.jpg" % tag))


if __name__ == "__main__":
    main()
