"""Full field kit on the model - men (compile/v16) and women (fix05 + V14 headwear + pads v8).

Usage:  python scripts/render_field_kit_v1.py --work /tmp/w --out previews/field_kit_v1 [--only male_04]
"""
import argparse, os, sys
import numpy as np
import render_split_parts as R
import fit_field_female as F
import fit_pads_v3 as P

SRC = "fix05/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/modelsrc"
MEN = "compile/v16/modelsrc/humans/%s/army/field"
WOMEN = ["female_01", "female_02", "female_03", "female_04", "female_06",
         "female_07", "female_fang", "female_hawke", "female_rochelle", "female_zoey"]


def add(ms, path, part, colour=None):
    if not os.path.exists(path):
        return
    p, n, c = R.mesh(path, part)
    if colour is not None:
        c = np.tile(np.array(colour, float), (len(p), 1))
    ms.append((p, n, c))


def sheet(o, ms, J, out, size=300):
    rows = []
    for el, tag in ((8, "side"), (68, "from above"), (-52, "from below")):
        cells = []
        for az in (0, 45, 90, 135, 180, 225, 270, 315):
            if el != 8 and az not in (0, 90, 180, 270):
                continue
            ctr = J["ValveBiped.Bip01_Spine2"]
            img = R.render(ms, az, (size, size), (ctr, 40), el=el)
            cells.append(("%s az%d el%+d" % (tag, az, el), img))
        rows.append(cells)
    R.sheet("%s: field kit v1" % o, rows, os.path.join(out, "kit_%s.jpg" % o))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="/tmp/w")
    ap.add_argument("--out", default="previews/field_kit_v1")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--pads", default="pads8")
    a = ap.parse_args()
    R.W = a.work
    os.makedirs(a.out, exist_ok=True)
    men = [m for m in ("male_04", "male_07", "male_09")
           if os.path.exists(os.path.join(a.work, MEN % m, "head.smd"))]
    if a.only:
        men = [m for m in men if m in a.only]
        women = [w for w in WOMEN if w in a.only]
    else:
        women = WOMEN
    for m in men:
        d = os.path.join(a.work, MEN % m)
        J = F.joints(os.path.join(d, "head.smd"))
        ms = []
        add(ms, os.path.join(d, "body.smd"), "body")
        add(ms, os.path.join(d, "head.smd"), "head")
        add(ms, os.path.join(d, "part_helmet.smd"), "helmet", (52, 54, 50))
        add(ms, os.path.join(d, "part_vest.smd"), "vest", (92, 88, 62))
        add(ms, os.path.join(d, "part_gear.smd"), "gear", (78, 74, 52))
        add(ms, os.path.join(d, "part_belt.smd"), "belt", (56, 42, 30))
        add(ms, os.path.join(d, "part_knee.smd"), "knee", (150, 122, 74))
        sheet(m, ms, J, a.out)
        print(m, len(ms), flush=True)
    for o in women:
        head = os.path.join(a.work, SRC, o, "common", "head.smd")
        J = F.joints(head)
        ms = []
        add(ms, R.v12(o, "fg", "upper_long"), "tunic")
        add(ms, R.v12(o, "fg", "native_f_pants_in_boots"), "pants")
        add(ms, head, "head")
        d = os.path.join(a.work, "z/field/modelsrc", o, "army")
        add(ms, os.path.join(d, "field_helmet.smd"), "helmet", (52, 54, 50))
        add(ms, os.path.join(d, "hat_cap.smd"), "helmet", (60, 58, 44))
        add(ms, os.path.join(d, "field_cap.smd"), "helmet", (60, 52, 46))
        for k in ("knee", "elbow"):
            add(ms, os.path.join(a.work, a.pads, o, "part_%s.smd" % k), k, (150, 122, 74))
        sheet(o, ms, J, a.out)
        print(o, len(ms), flush=True)


main()
