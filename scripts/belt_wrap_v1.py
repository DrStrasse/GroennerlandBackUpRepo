"""Belt v5: the strap is REBUILT as one closed loop that wraps the waist and lies on the uniform.

Reason: the original `part_belt` strap is not a closed band - next to the holster a whole angular
sector simply has no strap at all (it dives into the body), so no amount of moving vertices can make
it wrap. The belt is therefore drawn properly around the body; the original hardware (buckle, pouch,
holster hanger) is kept untouched, as is the original texture (UVs are taken from the original strap).

  python scripts/belt_wrap_v1.py --src compile/v16/modelsrc/humans/male_04/army/field \
         --out kit_male_v5 [--render previews/kit_male_v5] [--gap 0.40] [--height 5.2] [--thick 1.0]
"""
import argparse, json, os
import numpy as np
from scipy.spatial import cKDTree
import fit_pads_v3 as P
import fit_field_female as F
import render_split_parts as R

CM = 1.905
NBIN = 96
NSEG = 192


def read_smd(path):
    L = open(path, errors="replace").read().split("\n")
    def block(name):
        i = L.index(name) + 1
        out = []
        while L[i].strip() != "end":
            out.append(L[i]); i += 1
        return out, i
    nodes, i0 = block("nodes")
    skel, i1 = block("skeleton")
    tri, i2 = block("triangles")
    names = {}
    for s in nodes:
        a, rest = s.split(None, 1)
        names[int(a)] = rest.split('"')[1]
    V, W = [], []
    for t in tri:
        v = t.split()
        if not v or not v[0].lstrip("-").isdigit():
            continue
        bid, p, n, uv = int(v[0]), [float(x) for x in v[1:4]], [float(x) for x in v[4:7]], [float(x) for x in v[7:9]]
        w = {}
        if len(v) > 9:
            for j in range(int(v[9])):
                w[names[int(v[10 + 2 * j])]] = float(v[11 + 2 * j])
        if sum(w.values()) < 0.999:
            w[names[bid]] = w.get(names[bid], 0.0) + 1.0 - sum(w.values())
        V.append((p, n, uv, w))
    return nodes, skel, names, V


def write_smd(path, nodes, skel, tris):
    """tris: list of (pos, nrm, uv, weights) x3 with material index 0."""
    ids = {}
    for s in nodes:
        a, rest = s.split(None, 1)
        ids[rest.split('"')[1]] = int(a)
    out = ["version 1", "nodes"] + list(nodes) + ["end", "skeleton"] + list(skel) + ["end", "triangles"]
    for t3 in tris:
        out.append("palette")
        for (p, n, uv, w) in t3:
            ws = sorted(((b, x) for b, x in w.items() if b in ids and x > 0.005), key=lambda q: -q[1])[:3]
            tot = sum(x for _, x in ws) or 1.0
            line = " ".join([str(ids[ws[0][0]])] + ["%.6f" % c for c in p] + ["%.6f" % c for c in n]
                            + ["%.6f" % c for c in uv] + [str(len(ws))]
                            + sum(([str(ids[b]), "%.6f" % (x / tot)] for b, x in ws), []))
            out.append(line)
    out.append("end")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, "w").write("\n".join(out))


def profile(cloth_pts, zc, ca, cb, nb=NBIN, pct=92):
    band = (np.abs(cloth_pts[:, 2] - zc) < 3.0 / CM) & (np.abs(cloth_pts[:, 0]) < 11.0)
    ref = cloth_pts[band] if band.sum() > 200 else cloth_pts[np.abs(cloth_pts[:, 0]) < 11.0]
    cx, cy = float(np.median(ref[:, 0])), float(np.median(ref[:, 1]))
    th = np.arctan2(ref[:, 1] - cy, ref[:, 0] - cx)
    r = np.hypot(ref[:, 0] - cx, ref[:, 1] - cy)
    b = ((th + np.pi) / (2 * np.pi) * nb).astype(int) % nb
    prof = np.array([np.percentile(r[b == k], pct) if (b == k).any() else np.nan for k in range(nb)])
    idx = np.arange(nb); have = ~np.isnan(prof)
    prof = np.interp(idx, idx[have], prof[have], period=nb)
    prof = np.convolve(np.r_[prof[-4:], prof, prof[:4]], np.ones(9) / 9, "same")[4:-4]
    # cap local bulges (arms / holster side): the belt must follow the waist, not stick out
    prof = np.minimum(prof, np.median(prof) + 1.2 / CM)
    return cx, cy, prof


def build(src, dst, gap=0.40, height=5.2, thick=1.0, thin=1.2):
    nodes, skel, names, V = read_smd(src)
    pos = np.array([v[0] for v in V], float)
    nrm = np.array([v[1] for v in V], float)
    uv = np.array([v[2] for v in V], float)
    body = P.Smd(os.path.join(os.path.dirname(src), "body.smd"))
    cloth_pts, _ = P.surface_of(body.tri())
    zc = float(np.median(pos[:, 2]))
    cx, cy, prof = profile(cloth_pts, zc, None, None)
    th = np.arctan2(pos[:, 1] - cy, pos[:, 0] - cx)
    r = np.hypot(pos[:, 0] - cx, pos[:, 1] - cy)
    lab = P.components(pos)
    strap = np.zeros(len(pos), bool)
    for l in np.unique(lab):
        m = lab == l
        if float(np.ptp(r[m])) <= thin / CM:
            strap[m] = True
    if strap.sum() < 30:
        raise SystemExit("no strap found")
    z0 = float(np.median(pos[strap, 2]))
    zb, zt = z0 - height / 2 / CM, z0 + height / 2 / CM
    # keep every triangle that has no strap vertex: buckle, pouch, holster hanger.
    # each detail piece is shifted rigidly outwards so that it sits on the new belt (not inside it)
    Rout_all = prof[((th + np.pi) / (2 * np.pi) * NBIN).astype(int) % NBIN] + (gap + thick) / CM

    def shift_detail(p):
        m = (np.hypot(pos[:, 0] - cx, pos[:, 1] - cy) < np.hypot(p[0] - cx, p[1] - cy) + 1.6 / CM)
        return p

    keep = []
    ci = 0
    lab_tri = lab.reshape(-1, 3)
    seen = {}
    for i in range(len(V) // 3):
        sl = slice(3 * i, 3 * i + 3)
        if strap[sl].any():
            continue
        l = int(lab_tri[i][0])
        if l not in seen:
            m = (lab == l)
            rr = np.hypot(pos[m, 0] - cx, pos[m, 1] - cy)
            kk2 = ((th[m] + np.pi) / (2 * np.pi) * NBIN).astype(int) % NBIN
            d = float(np.clip(np.min(Rout_all[kk2] - rr), -0.5, 0.5))
            seen[l] = d
        d = seen[l]
        tri = []
        for k in range(3):
            p_, n_, uv_, w_ = V[3 * i + k]
            r0 = np.hypot(p_[0] - cx, p_[1] - cy)
            if r0 > 1e-6:
                k2 = ((np.arctan2(p_[1] - cy, p_[0] - cx) + np.pi) / (2 * np.pi) * NBIN).astype(int) % NBIN
                r1 = np.maximum(r0 + d, Rout_all[k2] - 0.02 / CM)
            else:
                r1 = r0
            a2 = np.arctan2(p_[1] - cy, p_[0] - cx)
            tri.append(([cx + np.cos(a2) * r1, cy + np.sin(a2) * r1, p_[2]], list(n_), list(uv_), dict(w_)))
        keep.append(tuple(tri))
    # texture + weights for the new strap: nearest original strap vertex
    tree = cKDTree(pos[strap])
    kk = np.where(strap)[0]
    # closed loop: 192 sectors x (inner/outer x bottom/top)
    ang = -np.pi + np.arange(NSEG + 1) * 2 * np.pi / NSEG
    bi = ((ang + np.pi) / (2 * np.pi) * NBIN).astype(int) % NBIN
    Rin = prof[bi] + gap / CM
    Rout = Rin + thick / CM
    ring = {}
    for layer, rr in (("in", Rin), ("out", Rout)):
        for lev, zz in (("bot", zb), ("top", zt)):
            ring[(layer, lev)] = np.stack([cx + np.cos(ang) * rr, cy + np.sin(ang) * rr,
                                           np.full(len(ang), zz)], 1)
    def vtx(p, n, q):
        d, j = tree.query(p)
        src_v = V[kk[j]]
        return (list(p), list(n), list(src_v[2]), dict(src_v[3]))
    quads = [("out", "bot", "out", "top"), ("in", "bot", "in", "top"),
             ("bot", "in", "bot", "out"), ("top", "in", "top", "out")]
    tris = list(keep)
    for a, b, kind in ((("out", "bot"), ("out", "top"), "rad"),
                       (("in", "bot"), ("in", "top"), "rad-"),
                       (("in", "bot"), ("out", "bot"), "bot"),
                       (("in", "top"), ("out", "top"), "top")):
        for i in range(NSEG):
            p00, p01 = ring[a][i], ring[b][i]
            p10, p11 = ring[a][i + 1], ring[b][i + 1]
            rad = np.array([np.cos(ang[i] + np.pi / NSEG), np.sin(ang[i] + np.pi / NSEG), 0.0])
            nrmf = rad if kind == "rad" else (-rad if kind == "rad-" else np.array([0, 0, 1.0 if kind == "top" else -1.0]))
            for tri in ((p00, p10, p11), (p00, p11, p01)):
                tris.append(tuple(vtx(p2, nrmf, None) for p2 in tri))
    out = os.path.join(dst, "part_belt.smd")
    write_smd(out, nodes, skel, tris)
    zc_all = float(np.median(pos[:, 2]))
    return {"kept_detail_tris": len(keep), "strap_tris_old": int(strap.sum() // 3),
            "strap_tris_new": int(len(tris) - len(keep)), "verts_out": int(len(tris) * 3),
            "z_band_cm": [round(zb * CM, 2), round(zt * CM, 2)],
            "gap_cm": gap, "height_cm": height, "thick_cm": thick,
            "belt_z_cm": round(zc_all * CM, 2)}


def render(src_dir, dst_dir, out_png):
    os.makedirs(os.path.dirname(out_png) or ".", exist_ok=True)
    J = F.joints(os.path.join(src_dir, "head.smd"))
    ctr = J["ValveBiped.Bip01_Spine1"] + np.array([0, 0, -2.4 * CM])
    base = []
    for name, part, col in (("body.smd", "body", None), ("head.smd", "head", None),
                            ("part_helmet.smd", "helmet", (52, 54, 50))):
        p_, n_, c_ = R.mesh(os.path.join(src_dir, name), part)
        base.append((p_, n_, c_ if col is None else np.tile(np.array(col, float), (len(p_), 1))))
    rows = []
    for tag, belt in (("before", os.path.join(src_dir, "part_belt.smd")),
                      ("v5 (belt wraps the waist)", os.path.join(dst_dir, "part_belt.smd"))):
        ms = list(base)
        for path, col in ((os.path.join(src_dir, "part_gear.smd"), (78, 74, 52)),
                          (os.path.join(src_dir, "part_vest.smd"), (92, 88, 62)),
                          (belt, (66, 48, 32))):
            p_, n_, _ = R.mesh(path, "vest")
            ms.append((p_, n_, np.tile(np.array(col, float), (len(p_), 1))))
        cells = []
        for az in (280, 300, 320, 0, 60):
            cells.append(("%s az%d" % (tag, az), R.render(ms, az, (480, 480), (ctr, 11), el=2)))
        rows.append(cells)
    R.sheet("waist belt v5", rows, out_png)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", default="compile/v16/modelsrc/humans/male_04/army/field")
    ap.add_argument("--out", default="kit_male_v5")
    ap.add_argument("--render", default="previews/kit_male_v5")
    ap.add_argument("--gap", type=float, default=0.40)
    ap.add_argument("--height", type=float, default=5.2)
    ap.add_argument("--thick", type=float, default=1.0)
    a = ap.parse_args()
    dst = os.path.join(a.out, "parts", "male_04", "army", "field")
    rep = build(os.path.join(a.src, "part_belt.smd"), dst, a.gap, a.height, a.thick)
    os.makedirs(a.out, exist_ok=True)
    json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=1)
    print(json.dumps(rep), flush=True)
    if a.render:
        render(a.src, dst, os.path.join(a.render, "belt_v5.jpg"))


if __name__ == "__main__":
    main()
