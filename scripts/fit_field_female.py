#!/usr/bin/env python3
"""Per-woman fit of the field kit (helmet, knee pads, elbow pads, hair under helmet).

  python3 scripts/fit_field_female.py --work /tmp/w --fit    # write /tmp/w/fit2 + metrics
  python3 scripts/fit_field_female.py --work /tmp/w --render --out previews/field_fit_v2
Only vertex positions change; UVs, weights, materials, skeleton stay as in field_sets_v1.
--work layout: see render_split_parts.py. Needs numpy, scipy, numba, pillow.
"""
import argparse, json, os
import numpy as np
from scipy.ndimage import gaussian_filter1d, median_filter, distance_transform_edt
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
import render_split_parts as R

CM = 1.905

# ------------------------------------------------------------ io
def joints(path):
    """world joint positions of the SMD reference pose"""
    L = open(path, errors="replace").read().split("\n")
    names, par = {}, {}
    i = L.index("nodes") + 1
    while L[i].strip() != "end":
        a, rest = L[i].split(None, 1)
        names[int(a)] = rest.split('"')[1]; par[int(a)] = int(rest.split('"')[2]); i += 1
    i = next(k for k in range(i, len(L)) if L[k].strip().startswith("time")) + 1
    W = {}
    while L[i].strip() != "end" and not L[i].startswith("time"):
        v = L[i].split(); n = int(v[0])
        x, y, z, rx, ry, rz = map(float, v[1:7])
        cx, sx, cy, sy, cz, sz = np.cos(rx), np.sin(rx), np.cos(ry), np.sin(ry), np.cos(rz), np.sin(rz)
        M = np.eye(4)
        M[:3, :3] = (np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]]) @
                     np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]]) @
                     np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]]))
        M[:3, 3] = x, y, z
        W[n] = W[par[n]] @ M if par[n] >= 0 else M
        i += 1
    return {names[n]: W[n][:3, 3] for n in W}

def write_smd(src, dst, pos):
    """copy src, replace triangle vertex positions (n,3,3)"""
    L = open(src, errors="replace").read().split("\n")
    i = next(k for k, s in enumerate(L) if s.strip() == "triangles") + 1
    t = 0
    while L[i].strip() != "end":
        for k in range(3):
            v = L[i + 1 + k].split()
            v[1:4] = ["%.6f" % c for c in pos[t, k]]
            L[i + 1 + k] = " ".join(v)
        i += 4; t += 1
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w").write("\n".join(L))

def sample(tri, density=150):
    rng = np.random.default_rng(1)
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1) / 2
    k = rng.choice(len(tri), int(area.sum() * density) + 1, p=area / area.sum())
    a, b = np.sqrt(rng.random(len(k))), rng.random(len(k))
    return tri[k, 0] * (1 - a)[:, None] + tri[k, 1] * (a * (1 - b))[:, None] + tri[k, 2] * (a * b)[:, None]

# ------------------------------------------------------------ limb coordinates
class Limb:
    """cylindrical coords (theta, axial) round a two-bone chain, joint = the middle point"""
    NT, DA, A0, NA = 48, 0.5, -9.0, 36

    def __init__(self, a, b, c):
        self.b = b
        self.d0 = (b - a) / np.linalg.norm(b - a); self.d1 = (c - b) / np.linalg.norm(c - b)
        t = self.d0 + self.d1; self.t = t / np.linalg.norm(t)

    def coords(self, p):
        q = p - self.b
        d = np.where((q @ self.t < 0)[..., None], self.d0, self.d1)
        ax = (q * d).sum(-1)
        rad = q - ax[..., None] * d
        e1 = np.array([0, -1.0, 0]) - d * (-d[..., 1:2]); e1 /= np.linalg.norm(e1, axis=-1, keepdims=True)
        e2 = np.cross(d, e1)
        th = np.arctan2((rad * e2).sum(-1), (rad * e1).sum(-1))
        r = np.linalg.norm(rad, axis=-1)
        return th, ax, r, rad / np.maximum(r, 1e-9)[..., None], d

    def surface(self, pts, rmax):
        """outer radius of the body on a (theta, axial) grid"""
        th, ax, r, _, _ = self.coords(pts)
        ti = ((th + np.pi) / (2 * np.pi) * self.NT).astype(int) % self.NT
        ai = np.floor((ax - self.A0) / self.DA).astype(int)
        ok = (r < rmax) & (ai >= 0) & (ai < self.NA)
        G = np.zeros((self.NT, self.NA))
        np.maximum.at(G, (ti[ok], ai[ok]), r[ok])
        idx = distance_transform_edt(G == 0, return_distances=False, return_indices=True)
        G = G[tuple(idx)]
        G = median_filter(G, 3, mode="wrap")
        self.G = np.maximum(gaussian_filter1d(gaussian_filter1d(G, 1.2, axis=0, mode="wrap"), 0.8, axis=1), G - 0.05)
        return self

    def radius(self, th, ax):
        x = (th + np.pi) / (2 * np.pi) * self.NT - 0.5
        y = np.clip((ax - self.A0) / self.DA - 0.5, 0, self.NA - 1.001)
        x0 = np.floor(x).astype(int); y0 = y.astype(int); fx = x - x0; fy = y - y0
        G = self.G
        return ((1 - fx) * ((1 - fy) * G[x0 % self.NT, y0] + fy * G[x0 % self.NT, y0 + 1])
                + fx * ((1 - fy) * G[(x0 + 1) % self.NT, y0] + fy * G[(x0 + 1) % self.NT, y0 + 1]))

def limbs(J, kind, body_pts):
    out = {}
    for s, sign in (("L", 1), ("R", -1)):
        n = lambda b: J["ValveBiped.Bip01_%s_%s" % (s, b)]
        chain = ("Thigh", "Calf", "Foot") if kind == "knee" else ("UpperArm", "Forearm", "Hand")
        lb = Limb(*[n(b) for b in chain])
        if np.sign(lb.b[0]) != sign:
            sign = int(np.sign(lb.b[0]))
        out[sign] = lb.surface(body_pts[body_pts[:, 0] * sign > 0.05], 6.0 if kind == "knee" else 3.6)
    return out

def wrap_pad(pos, lbs, gap=0.12, axial_scale=1.0, flat=0.55):
    """put the pad's inner side on the limb, keeping each vertex's height above that inner side"""
    new = pos.copy()
    for sign, lb in lbs.items():
        side = np.sign(pos[..., 0].mean(1)) == sign
        p = pos[side].reshape(-1, 3)
        th, ax, r, u, d = lb.coords(p)
        bins = ((th + np.pi) / (2 * np.pi) * 36).astype(int) % 36
        rin = np.full(36, np.nan)
        for b in range(36):
            if (bins == b).any():
                rin[b] = np.percentile(r[bins == b], 3)
        i = np.arange(36); ok = ~np.isnan(rin)
        rin = gaussian_filter1d(np.interp(i, i[ok], rin[ok], period=36), 1.0, mode="wrap")
        rp = np.interp((th + np.pi) / (2 * np.pi) * 36 - 0.5, i, rin, period=36)
        mid = (ax.min() + ax.max()) / 2
        ax2 = mid + (ax - mid) * axial_scale
        h = np.maximum(r - rp, 0)
        h = np.where(h > 0.25, 0.25 + (h - 0.25) * flat, h)
        r2 = lb.radius(th, ax2) + gap + h
        q = lb.b + ax2[:, None] * d + r2[:, None] * u
        new[side] = q.reshape(-1, 3, 3)
    return new

def pad_metrics(pos, lbs):
    """straps only (behind / away from the cup): stand-off from the body and sinking, cm"""
    p = sample(pos, 60)
    off = []
    for sign, lb in lbs.items():
        q = p[np.sign(p[:, 0]) == sign]
        th, ax, r, _, _ = lb.coords(q)
        h = r - lb.radius(th, ax)
        ti = ((th + np.pi) / (2 * np.pi) * 36).astype(int) % 36
        inner = np.array([h[ti == b].min() for b in range(36) if (ti == b).any()])
        off.append(inner)
    off = np.concatenate(off) * CM
    return {"strap_gap_median": round(float(np.median(off)), 2), "strap_gap_max": round(float(off.max()), 2),
            "sunk_max": round(float(-min(off.min(), 0)), 2)}

# ------------------------------------------------------------ helmet
def head_marks(path):
    names, mi, p, _ = R.load(path)
    scalp = os.path.join(os.path.dirname(path), "fix05_bare_scalp.smd")
    if "female_hawke" in path:          # hawke's head.smd is a face mask only: add the bare scalp
        n2, mi2, p2, _ = R.load(scalp)
        mi = np.concatenate([mi, mi2 + len(names)]); p = np.concatenate([p, p2]); names = names + ["scalp_skin"]*len(n2)
    skin = np.array([not ("hair" in m.lower() or "eyelash" in m.lower()) for m in names])[mi]
    eye = np.array(["eyeball" in m.lower() for m in names])[mi]
    mouth = np.array(["mouth" in m.lower() for m in names])[mi]
    E = p[eye].reshape(-1, 3).mean(0)
    v = p[skin & ~eye].reshape(-1, 3)
    up = v[v[:, 2] > E[2] + 1.0]
    mz = p[mouth].reshape(-1, 3)[:, 2].mean() if mouth.any() else E[2] - 3.0   # fang/hawke: no mouth material
    back = up[:, 1].min() + 8.6       # rochelle's bun is part of head.smd, not of the skull
    up = up[up[:, 1] < back]
    skull = sample(p[skin & ~eye], 12)
    skull = skull[skull[:, 1] < back + 0.2]
    return dict(eye=E[2], mouth=mz, top=up[:, 2].max(),
                cx=0.0, w=np.abs(up[:, 0]).max() * 2, y0=up[:, 1].min(), y1=up[:, 1].max(),
                skull=skull)

def transfer(pos, m, f):
    """male_04 helmet -> this head, by skull width/depth/height and eye-mouth distance"""
    q = pos.copy()
    q[..., 0] = pos[..., 0] * f["w"] / m["w"]
    q[..., 1] = (pos[..., 1] - (m["y0"] + m["y1"]) / 2) * (f["y1"] - f["y0"]) / (m["y1"] - m["y0"]) + (f["y0"] + f["y1"]) / 2
    dz = pos[..., 2] - m["eye"]
    kz = np.where(dz > 0, (f["top"] - f["eye"]) / (m["top"] - m["eye"]), (f["eye"] - f["mouth"]) / (m["eye"] - m["mouth"]))
    q[..., 2] = f["eye"] + dz * kz
    return q

def centre(h):
    return np.array([0.0, (h["y0"] + h["y1"]) / 2, h["eye"] + 0.3])

def ray_hit(o, dirs, tri):
    """farthest hit of rays from o = the outer wall of the double-walled dome (inf = miss).
    The inner wall runs inside the skull even on male_04 and is never visible."""
    v0 = tri[:, 0]; e1 = tri[:, 1] - v0; e2 = tri[:, 2] - v0
    s = o - v0; q = np.cross(s, e1)
    best = np.full(len(dirs), -np.inf)
    for i in range(0, len(dirs), 200):
        d = dirs[i:i + 200]
        h = np.cross(d[:, None, :], e2[None])
        a = (h * e1[None]).sum(-1)
        with np.errstate(divide="ignore", invalid="ignore"):
            f = 1.0 / a
            u = f * (h * s[None]).sum(-1)
            v = f * (d @ q.T)
            t = f * (e2 * q).sum(-1)
        ok = (np.abs(a) > 1e-9) & (u >= 0) & (v >= 0) & (u + v <= 1) & (t > 0)
        best[i:i + 200] = np.where(ok, t, -np.inf).max(1)
    return np.where(best > 0, best, np.inf)

def shell(helmet, h):
    """the dome only: the connected piece that reaches the top (liner straps, lamp, chinstrap excluded)"""
    V = np.round(helmet.reshape(-1, 3), 3)
    u, inv = np.unique(V, axis=0, return_inverse=True)
    T = inv.reshape(-1, 3)
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]])
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u), len(u))), directed=False)
    return helmet[lab[T[:, 0]] == lab[u[:, 2].argmax()]]

def clearance(helmet, h):
    """skull -> helmet distance along rays from the head centre, cm; crown = above the brow"""
    c = centre(h)
    pts = h["skull"][h["skull"][:, 2] > h["eye"] + 1.2]
    pts = pts[:: max(1, len(pts) // 2000)]
    d = np.linalg.norm(pts - c, axis=1)
    t = ray_hit(c, (pts - c) / d[:, None], shell(helmet, h))
    ok = np.isfinite(t)
    return (t[ok] - d[ok]) * CM, float(ok.mean())

def stats(helmet, h):
    g, cov = clearance(helmet, h)
    return {"through_pct": round(float((g < 0).mean()) * 100, 1), "gap_p5": round(float(np.percentile(g, 5)), 2),
            "gap_median": round(float(np.median(g)), 2), "gap_p95": round(float(np.percentile(g, 95)), 2),
            "covered_pct": round(cov * 100, 1)}

def brim(helmet, h):
    """height of the front edge of the dome above the eyes"""
    v = shell(helmet, h).reshape(-1, 3)
    v = v[np.abs(v[:, 0]) < 1.8]
    v = v[v[:, 1] < v[:, 1].min() + 0.6]
    return float(v[:, 2].min() - h["eye"])

def strap_to_face(q, base, f):
    """chinstrap: top follows the fitted dome, the lower part stays on this woman's chin"""
    V = np.round(base.reshape(-1, 3), 3)
    dome = set(map(tuple, np.round(shell(base, f).reshape(-1, 3), 3)))
    loose = np.array([tuple(v) not in dome for v in V]).reshape(base.shape[:2])
    w = np.clip((f["eye"] - base[..., 2]) / 3.0, 0, 1) * loose
    return q + (base - q) * w[..., None]

def fit_helmet(base, m, f, ref, ref_brim):
    c = centre(f); best = None
    for s in np.arange(0.92, 1.101, 0.02):
        for dz in np.arange(-0.9, 0.61, 0.15):
            q = c + (base - c) * s + np.array([0, 0, dz])
            st = stats(q, f)
            br = brim(q, f)
            score = (abs(st["gap_median"] - ref["gap_median"]) + abs(st["gap_p5"] - ref["gap_p5"])
                     + 3.0 * st["through_pct"] + 0.03 * abs(st["covered_pct"] - ref["covered_pct"]) + 3.0 * abs(br - ref_brim))
            if best is None or score < best[0]:
                best = (score, q, float(round(s, 2)), float(round(dz, 2)))
    return strap_to_face(best[1], base, f), best[2], best[3]

def tuck_hair(hair, helmet, h):
    """pull hair that sticks out of the helmet shell back under it"""
    c = centre(h); p = hair.reshape(-1, 3); v = p - c
    d = np.linalg.norm(v, axis=1); u = v / d[:, None]
    t = ray_hit(c, u, shell(helmet, h))
    out = np.isfinite(t) & (d > t - 0.55) & (u[:, 2] > -0.25)
    p2 = p.copy(); p2[out] = c + u[out] * (t[out] - 0.55)[:, None]
    return p2.reshape(-1, 3, 3), float(out.mean())

# ------------------------------------------------------------ pipeline
def paths(o):
    src = os.path.join(R.W, "z/field/modelsrc", o, "army")
    if o in R.MEN:
        head = body = os.path.join(R.W, "men", o, "body.smd"); head = os.path.join(R.W, "men", o, "head.smd")
        return head, body, body, src
    return R.v12(o, "common", "head"), R.v12(o, "fg", "native_f_pants_in_boots"), R.v12(o, "fg", "upper_long"), src

def limb_sets(o):
    head, legs, arms, _ = paths(o)
    J = joints(head)
    return (limbs(J, "knee", sample(R.load(legs)[2], 60)),
            limbs(J, "elbow", sample(R.load(arms)[2], 60)))

def native_hair_path(o):
    d = os.path.join(R.W, R.SRC, o, "fg")
    f = [x for x in os.listdir(d) if x.startswith("native_") and x.endswith("_hair.smd")]
    return os.path.join(d, f[0]) if f else None

def fit():
    out = os.path.join(R.W, "fit2"); report = {}
    m = head_marks(paths("male_04")[0])
    male_helmet = R.load(os.path.join(paths("male_04")[3], "field_helmet.smd"))[2]
    ref = stats(male_helmet, m)
    for o in R.MEN:
        head, _, _, src = paths(o); knee, elbow = limb_sets(o)
        report[o] = {"helmet": stats(R.load(src + "/field_helmet.smd")[2], head_marks(head)),
                     "knee": pad_metrics(R.load(src + "/part_knee.smd")[2], knee),
                     "elbow": pad_metrics(R.load(src + "/part_elbow.smd")[2], elbow)}
        print(o, report[o], flush=True)
    for o in R.WOMEN:
        head, _, _, src = paths(o); f = head_marks(head); knee, elbow = limb_sets(o); dst = os.path.join(out, o)
        r = report[o] = {}
        old = R.load(src + "/field_helmet.smd")[2]
        new, s, dz = fit_helmet(transfer(male_helmet, m, f), m, f, ref, brim(male_helmet, m))
        write_smd(src + "/field_helmet.smd", dst + "/field_helmet.smd", new)
        r["helmet"] = {"brim_above_eyes": {"male_04": round(brim(male_helmet, m), 2), "before": round(brim(old, f), 2), "after": round(brim(new, f), 2)},
                       "before": stats(old, f), "after": stats(new, f), "extra_scale": s, "extra_dz": dz}
        for name, lbs, ax in (("knee", knee, 1.0), ("elbow", elbow, 1.3)):
            f_in = src + "/part_%s.smd" % name; pos = R.load(f_in)[2]
            q = wrap_pad(pos, lbs, axial_scale=ax)
            write_smd(f_in, dst + "/part_%s.smd" % name, q)
            r[name] = {"before": pad_metrics(pos, lbs), "after": pad_metrics(q, lbs)}
        h = native_hair_path(o)
        if h:
            q, frac = tuck_hair(R.load(h)[2], new, f)
            write_smd(h, dst + "/field_hair.smd", q)
            r["hair_tucked_pct"] = round(frac * 100, 1)
        print(o, r, flush=True)
    r = {"male_04_reference": ref, **report}
    json.dump(r, open(os.path.join(out, "fit_report.json"), "w"), indent=1)

# ------------------------------------------------------------ renders
def cells(label, meshes, box, views, size=(220, 220)):
    return [("%s %s" % (label, n), R.render(meshes, az, size, box, el=el)) for n, az, el in views]

def around(el_list):
    return [("az%d" % az, az, el) for el in el_list for az in (0, 45, 90, 135, 180, 270)]

def dress(o, ver):
    """-> body, helmet, knee, elbow, hair(or None); ver 'old' = field_sets_v1, 'new' = fitted"""
    src = paths(o)[3]; fitted = os.path.join(R.W, "fit2", o)
    d = src if ver == "old" or o in R.MEN else fitted
    hair = None
    if o not in R.MEN:
        h = native_hair_path(o)
        if h:
            hair = R.mesh(h if ver == "old" else fitted + "/field_hair.smd", "hair")
    return (R.base_body(o), R.mesh(d + "/field_helmet.smd", "helmet"),
            R.mesh(d + "/part_knee.smd", "knee"), R.mesh(d + "/part_elbow.smd", "elbow"), hair)

def renders(out):
    os.makedirs(out, exist_ok=True)
    for o in R.WOMEN:
        rows_h, rows_p = [], []
        for ver, tag in (("old", "BEFORE"), ("new", "AFTER")):
            body, helmet, knee, elbow, hair = dress(o, ver)
            ms = body + [helmet] + ([hair] if hair else [])
            box = R.head_box(o, body); c = box[0]; box = ((c[0], c[1], c[2] + 0.3), 15)
            headonly = [body[0], helmet] + ([hair] if hair else [])
            rows_h.append(cells(tag, ms, box, [("front", 0, 0), ("45", 45, 0), ("side", 90, 0), ("135", 135, 0),
                                              ("back", 180, 0), ("other side", 270, 0), ("TOP", 0, 89)])
                          + cells(tag, headonly, box, [("BOTTOM, head only", 0, -89)]))
            rows_h.append(cells(tag, ms, box, [("above f", 0, 45), ("above 45", 45, 45), ("above side", 90, 45), ("above back", 180, 45),
                                              ("below f", 0, -35), ("below 45", 45, -35), ("below side", 90, -35), ("below back", 180, -35)]))
            full = body + [knee, elbow]
            rows_p.append(cells(tag, full, ((0, 0, 19.5), 14), [("knee front", 0, 0), ("45", 45, 0), ("side", 90, 0), ("135", 135, 0),
                                              ("back", 180, 0), ("other side", 270, 0), ("above", 30, 50), ("below", 30, -50)]))
            e = R.elbow_centre(elbow)
            rows_p.append(cells(tag, full, (e, 11), [("elbow front", 0, 5), ("45", 45, 5), ("side", 90, 5), ("135", 135, 5),
                                              ("back", 180, 5), ("225", 225, 5), ("above", 140, 50), ("below", 140, -50)]))
        R.sheet("%s: field helmet, BEFORE (v1) / AFTER (v2)" % o, rows_h, os.path.join(out, "helmet_%s.jpg" % o))
        R.sheet("%s: knee and elbow pads, BEFORE (v1) / AFTER (v2)" % o, rows_p, os.path.join(out, "pads_%s.jpg" % o))
    rows = []
    for o, ver in (("male_04", "old"), ("male_07", "old"), ("female_04", "old"), ("female_04", "new"), ("female_01", "new")):
        body, helmet, knee, elbow, hair = dress(o, ver)
        hb = R.head_box(o, body); c = hb[0]; hb = ((c[0], c[1], c[2] + 0.3), 15)
        tag = o + ("" if o in R.MEN else (" v1" if ver == "old" else " v2"))
        ms = body + [helmet] + ([hair] if hair else [])
        full = body + [knee, elbow]
        rows.append(cells(tag, ms, hb, [("front", 0, 0), ("side", 90, 0), ("below", 45, -35)], (260, 260))
                    + cells("", full, ((0, 0, 19.5), 14), [("knee side", 90, 0), ("knee back", 160, 10)], (260, 260))
                    + cells("", full, (R.elbow_centre(elbow), 11), [("elbow side", 90, 5), ("elbow back", 150, 10)], (260, 260)))
    R.sheet("men (reference) vs women", rows, os.path.join(out, "men_vs_women.jpg"))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True); ap.add_argument("--out", default="previews/field_fit_v2")
    ap.add_argument("--fit", action="store_true"); ap.add_argument("--render", action="store_true")
    a = ap.parse_args(); R.W = a.work
    if a.fit: fit()
    if a.render: renders(a.out)
