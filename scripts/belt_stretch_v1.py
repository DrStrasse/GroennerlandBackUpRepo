"""Belt: pull the ORIGINAL part_belt out of the body so that it lies on the uniform.

Nothing is cut, nothing is added: the same vertices, triangles, UVs, materials and weights.
Only vertex positions move - each angular sector of the belt is shifted radially outwards so that
its inner surface ends up on the tunic (0,15 cm) instead of sinking into it. The belt keeps its own
cross-section (buckle, pouch, holster hanger), it is just lifted onto the surface.

Usage: python scripts/belt_stretch_v1.py --src compile/v16/modelsrc/humans/male_04/army/field \
            --out kit_male_v4 [--render previews/kit_male_v4]
"""
import argparse, json, os
import numpy as np
import fit_pads_v3 as P
import fit_field_female as F
import render_split_parts as R

CM = 1.905
GAP_CM = 0.15
NBIN = 96


def torso_profile(cloth_pts, zc, nbin=NBIN):
    band = (np.abs(cloth_pts[:, 2] - zc) < 3.2 / CM) & (np.abs(cloth_pts[:, 0]) < 11.0)
    ref = cloth_pts[band] if band.sum() > 200 else cloth_pts[np.abs(cloth_pts[:, 0]) < 11.0]
    cx, cy = float(np.median(ref[:, 0])), float(np.median(ref[:, 1]))
    th = np.arctan2(ref[:, 1] - cy, ref[:, 0] - cx)
    r = np.hypot(ref[:, 0] - cx, ref[:, 1] - cy)
    b = ((th + np.pi) / (2 * np.pi) * nbin).astype(int) % nbin
    prof = np.array([np.percentile(r[b == k], 92) if (b == k).any() else np.nan for k in range(nbin)])
    idx = np.arange(nbin)
    have = ~np.isnan(prof)
    prof = np.interp(idx, idx[have], prof[have], period=nbin)
    prof = np.convolve(np.r_[prof[-4:], prof, prof[:4]], np.ones(9) / 9, "same")[4:-4]
    return cx, cy, prof


def stretch(src, dst, gap_cm=0.50, thin_cm=1.1, zbin=24, smooth=2.0):
    """Seat the belt on the tunic with a SMOOTH radial offset field, so neighbouring pieces (strap,
    buckle, pouch, holster hanger) keep touching each other - no tears near the holster.
    Nothing is cut or added: the same vertices / triangles / UVs / weights."""
    s = P.Smd(src)
    pos = s.pos.copy()
    body = P.Smd(os.path.join(os.path.dirname(src), "body.smd"))
    cloth_pts, _ = P.surface_of(body.tri())
    zc = float(np.median(pos[:, 2]))
    cx, cy, prof = torso_profile(cloth_pts, zc)
    th = np.arctan2(pos[:, 1] - cy, pos[:, 0] - cx)
    r = np.hypot(pos[:, 0] - cx, pos[:, 1] - cy)
    k = ((th + np.pi) / (2 * np.pi) * NBIN).astype(int) % NBIN
    lab = P.components(pos)
    # desired shift: only thin (strap) pieces define it, thick pieces ride the same field
    want = np.full(len(pos), np.nan)
    for l in np.unique(lab):
        m = lab == l
        if float(np.ptp(r[m])) > thin_cm / CM:
            continue
        inner = float(np.percentile(r[m], 3))
        d = (prof[k[m]] + gap_cm / CM) - inner
        want[m] = np.clip(d, -1.0, 1.0)
    # smooth field over (theta x z) so the belt moves as one piece
    # ONE shared field per angular sector (no height bins): every piece of the belt in a sector moves by
    # the same amount, so nothing can tear away near the holster
    from scipy.ndimage import gaussian_filter
    G = np.full(NBIN, np.nan)
    for q in range(NBIN):
        m = (k == q) & ~np.isnan(want)
        if m.any():
            G[q] = np.mean(want[m])
    idx = np.arange(NBIN)
    have = ~np.isnan(G)
    G = np.interp(idx, idx[have], G[have], period=NBIN)
    G = gaussian_filter(G, smooth, mode="wrap")
    shift = np.clip(G[k], -1.0, 1.0)
    r_new = np.maximum(r + shift, prof[k] + 0.30 / CM)      # never inside the tunic
    pos[:, 0] = cx + np.cos(th) * r_new
    pos[:, 1] = cy + np.sin(th) * r_new
    out = os.path.join(dst, "part_belt.smd")
    os.makedirs(dst, exist_ok=True)
    s.save(out, pos, s.w)
    from scipy.spatial import cKDTree
    dd, _ = cKDTree(cloth_pts).query(pos)
    return s, pos, {"verts": int(len(pos)), "tris": int(len(pos) // 3),
                    "shift_cm_min": round(float(shift.min() * CM), 2),
                    "shift_cm_max": round(float(shift.max() * CM), 2),
                    "clearance_med_cm": round(float(np.median(dd) * CM), 2),
                    "clearance_p10_cm": round(float(np.percentile(dd, 10) * CM), 2)}


def render(src_dir, dst_dir, out_png):
    J = F.joints(os.path.join(src_dir, "head.smd"))
    ctr = J["ValveBiped.Bip01_Spine1"] + np.array([0, 0, -2.4 * CM])
    base = []
    for name, part, col in (("body.smd", "body", None), ("head.smd", "head", None),
                            ("part_helmet.smd", "helmet", (52, 54, 50))):
        p_, n_, c_ = R.mesh(os.path.join(src_dir, name), part)
        base.append((p_, n_, c_ if col is None else np.tile(np.array(col, float), (len(p_), 1))))
    os.makedirs(os.path.dirname(out_png) or ".", exist_ok=True)
    rows = []
    for tag, belt in (("before", os.path.join(src_dir, "part_belt.smd")),
                      ("v4 (belt pulled onto the tunic)", os.path.join(dst_dir, "part_belt.smd"))):
        ms = list(base)
        for path, col in ((os.path.join(src_dir, "part_gear.smd"), (78, 74, 52)),
                          (os.path.join(src_dir, "part_vest.smd"), (92, 88, 62)),
                          (belt, (56, 42, 30))):
            p_, n_, _ = R.mesh(path, "vest")
            ms.append((p_, n_, np.tile(np.array(col, float), (len(p_), 1))))
        cells = []
        for az in (300, 315, 330, 345):
            cells.append(("%s az%d" % (tag, az), R.render(ms, az, (560, 560), (ctr, 11), el=2)))
        rows.append(cells)
    R.sheet("waist belt: before / after", rows, out_png)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="compile/v16/modelsrc/humans/male_04/army/field")
    ap.add_argument("--out", default="kit_male_v4")
    ap.add_argument("--render", default="previews/kit_male_v4")
    a = ap.parse_args()
    dst = os.path.join(a.out, "parts", "male_04", "army", "field")
    s, pos, rep = stretch(os.path.join(a.src, "part_belt.smd"), dst)
    json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=1)
    print(json.dumps(rep), flush=True)
    if a.render:
        render(a.src, dst, os.path.join(a.render, "belt.jpg"))


if __name__ == "__main__":
    main()
