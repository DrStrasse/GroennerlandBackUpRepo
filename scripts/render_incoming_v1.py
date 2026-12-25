#!/usr/bin/env python3
"""Рендер присланных пользователем SMD (без текстур): по файлу 4 вида + собранные модели."""
import argparse, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import render_split_parts as R


def load(d, f):
    pos, nrm, col = R.mesh(os.path.join(d, f), "body")
    return pos, nrm, col


def dist_for(pos):
    p = pos.reshape(-1, 3)
    return float(np.linalg.norm(p.max(0) - p.min(0))) * 1.35


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="incoming_natguard_v1")
    ap.add_argument("--out", default="previews/incoming_v1")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    D = a.dir
    groups = [("caste_pm (body+head+backthings)", ["body.smd", "head.smd", "backthings.smd"]),
              ("natguard: base_combat + head_mask", ["NatGuard_base_male_combat.smd", "NatGuard_Head_mask.smd"]),
              ("protoguard", ["protoguard_reference.smd"]),
              ("protoguard_2", ["protoguard_2_reference.smd"]),
              ("pm_protoguard", ["pm_protoguard_reference.smd"])]
    rows = []
    for name, files in groups:
        ms, allp = [], []
        ok = True
        for f in files:
            try:
                p, n, c = load(D, f)
                ms.append((p, n, c)); allp.append(p.reshape(-1, 3))
            except Exception as e:
                print("skip", f, e); ok = False
        if not ok or not ms:
            continue
        ctr = np.concatenate(allp).mean(0)
        d = max(dist_for(p) for p in allp)
        cells = [("%s az%d" % (name, az), R.render(ms, az, (420, 420), (ctr, d), el=8))
                 for az in (0, 90, 180, 270)]
        rows.append(cells)
        print("rendered", name)
    R.sheet("incoming models (no textures)", rows, os.path.join(a.out, "incoming_models.jpg"))
    print("->", os.path.join(a.out, "incoming_models.jpg"))


if __name__ == "__main__":
    main()
