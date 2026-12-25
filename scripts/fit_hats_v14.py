#!/usr/bin/env python3
"""V14 women's headwear = V13 + smooth band seating + hair tucked under the hat.

  python3 scripts/fit_hats_v14.py --work /tmp/w --fit     -> /tmp/w/v14 (positions + metrics)
  python3 scripts/fit_hats_v14.py --work /tmp/w --render --out previews/headwear_v14
Geometry variants: peaked (common), peaked (party), cap, beret; each bare and _hair.
Cap and beret are identical in all 6 departments.
"""
import argparse, json, os
import numpy as np
from numba import njit
from scipy.ndimage import gaussian_filter1d, median_filter
import render_split_parts as R
import fit_field_female as F

CM = 1.905
NA = 72
DEPTS = ["fg", "army", "party", "gestapo", "komitet", "orpo"]
KINDS = [("peaked", "fg"), ("peaked", "party"), ("cap", "fg"), ("beret", "fg")]
HAIR_NO = {"peaked": 1, "cap": 2, "beret": 3}

def v13(o, dept, name):
    f = R.j("v13out", o, dept, name + ".smd")
    return f if os.path.exists(f) else R.v12(o, dept, name)

def az_of(p, c):
    return (np.arctan2(p[..., 0] - c[0], -(p[..., 1] - c[1])) % (2 * np.pi)) / (2 * np.pi) * NA

def periodic(values):
    i = np.arange(NA); ok = ~np.isnan(values)
    return np.interp(i, i[ok], values[ok], period=NA)

@njit(cache=False)
def rays(org, dirs, v0, e1, e2):
    """nearest and farthest hit distance for every ray (nan = miss)"""
    near = np.full(len(org), np.nan); far = np.full(len(org), np.nan)
    for i in range(len(org)):
        ox, oy, oz = org[i]; dx, dy, dz = dirs[i]
        for k in range(len(v0)):
            ax, ay, az = e2[k]; bx, by, bz = e1[k]
            hx = dy * az - dz * ay; hy = dz * ax - dx * az; hz = dx * ay - dy * ax
            det = bx * hx + by * hy + bz * hz
            if abs(det) < 1e-9:
                continue
            f = 1.0 / det
            sx = ox - v0[k, 0]; sy = oy - v0[k, 1]; sz = oz - v0[k, 2]
            u = f * (sx * hx + sy * hy + sz * hz)
            if u < 0 or u > 1:
                continue
            qx = sy * bz - sz * by; qy = sz * bx - sx * bz; qz = sx * by - sy * bx
            v = f * (dx * qx + dy * qy + dz * qz)
            if v < 0 or u + v > 1:
                continue
            t = f * (ax * qx + ay * qy + az * qz)
            if t > 0:
                if not t >= near[i]:
                    near[i] = t
                if not t <= far[i]:
                    far[i] = t
    return near, far

def cast(tri, org, dirs):
    return rays(np.ascontiguousarray(org, np.float64), np.ascontiguousarray(dirs, np.float64),
                tri[:, 0].copy(), tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])

Z0 = np.arange(-1.0, 6.01, 0.15)          # heights relative to the ray centre (about eye level)

def band_profile(hat, head, c):
    """per azimuth: rim height, inner radius of the hat wall 0.5 above the rim, head radius there"""
    ang = (np.arange(NA) + 0.5) / NA * 2 * np.pi
    d = np.stack([np.sin(ang), -np.cos(ang), 0 * ang], 1)
    D = np.repeat(d, len(Z0), 0)
    O = np.tile(c, (len(D), 1)); O[:, 2] += np.tile(Z0, NA)
    hn = cast(hat, O, D)[0].reshape(NA, len(Z0))
    sk = cast(head, O, D)[1].reshape(NA, len(Z0))
    zr, rin, rhead = (np.full(NA, np.nan) for _ in range(3))
    for k in range(NA):
        ok = np.where(~np.isnan(hn[k]) & ~np.isnan(sk[k]) & (hn[k] < sk[k] + 1.8) & (hn[k] > sk[k] - 1.0))[0]
        if not len(ok):
            continue
        j = min(ok[0] + 3, len(Z0) - 1)
        if np.isnan(hn[k, j]) or np.isnan(sk[k, j]):
            j = ok[0]
        zr[k] = c[2] + Z0[ok[0]]; rin[k] = hn[k, j]; rhead[k] = sk[k, j]
    zr, rin, rhead = periodic(zr), periodic(rin), periodic(rhead)
    return median_filter(zr, 5, mode="wrap"), rin, rhead

def interp_az(values, a):
    return np.interp(a - 0.5, np.arange(NA), values, period=NA)

def seat(pos, head, c, target):
    """move the band radially onto the head; visor follows its azimuth, crown top stays"""
    zr, rin, rhead = band_profile(pos, head, c)
    gap = median_filter(rin - rhead, 7, mode="wrap")         # ignore ears / single spikes
    d = gaussian_filter1d(np.clip(target - gap, -0.8, 0.6), 2.5, mode="wrap")
    a = az_of(pos, c); rim = interp_az(zr, a)
    top = pos[..., 2].max()
    w = np.clip((top - pos[..., 2]) / np.maximum(top - rim - 1.0, 0.8), 0, 1)
    vec = pos[..., :2] - np.array(c[:2]); r = np.linalg.norm(vec, axis=-1)
    r2 = np.maximum(r + interp_az(d, a) * w * np.clip(r / 1.5, 0, 1), 0)
    q = pos.copy()
    q[..., :2] = np.array(c[:2]) + vec * (r2 / np.maximum(r, 1e-9))[..., None]
    return q

def outside(hat, pts, c):
    """signed outward distance of pts beyond the hat's outer wall (nan = no hat in that direction)"""
    v = pts - c; d = np.linalg.norm(v, axis=1)
    far = cast(hat, np.tile(c, (len(pts), 1)), v / d[:, None])[1]
    return d - far

def cover(pos, pts, c, margin=0.12):
    """push the crown out locally wherever skull still comes through"""
    for _ in range(4):
        over = outside(pos, pts, c) + margin
        bad = np.nan_to_num(over, nan=-1) > 0
        if not bad.any():
            break
        u = (pts[bad] - c) / np.linalg.norm(pts[bad] - c, axis=1)[:, None]
        V, inv = np.unique(np.round(pos.reshape(-1, 3), 4), axis=0, return_inverse=True)
        v = V - c; dist = np.linalg.norm(v, axis=1); vu = v / dist[:, None]
        need = np.zeros(len(V))
        for i in range(0, len(u), 100):
            ang = np.arccos(np.clip(vu @ u[i:i + 100].T, -1, 1))
            need = np.maximum(need, (np.exp(-(ang / 0.45) ** 2) * over[bad][i:i + 100]).max(1))
        pos = (c + vu * (dist + need)[:, None])[inv.ravel()].reshape(pos.shape)
    return pos

def hradius(tri, pts, c):
    """distance from the vertical head axis to the skin, at the height and azimuth of every point"""
    d = pts - c; d[:, 2] = 0
    r = np.linalg.norm(d, axis=1); u = d / np.maximum(r, 1e-9)[:, None]
    o = np.tile(c, (len(pts), 1)); o[:, 2] = pts[:, 2]
    return r, u, cast(tri, o, u)[1]

def tuck(hair, hat, c, head, lift=1.6):
    """close the skin strip under the rim and keep the hair between skin and hat"""
    p = hair.reshape(-1, 3); V, inv = np.unique(np.round(p, 4), axis=0, return_inverse=True)
    inv = inv.ravel(); V = V.copy(); T = inv.reshape(-1, 3)
    E = np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1)
    E, n = np.unique(E, axis=0, return_counts=True)
    edge = np.unique(E[n == 1])                                   # open borders of the hair cards
    zr = interp_az(band_profile(hat, head, c)[0], az_of(V[edge], c))
    up = (zr - V[edge, 2] > -0.3) & (zr - V[edge, 2] < lift)
    k = edge[up]
    if len(k):                                                    # top border goes up, under the rim
        r, u, h0 = hradius(head, V[k], c)
        q = V[k].copy(); q[:, 2] = zr[up] + 0.3
        _, _, h1 = hradius(head, q, c)
        off = np.clip(np.nan_to_num(r - h0, nan=0.1), 0.05, 0.3)
        ok = ~np.isnan(h1) & ~np.isnan(h0)
        q[:, :2] = c[:2] + u[:, :2] * (h1 + off)[:, None]
        V[k[ok]] = q[ok]
    v = V - c; d = np.linalg.norm(v, axis=1); u = v / d[:, None]
    org = np.tile(c, (len(u), 1))
    t = cast(hat, org, u)[0]                                      # inner wall of the hat
    skin = cast(head, org, u)[1]
    over = np.nan_to_num(d - (t - 0.08), nan=-1) > 0
    low = np.nan_to_num(np.fmin(t - 0.04, skin + 0.05) - d, nan=-1) > 0
    new = np.where(over, np.fmax(t - 0.08, np.fmin(skin + 0.05, t - 0.02)), d)
    new = np.where(~over & low & ~np.isnan(t), np.fmin(t - 0.04, skin + 0.05), new)
    V = c + u * new[:, None]
    return V[inv].reshape(hair.shape)

def head_data(o):
    h = F.head_marks(F.paths(o)[0])
    names, mi, p, _ = R.load(F.paths(o)[0])
    tri = p[np.array(["hair" not in m.lower() and "eyelash" not in m.lower() and "eyeball" not in m.lower() for m in names])[mi]]
    if o == "female_hawke":
        tri = np.concatenate([tri, R.load(os.path.join(os.path.dirname(F.paths(o)[0]), "fix05_bare_scalp.smd"))[2]])
    return np.array([0.0, (h["y0"] + h["y1"]) / 2, h["eye"] + 0.3]), h["skull"], tri

def metrics(hat, hair, skull, tri, c):
    zr, rin, rhead = band_profile(hat, tri, c)
    gap = (rin - rhead) * CM
    pts = skull[skull[:, 2] > interp_az(zr, az_of(skull, c)) + 0.5]
    pts = pts[:: max(1, len(pts) // 1500)]
    o = np.nan_to_num(outside(hat, pts, c), nan=-1) if len(pts) else np.array([-1.0])
    m = {"skull_through_pct": round(float((o > 0).mean()) * 100, 1),
         "rim_gap_cm_median": round(float(np.median(gap)), 2), "rim_gap_cm_max": round(float(np.percentile(gap, 95)), 2)}
    if hair is not None:
        hv = hair.reshape(-1, 3); hv = hv[:: max(1, len(hv) // 1500)]
        m["hair_through_pct"] = round(float((np.nan_to_num(outside(hat, hv, c), nan=-1) > 0).mean()) * 100, 1)
    return m

def top_poke(head, hat, hair):  # noqa
    flat = lambda p, col: (p, np.tile([0, 0, 1.0], (len(p), 3, 1)), np.tile(np.array(col, float), (len(p), 1)))
    pts = hat.reshape(-1, 3); box = ((pts.min(0) + pts.max(0)) / 2, 16)
    only = np.asarray(R.render([flat(hat, (0, 0, 0))], 0, (240, 240), box, 89, 1))
    sc = [flat(hat, (0, 0, 0)), flat(head, (255, 0, 0))] + ([flat(hair, (255, 0, 0))] if hair is not None else [])
    both = np.asarray(R.render(sc, 0, (240, 240), box, 89, 1))
    inside = only[..., 0] < 40
    return round(100.0 * float((inside & (both[..., 0] > 80) & (both[..., 1] < 40)).sum()) / max(int(inside.sum()), 1), 1)

def smd_names(kind, suffix):
    return "hat_%s%s" % (kind, suffix)

def fit(women=None):
    out = R.j("v14"); os.makedirs(out, exist_ok=True)
    report, store = {}, {}
    tag = "_" + women[0] if women else ""
    for o in women or R.WOMEN:
        c, skull, head = head_data(o)
        for kind, dept in KINDS:
            for suffix in ("", "_hair"):
                name = smd_names(kind, suffix)
                key = "%s/%s/%s" % (o, "party" if dept == "party" else "common", name)
                old = R.load(v13(o, dept, name))[2]
                target = 0.28 if suffix else 0.15
                new = seat(old, head, c, target)
                above = skull[skull[:, 2] > band_profile(new, head, c)[0].mean() + 0.3]
                new = cover(new, above[:: max(1, len(above) // 700)], c)
                hair_old = hair_new = None
                hp = v13(o, "fg", "fix05_hair_hat%d" % HAIR_NO[kind])
                if suffix and os.path.exists(hp):
                    hair_old = R.load(hp)[2]
                    hair_new = tuck(hair_old, new, c, head)
                    store["%s/common/fix05_hair_hat%d%s" % (o, HAIR_NO[kind], "_party" if dept == "party" else "")] = hair_new
                store[key] = new
                m = {"V13": metrics(old, hair_old, skull, head, c), "V14": metrics(new, hair_new, skull, head, c)}
                m["V13"]["top_view_poke_pct"] = top_poke(head, old, hair_old)
                m["V14"]["top_view_poke_pct"] = top_poke(head, new, hair_new)
                report[key] = m
                print(key, "V13", m["V13"], "\n     V14", m["V14"], flush=True)
    np.savez_compressed(os.path.join(out, "positions%s.npz" % tag), **{k: v.astype(np.float32) for k, v in store.items()})
    json.dump(report, open(os.path.join(out, "report%s.json" % tag), "w"), indent=1)

def merge():
    d = R.j("v14"); pos, rep = {}, {}
    for f in sorted(os.listdir(d)):
        if f.startswith("positions_"):
            z = np.load(os.path.join(d, f)); pos.update({k: z[k] for k in z.files})
        if f.startswith("report_"):
            rep.update(json.load(open(os.path.join(d, f))))
    np.savez_compressed(os.path.join(d, "positions.npz"), **pos)
    json.dump(rep, open(os.path.join(d, "report.json"), "w"), indent=1)
    print(len(pos), "meshes,", len(rep), "cases")

def retuck():
    """redo only the hair meshes on top of already fitted hats"""
    f = R.j("v14", "positions.npz"); P = dict(np.load(f)); rep = json.load(open(R.j("v14", "report.json")))
    for o in R.WOMEN:
        c, skull, head = head_data(o)
        for kind, dept in KINDS:
            part = "party" if dept == "party" else "common"
            hp = v13(o, "fg", "fix05_hair_hat%d" % HAIR_NO[kind])
            hk = "%s/common/fix05_hair_hat%d%s" % (o, HAIR_NO[kind], "_party" if part == "party" else "")
            if os.path.exists(hp):
                hat = P["%s/%s/hat_%s_hair" % (o, part, kind)].astype(float)
                new = tuck(R.load(hp)[2], hat, c, head); P[hk] = new.astype(np.float32)
                m = rep["%s/%s/hat_%s_hair" % (o, part, kind)]["V14"]
                m.update(metrics(hat, new, skull, head, c)); m["top_view_poke_pct"] = top_poke(head, hat, new)
        print("retuck", o, flush=True)
    np.savez_compressed(f, **P); json.dump(rep, open(R.j("v14", "report.json"), "w"), indent=1)

def renders(out):
    os.makedirs(out, exist_ok=True)
    P = np.load(R.j("v14", "positions.npz"))
    views = [("front", 0, 0), ("side", 90, 0), ("back", 180, 0), ("below f", 0, -35), ("below side", 90, -30), ("top", 0, 75)]
    for o in R.WOMEN:
        body = R.base_body(o); box = R.head_box(o, body); c = box[0]; box = ((c[0], c[1], c[2] + 0.5), 14.5)
        if o == "female_hawke":                     # her scalp is a separate mesh
            sp = os.path.join(os.path.dirname(F.paths(o)[0]), "fix05_bare_scalp.smd")
            _, _, p, n = R.load(sp); body = body + [(p, n, np.tile((196.0, 156, 132), (len(n), 1)))]
        rows = []
        for kind, dept in KINDS:
            for suffix in ("", "_hair"):
                name = smd_names(kind, suffix); part = "party" if dept == "party" else "common"
                src = v13(o, dept, name); names, mi, _, n = R.load(src)
                col = np.array([R.colour(x, "cap") for x in names], float)[mi]
                meshes = body + [(P["%s/%s/%s" % (o, part, name)].astype(float), n, col)]
                hk = "%s/common/fix05_hair_hat%d%s" % (o, HAIR_NO[kind], "_party" if dept == "party" else "")
                if suffix and hk in P.files:
                    hs = v13(o, "fg", "fix05_hair_hat%d" % HAIR_NO[kind]); hn = R.load(hs)[3]
                    meshes.append((P[hk].astype(float), hn, np.tile((48.0, 36, 30), (len(hn), 1))))
                tag = kind + suffix + (" party" if dept == "party" else "")
                rows.append([("%s | %s" % (tag, v), R.render(meshes, az, (270, 270), box, el=el)) for v, az, el in views])
        R.sheet("%s: headwear V14 (all departments)" % o, rows, os.path.join(out, "v14_%s.jpg" % o))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True); ap.add_argument("--out", default="previews/headwear_v14")
    ap.add_argument("--fit", action="store_true"); ap.add_argument("--render", action="store_true")
    ap.add_argument("--only", nargs="*"); ap.add_argument("--merge", action="store_true"); ap.add_argument("--retuck", action="store_true")
    a = ap.parse_args(); R.W = a.work
    if a.fit: fit(a.only)
    if a.merge: merge()
    if a.retuck: retuck()
    if a.render: renders(a.out)
