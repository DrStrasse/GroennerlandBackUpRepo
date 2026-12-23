#!/usr/bin/env python3
"""Field body armour (part_vest) for the women, taken from the accepted male_04 vest.

The women's field kit has no vest at all - the bodygroup simply does not exist - so the
men's part_vest is seated on the female torso here. Topology, UV, materials, weights and
the skeleton are untouched; only vertex positions move.

Method
  1. the vest is moved down/up so its shoulder line meets her clavicle line (from her skeleton),
  2. every vest vertex gets its signed clearance to her tunic,
  3. that clearance is binned around the torso (angle x height); per bin the 2nd percentile is
     the vest's inner surface, and the whole bin is pushed radially so the inner surface ends up
     6 mm over the cloth - thickness, pouches and shoulder straps ride along,
  4. above the armpit the push fades out so the shoulder straps are not dragged into the neck.

  python3 scripts/fit_vest_v5.py --work /tmp/w --fit [--only female_04]
  python3 scripts/fit_vest_v5.py --work /tmp/w --render --out previews/vest_v5
"""
import argparse, json, os
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import render_split_parts as R
import fit_field_female as F
import fit_pads_v3 as P

CM = 1.905
GAP = 0.6 / CM                 # 6 mm over the cloth, source units
DIR = "compile/v16/modelsrc/humans/male_04/army/field"
PARTS = ("part_vest", "part_gear")      # shoulder straps + plate carrier / pouches
NTH, NH = 40, 36


def frame(J):
    a = J["ValveBiped.Bip01_Neck1"] - J["ValveBiped.Bip01_Spine2"]
    a /= np.linalg.norm(a)
    o = J["ValveBiped.Bip01_Spine2"]
    e1 = np.array([0, 1.0, 0]); e1 -= a * (e1 @ a); e1 /= np.linalg.norm(e1)
    e2 = np.cross(a, e1); e2 /= np.linalg.norm(e2)
    return o, a, e1, e2


def cyl(p, o, a, e1, e2):
    v = p - o
    h = v @ a
    rad = v - a * h[:, None]
    return np.arctan2(rad @ e2, rad @ e1), h, np.linalg.norm(rad, axis=1), rad / np.maximum(
        np.linalg.norm(rad, axis=1), 1e-6)[:, None]


def sdist(p, cloth, cn, tree):
    d, j = tree.query(p)
    s = np.einsum("ij,ij->i", p - cloth[j], cn[j])
    return d * np.where(s < 0, -1.0, 1.0)


def smooth_bins(th, h, val, lo, hi):
    """per-bin 2nd percentile on a (theta x height) grid, filled and smoothed, returned as a lookup"""
    ti = ((th + np.pi) / (2 * np.pi) * NTH).astype(int) % NTH
    bi = np.clip(((h - lo) / (hi - lo) * NH).astype(int), 0, NH - 1)
    G = np.full((NH, NTH), np.nan)
    for b in range(NH):
        sel = bi == b
        if sel.sum() < 8:
            continue
        for k in range(NTH):
            s = sel & (ti == k)
            if s.sum() >= 2:
                G[b, k] = np.percentile(val[s], 2)
    for b in range(NH):
        row = G[b]; have = ~np.isnan(row)
        if have.sum() >= 3:
            G[b] = np.interp(np.arange(NTH), np.where(have)[0], row[have], period=NTH)
    for k in range(NTH):
        col = G[:, k]; have = ~np.isnan(col)
        if have.sum() >= 2:
            G[:, k] = np.interp(np.arange(NH), np.where(have)[0], col[have])
    G = gaussian_filter1d(G, 1.0, axis=1, mode="wrap")
    G = gaussian_filter1d(G, 1.0, axis=0, mode="nearest")

    def look(th_, h_):
        t = ((th_ + np.pi) / (2 * np.pi) * NTH) % NTH
        y = np.clip((h_ - lo) / (hi - lo) * (NH - 1), 0, NH - 1)
        b0 = np.clip(y.astype(int), 0, NH - 2); f = y - b0
        k0 = np.floor(t).astype(int) % NTH; k1 = (k0 + 1) % NTH; g = t - np.floor(t)
        return ((G[b0, k0] * (1 - g) + G[b0, k1] * g) * (1 - f) +
                (G[b0 + 1, k0] * (1 - g) + G[b0 + 1, k1] * g) * f)
    return look


def torso(o):
    s = P.Smd(R.v12(o, "fg", "upper_long"))
    return s.pos[np.abs(s.pos[:, 0]) < 11.8]


def cloth_surface(o):
    s = P.Smd(R.v12(o, "fg", "upper_long"))
    pts, nrm = P.surface_of(s.tri())
    keep = np.abs(pts[:, 0]) < 11.8
    return pts[keep], nrm[keep]


def seat(o, J, vest_pos, male_neck_z, ratio):
    o1, a, e1, e2 = frame(J)
    pos = vest_pos + a * (J["ValveBiped.Bip01_Neck1"][2] - male_neck_z)
    # her trunk is shorter than his: compress the armour about the shoulder line
    h_neck = (J["ValveBiped.Bip01_Neck1"] - o1) @ a
    h = (pos - o1) @ a
    pos = pos + a * ((h_neck + (h - h_neck) * ratio) - h)[:, None]
    cloth, cn = cloth_surface(o); tree = cKDTree(cloth)
    ztop = J["ValveBiped.Bip01_L_Clavicle"][2]
    for it in range(3):                       # seat, then re-seat what moved
        th, h, r, n = cyl(pos, o1, a, e1, e2)
        d = sdist(pos, cloth, cn, tree)
        lo, hi = np.percentile(h, 2), np.percentile(h, 98)
        look = smooth_bins(th, h, d, lo, hi)
        fade = np.clip((ztop + 1.0 - (o1[2] + h)) / 5.0, 0.0, 1.0) ** 0.8
        delta = np.clip((GAP - look(th, h)) * fade, -1.2, 1.2)
        pos = pos + n * delta[:, None]
    for _ in range(3):                        # nothing may stay inside the tunic
        th, h, r, n = cyl(pos, o1, a, e1, e2)
        d = sdist(pos, cloth, cn, tree)
        push = np.clip(GAP - d, 0.0, 0.35)
        if push.max() < 0.01:
            break
        pos = pos + n * push[:, None]
    return pos


def clearance(o, J, pos):
    cloth, cn = cloth_surface(o); tree = cKDTree(cloth)
    d = sdist(pos, cloth, cn, tree) * CM
    o1, a, e1, e2 = frame(J); th, h, r, n = cyl(pos, o1, a, e1, e2)
    band = (h > np.percentile(h, 15)) & (h < np.percentile(h, 85))
    return {"gap_min_cm": round(float(np.percentile(d[band], 2)), 2),
            "gap_p10_cm": round(float(np.percentile(d[band], 10)), 2),
            "gap_max_cm": round(float(np.percentile(d[band], 98)), 2),
            "penetrating_pct": round(float((d[band] < -0.2).mean() * 100), 1)}


def fit():
    male_neck_z = F.joints(os.path.join(R.W, "men/male_04/head.smd"))["ValveBiped.Bip01_Neck1"][2]
    src = {k: P.Smd(os.path.join(R.W, DIR, k + ".smd")) for k in PARTS}
    mJ = F.joints(os.path.join(R.W, "men/male_04/head.smd"))
    mlen = np.linalg.norm(mJ["ValveBiped.Bip01_Neck1"] - mJ["ValveBiped.Bip01_Spine2"])
    out = R.j("armour5"); report = {}
    for o in R.WOMEN:
        J = F.joints(F.paths(o)[0])
        ratio = float(np.clip(np.linalg.norm(J["ValveBiped.Bip01_Neck1"] - J["ValveBiped.Bip01_Spine2"]) / mlen, 0.85, 1.0))
        report[o] = {"trunk_ratio": round(float(ratio), 3)}
        for k in PARTS:
            pos = seat(o, J, src[k].pos, male_neck_z, ratio)
            src[k].save(os.path.join(out, o, k + ".smd"), pos, src[k].w)
            span = lambda p: dict(zip("xyz", np.round(np.ptp(p, axis=0) * CM, 1).tolist()))
            report[o][k] = {"male_span_cm": span(src[k].pos), "fitted_span_cm": span(pos),
                            "before": clearance(o, J, src[k].pos), "after": clearance(o, J, pos)}
            print(o, k, report[o][k], flush=True)
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)


def renders(out, size=330):
    os.makedirs(out, exist_ok=True)
    src = {k: P.Smd(os.path.join(R.W, DIR, k + ".smd")) for k in PARTS}
    for o in R.WOMEN:
        J = F.joints(F.paths(o)[0]); rows = []
        bp, bn, col = R.mesh(R.v12(o, "fg", "upper_long"), "tunic")
        jt = J["ValveBiped.Bip01_Spine2"]
        for tag, use in (("male armour as is", None), ("v5 fitted", R.j("armour5", o))):
            pieces = []
            for n, k in enumerate(PARTS):
                if use:
                    p_, n_, _ = R.mesh(os.path.join(use, k + ".smd"), "knee")
                else:
                    p_, n_ = src[k].pos.reshape(-1, 3, 3), src[k].nrm.reshape(-1, 3, 3)
                pieces.append((p_, n_, np.tile((150.0, 120, 70) if n == 0 else (110.0, 96, 70), (len(p_), 1))))
            cells = []
            for az in (0, 45, 90, 180, 225):
                ms = [(bp, bn, col)] + pieces
                cells.append(("%s az%d" % (tag, az), R.render(ms, az, (size, size), (jt, 24), el=8)))
            rows.append(cells)
        R.sheet("%s: field body armour (light) on the woman" % o, rows, os.path.join(out, "armour5_%s.jpg" % o))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True); ap.add_argument("--out", default="previews/armour_v5")
    ap.add_argument("--fit", action="store_true"); ap.add_argument("--render", action="store_true")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args(); R.W = a.work
    if a.only: R.WOMEN = a.only
    if a.fit: fit()
    if a.render: renders(a.out)
