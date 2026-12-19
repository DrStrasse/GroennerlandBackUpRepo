#!/usr/bin/env python3
"""Pick the placement/scale of a headwear SMD that fits the head *and* the hair.

A cap is authored once but worn two ways: over the hair (Hair bodygroup = 0) and
on a bald head (Hair = blank). The band must not float and the crown must stay
above the hair, otherwise the hair erupts through the top. This tool grid-searches
a vertical shift and a radial (XY) scale and scores both states:

  targets   band gap on the skull      0.15 … 0.65 in (no floating, no clipping)
            band gap on the hair      -0.20 … 0.40 in (band rests on the hair)
            crown above hair top      >= 0.15 in
            hair outside the crown    <= 0 (no poke-through)
            skull outside the band    <= 0 (band never cuts into the skull)

Usage:
  python fit_headwear.py --hat gestapo/hat_cap.smd --skull common/head.smd \
      --hair gestapo/native_f01_hair.smd --out /tmp/hat_cap_fitted.smd --report
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import refit_smd as R  # noqa: E402
from check_hat_fit import build_field, near, polar, verts  # noqa: E402


def metrics(hat_pts, skull, hair, band_frac=0.15):
    r, a = polar(hat_pts)
    z0, z1 = hat_pts[:, 2].min(), hat_pts[:, 2].max()
    # the visor/brim sticks forward by design — it is not part of the band ring,
    # so the frontal sector is excluded from the "band fits the head" numbers
    band = (hat_pts[:, 2] <= z0 + (z1 - z0) * band_frac) & ~((a > 200) & (a < 340))
    fs, fh = build_field(skull), build_field(hair)
    gs, gh = [], []
    for i in np.where(band)[0]:
        s = near(fs, hat_pts[i, 2], a[i], "max")
        h = near(fh, hat_pts[i, 2], a[i], "max")
        if s is not None:
            gs.append(r[i] - s)
        if h is not None:
            gh.append(r[i] - h)
    gs = np.asarray(gs) if gs else np.array([0.0])
    gh = np.asarray(gh) if gh else np.array([0.0])

    # hair above the band must stay inside the crown
    hat_field = build_field(hat_pts)
    rr, aa = polar(hair)
    above = hair[:, 2] > z0 + 0.5
    poke = []
    for i in np.where(above)[0]:
        outer = near(hat_field, hair[i, 2], aa[i], "max", dz=3, da=2)
        if outer is None:
            continue
        poke.append(rr[i] - outer)
    poke = np.asarray(poke) if poke else np.array([-9.0])

    return {
        "gap_skull_median": float(np.median(gs)),
        "gap_skull_min": float(gs.min()),
        "gap_hair_median": float(np.median(gh)),
        "crown_clear_hair": float(hat_pts[:, 2].max() - hair[:, 2].max()),
        "poke_hair": float(poke.max()),
        "poke_share": float((poke > 0.2).mean()),
        "band_n": int(band.sum()),
    }


def score(m):
    c = 0.0
    # skull band gap: want 0.15..0.65, median ~0.3
    c += 3.0 * abs(m["gap_skull_median"] - 0.3)
    c += 6.0 * max(0.0, 0.10 - m["gap_skull_min"])          # cutting into the skull
    # hair band gap: want -0.20..0.40
    if m["gap_hair_median"] > 0.4:
        c += 3.0 * (m["gap_hair_median"] - 0.4)
    if m["gap_hair_median"] < -0.25:
        c += 3.0 * (-0.25 - m["gap_hair_median"])
    # crown must clear the hair, hair must not poke through
    c += 6.0 * max(0.0, 0.15 - m["crown_clear_hair"])
    c += 4.0 * max(0.0, m["poke_hair"] - 0.0)
    return c


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hat", required=True)
    ap.add_argument("--skull", required=True)
    ap.add_argument("--hair", required=True)
    ap.add_argument("--out")
    ap.add_argument("--dz", nargs="+", type=float, default=[0, 0.3, 0.6, 0.9, 1.2, -0.3, -0.6])
    ap.add_argument("--scale", nargs="+", type=float,
                    default=[1.0, 0.97, 0.94, 0.91, 0.88, 0.85, 0.82])
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    lines = R.read_smd(args.hat)
    idx = R.vertex_indices(lines)
    base = R.positions(lines, idx)
    skull = verts(args.skull)
    hair = verts(args.hair)

    results = []
    for dz in args.dz:
        for sc in args.scale:
            pts, _ = R.transform(base, (0.0, 0.0, dz), (sc, sc, 1.0))
            m = metrics(pts, skull, hair)
            results.append({"dz": dz, "scale": sc, "cost": round(score(m), 3), **m})
    results.sort(key=lambda r: r["cost"])
    best = results[0]

    pts, stats = R.transform(base, (0.0, 0.0, best["dz"]), (best["scale"], best["scale"], 1.0))
    if args.out:
        out_lines = R.write_positions(lines, idx, pts)
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out_lines) + "\n")

    report = {"hat": args.hat, "best": best, "applied": stats,
              "before": metrics(base, skull, hair), "shortlist": results[:5]}
    if args.report:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    else:
        print(json.dumps({"hat": os.path.basename(args.hat), "best": best}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
