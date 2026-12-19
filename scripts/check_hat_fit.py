#!/usr/bin/env python3
"""Measure how a headwear SMD sits on the head — with hair and on a bald head.

For a hat and a reference (skull and/or hair) the tool reports:

  rim_gap_*      hat rim radius minus reference radius at the same (z, angle)
                 > 0 → the band stands off the reference (air gap),
                 < 0 → the band cuts into it (contact / interpenetration).
  poke_*         worst (reference radius - hat outer radius) for reference
                 vertices **above** the hat rim: > 0 means hair pokes out
                 through the crown.
  crown_clear    hat top z minus reference top z.

Usage:
  python check_hat_fit.py --hat hat_peaked.smd --skull common/head.smd \
      --hair gestapo/native_f01_hair.smd --json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

Z_BIN = 0.5
A_BIN = 3.0
N_ANG = int(360 / A_BIN)


def verts(path):
    pts = []
    mode = None
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            if line in ("nodes", "skeleton", "triangles"):
                mode = line
                continue
            if line == "end":
                mode = None
                continue
            if mode != "triangles":
                continue
            p = line.split()
            if len(p) < 9:
                continue
            pts.append((float(p[1]), float(p[2]), float(p[3])))
    return np.asarray(pts, dtype=float).reshape(-1, 3)


def polar(pts):
    r = np.hypot(pts[:, 0], pts[:, 1])
    a = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360.0
    return r, a


def build_field(pts):
    f = {}
    r, a = polar(pts)
    zi = np.floor(pts[:, 2] / Z_BIN).astype(int)
    ai = np.floor(a / A_BIN).astype(int) % N_ANG
    for z, ang, rr in zip(zi, ai, r):
        k = (int(z), int(ang))
        cur = f.get(k)
        if cur is None:
            f[k] = [rr, rr]
        else:
            cur[0] = min(cur[0], rr)
            cur[1] = max(cur[1], rr)
    return f


def near(f, z, ang, which, dz=2, da=2):
    zi = int(math.floor(z / Z_BIN))
    ai = int(math.floor((ang % 360.0) / A_BIN)) % N_ANG
    for d in range(0, max(dz, da) + 1):
        best = None
        for a1 in range(-d, d + 1):
            for a2 in range(-d, d + 1):
                if max(abs(a1), abs(a2)) != d:
                    continue
                if abs(a1) > dz or abs(a2) > da:
                    continue
                v = f.get((zi + a1, (ai + a2) % N_ANG))
                if v:
                    val = v[1] if which == "max" else v[0]
                    best = val if best is None else (max(best, val) if which == "max" else min(best, val))
        if best is not None:
            return best
    return None


def analyse(hat, refs, label, rim_band=0.8):
    r_hat, a_hat = polar(hat)
    z_rim = hat[:, 2].min() + rim_band
    r_all, a_all = polar(hat)
    rim = (hat[:, 2] <= z_rim) & ~((a_all > 200) & (a_all < 340))
    out = {"label": label, "hat_z": [round(float(hat[:, 2].min()), 2),
                                     round(float(hat[:, 2].max()), 2)],
           "rim_z": round(float(z_rim), 2)}
    hat_field = build_field(hat)
    for name, ref in refs.items():
        if ref is None or not len(ref):
            continue
        f_ref = build_field(ref)
        gaps = []
        for i in np.where(rim)[0]:
            ref_r = near(f_ref, hat[i, 2], a_hat[i], "max")
            if ref_r is None:
                continue
            gaps.append(r_hat[i] - ref_r)
        if gaps:
            g = np.asarray(gaps)
            out[f"rim_gap_{name}"] = {
                "min": round(float(g.min()), 2),
                "median": round(float(np.median(g)), 2),
                "max": round(float(g.max()), 2),
                "share_floating": round(float((g > 0.4).mean()), 2),
            }
        # poke-through above the rim
        r_ref, a_ref = polar(ref)
        above = ref[:, 2] > z_rim + 0.5
        poke = []
        for i in np.where(above)[0]:
            hat_outer = near(hat_field, ref[i, 2], a_ref[i], "max", dz=3, da=2)
            if hat_outer is None:
                continue
            poke.append(r_ref[i] - hat_outer)
        if poke:
            p = np.asarray(poke)
            out[f"poke_{name}"] = {
                "max": round(float(p.max()), 2),
                "p95": round(float(np.percentile(p, 95)), 2),
                "share_outside": round(float((p > 0.2).mean()), 2),
            }
        out[f"crown_clear_{name}"] = round(float(hat[:, 2].max() - ref[:, 2].max()), 2)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hat", required=True)
    ap.add_argument("--skull", required=True)
    ap.add_argument("--hair")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args()

    hat = verts(args.hat)
    skull = verts(args.skull)
    hair = verts(args.hair) if args.hair else None
    if not len(hat):
        print("hat has no vertices", file=sys.stderr)
        return 1

    # hair state 0 = hair present, 1 = bald
    with_hair = analyse(hat, {"skull": skull, "hair": hair}, "hair", rim_band=0.8)
    bald = analyse(hat, {"skull": skull}, "bald", rim_band=0.8)
    blob = json.dumps({"hat": args.hat, "hair": with_hair, "bald": bald},
                      indent=2, ensure_ascii=False)
    print(blob)
    return 0


if __name__ == "__main__":
    sys.exit(main())
