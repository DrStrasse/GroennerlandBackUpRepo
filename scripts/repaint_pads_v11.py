"""Pads v11 - WEIGHTS ONLY.

User rule (mandatory): never cut the straps, never break or displace the shell. The only job is to
paint the weights across the knee/elbow joint: the top of the shell belongs to the bone above the
joint (Thigh / UpperArm), the bottom to the bone below (Calf / Forearm), with a smooth gradient over
the whole part - so the shell bends together with the joint instead of hanging in the air.

Input : pads v8 SMDs (whole straps, full-size shell - nothing was cut there)
Output: same geometry, byte-identical vertex positions, only the weight block is rewritten.

Usage: python scripts/repaint_pads_v11.py --src pads_v8/pads_v8_female.zip --out /tmp/w/pads11
       python scripts/repaint_pads_v11.py --src /tmp/w/pads8 --out /tmp/w/pads11   (folder)
"""
import argparse, os, zipfile
import numpy as np

UPPER = ("Thigh", "UpperArm")
LOWER = ("Calf", "Forearm")


def smd_lines(path):
    with open(path, errors="replace") as fh:
        return fh.read().split("\n")


def bone_ids(lines):
    i = lines.index("nodes") + 1
    names = {}
    while lines[i].strip() != "end":
        a, rest = lines[i].split(None, 1)
        names[rest.split('"')[1]] = int(a)
        i += 1
    return names


def convert(path, dst, kind):
    """rewrite the weight blocks only: top of the part -> bone above the joint, bottom -> bone below,
    with a smooth gradient; each side (L/R) keeps its own bone pair"""
    L = smd_lines(path)
    names = bone_ids(L)
    idn = {v: k for k, v in names.items()}
    i0 = next(k for k, s_ in enumerate(L) if s_.strip() == "triangles") + 1
    rows, side_of = [], []
    i = i0
    while L[i].strip() != "end":
        for k in (1, 2, 3):
            r = i + k
            f_ = L[r].split()
            b0 = idn[int(f_[10])]
            rows.append(r)
            side_of.append(b0.split("_")[1] if "_" in b0 else "L")
        i += 4
    used = {idn[int(L[r].split()[10 + 2 * q])] for r in rows for q in range(int(L[r].split()[9]))}
    pairs = {}
    for sd in sorted({b.split("_")[1] for b in used}):
        up = next((n for u in UPPER for n in sorted(used) if n.endswith("_%s_%s" % (sd, u))), None)
        lo = next((n for u in LOWER for n in sorted(used) if n.endswith("_%s_%s" % (sd, u))), None)
        if up and lo:
            pairs[sd] = (up, lo)
    if not pairs:
        raise SystemExit("no joint bones in %s" % path)
    pos = np.array([[float(x) for x in L[r].split()[1:4]] for r in rows])
    h = pos[:, 2] if kind == "knee" else np.abs(pos[:, 0])
    side_of = np.array(side_of)
    blend = 0
    for sd, (up, lo) in pairs.items():
        sel = side_of == sd
        hh = h[sel]
        t = (hh - hh.min()) / max(hh.max() - hh.min(), 1e-9)
        if kind == "elbow":                  # away from the shoulder = towards the forearm
            t = 1.0 - t
        w = t * t * (3 - 2 * t)              # 1 = upper bone at the top, 0 = lower bone at the bottom
        for r, a_ in zip(np.array(rows)[sel], w):
            v = L[r].split()
            head = " ".join([v[0]] + v[1:4] + v[4:9])
            if a_ >= 0.98:
                L[r] = head + " 1 %d 1.000000" % names[up]
            elif a_ <= 0.02:
                L[r] = head + " 1 %d 1.000000" % names[lo]
                blend += 0
            else:
                L[r] = head + " 2 %d %.6f %d %.6f" % (names[lo], 1.0 - a_, names[up], a_)
                blend += 1
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    with open(dst, "w") as fh:
        fh.write("\n".join(L))
    return "+".join("%s:%s/%s" % (sd, u.split("_")[-1], l.split("_")[-1]) for sd, (u, l) in pairs.items()), blend, len(rows)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True)
    ap.add_argument("--out", required=True)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    if a.src.endswith(".zip"):
        with zipfile.ZipFile(a.src) as z:
            for n in z.namelist():
                if not n.endswith(".smd"):
                    continue
                p = os.path.join(a.out, n)
                os.makedirs(os.path.dirname(p), exist_ok=True)
                open(p, "wb").write(z.read(n))
    else:
        for o in sorted(os.listdir(a.src)):
            d = os.path.join(a.src, o)
            if not os.path.isdir(d):
                continue
            os.makedirs(os.path.join(a.out, o), exist_ok=True)
            for f in sorted(os.listdir(d)):
                if f.endswith(".smd"):
                    open(os.path.join(a.out, o, f), "wb").write(open(os.path.join(d, f), "rb").read())
    for o in sorted(os.listdir(a.out)):
        for f in sorted(os.listdir(os.path.join(a.out, o))):
            kind = "knee" if "knee" in f else "elbow"
            tag, blend, n = convert(os.path.join(a.out, o, f), os.path.join(a.out, o, f), kind)
            print(o, f, tag, "blended %d/%d" % (blend, n), flush=True)


if __name__ == "__main__":
    main()
