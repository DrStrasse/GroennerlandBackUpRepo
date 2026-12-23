#!/usr/bin/env python3
"""Women's knee / elbow pads v3 (from field_sets_v1 parts).

cup + rivets : rigid (uniform scale), seated on the knee / elbow        -> weight stays Calf / Forearm
strap loops  : laid on a smooth fit of the trouser / sleeve girth       -> weights copied from the cloth below
side buckles : moved rigidly with the strap they sit on
Bend test (linear blend skinning, knee and elbow flexed) compares v1 / v2 / v3.

  python3 scripts/fit_pads_v3.py --work /tmp/w --fit
  python3 scripts/fit_pads_v3.py --work /tmp/w --render --out previews/pads_v3
"""
import argparse, json, os
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
from scipy.spatial import cKDTree
import render_split_parts as R
import fit_field_female as F

CM = 1.905
CHAIN = {"knee": ("Thigh", "Calf", "Foot"), "elbow": ("UpperArm", "Forearm", "Hand")}

# ------------------------------------------------------------ skinned SMD
class Smd:
    def __init__(self, path):
        L = open(path, errors="replace").read().split("\n")
        self.lines = L; self.names = {}; self.parent = {}
        i = L.index("nodes") + 1
        while L[i].strip() != "end":
            a, rest = L[i].split(None, 1); self.names[int(a)] = rest.split('"')[1]; self.parent[int(a)] = int(rest.split('"')[2]); i += 1
        i = next(k for k, s in enumerate(L) if s.strip() == "triangles") + 1
        self.vline, pos, nrm, self.w = [], [], [], []
        while L[i].strip() != "end":
            for k in (1, 2, 3):
                v = L[i + k].split()
                pos.append(v[1:4]); nrm.append(v[4:7]); self.vline.append(i + k)
                w, total = {}, 0.0
                if len(v) > 9:
                    for j in range(int(v[9])):
                        b, x = self.names[int(v[10 + 2 * j])], float(v[11 + 2 * j]); w[b] = w.get(b, 0) + x; total += x
                if total < 0.999:
                    b = self.names[int(v[0])]; w[b] = w.get(b, 0) + 1 - total
                self.w.append(w)
            i += 4
        self.pos = np.array(pos, float); self.nrm = np.array(nrm, float)

    def tri(self):
        return self.pos.reshape(-1, 3, 3)

    def save(self, path, pos, weights):
        L = list(self.lines); ids = {n: i for i, n in self.names.items()}
        for k, li in enumerate(self.vline):
            v = L[li].split()
            w = sorted(((b, x) for b, x in weights[k].items() if b in ids and x > 0.005), key=lambda t: -t[1])[:3]
            tot = sum(x for _, x in w)
            L[li] = " ".join([str(ids[w[0][0]])] + ["%.6f" % c for c in pos[k]] + v[4:9] + [str(len(w))]
                             + sum(([str(ids[b]), "%.6f" % (x / tot)] for b, x in w), []))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        open(path, "w").write("\n".join(L))

def components(pos):
    u, inv = np.unique(np.round(pos, 3), axis=0, return_inverse=True)
    T = inv.reshape(-1, 3)
    e = np.concatenate([T[:, [0, 1]], T[:, [1, 2]]])
    _, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(u), len(u))), directed=False)
    return lab[inv.ravel()]

# ------------------------------------------------------------ smooth girth
class Girth(F.Limb):
    def surface(self, pts, rmax):
        th, ax, r, _, _ = self.coords(pts)
        ai = np.floor((ax - self.A0) / self.DA).astype(int); ok = (r < rmax) & (ai >= 0) & (ai < self.NA)
        ti = ((th + np.pi) / (2 * np.pi) * self.NT).astype(int) % self.NT
        t = -np.pi + (np.arange(self.NT) + 0.5) * 2 * np.pi / self.NT
        basis = np.stack([np.ones_like(t)] + [f(k * t) for k in (1, 2, 3) for f in (np.cos, np.sin)], 1)
        G = np.full((self.NT, self.NA), np.nan)
        for a in range(self.NA):
            s = ok & (ai == a)
            if s.sum() < 40:
                continue
            prof = np.zeros(self.NT); np.maximum.at(prof, ti[s], r[s])
            have = prof > 0
            if have.sum() < 12:
                continue
            lam = np.diag([0, .1, .1, .6, .6, 2, 2])
            c = np.linalg.solve(basis[have].T @ basis[have] + lam, basis[have].T @ prof[have])
            fit = basis @ c
            G[:, a] = fit + max(np.percentile(prof[have] - fit[have], 80), 0)   # ride over folds, not in them
        cols = np.where(~np.isnan(G[0]))[0]
        for i in range(self.NT):
            G[i] = np.interp(np.arange(self.NA), cols, G[i, cols])
        self.G = gaussian_filter1d(G, 1.0, axis=1)
        return self

def girths(J, kind, body_pts):
    out = {}
    for s in ("L", "R"):
        g = Girth(*[J["ValveBiped.Bip01_%s_%s" % (s, b)] for b in CHAIN[kind]])
        sign = int(np.sign(g.b[0]))
        out[sign] = (s, g.surface(body_pts[body_pts[:, 0] * sign > 0.05], 6.0 if kind == "knee" else 3.6))
    return out

# ------------------------------------------------------------ fit
def body_of(o, kind):
    return Smd(R.v12(o, "fg", "native_f_pants_in_boots" if kind == "knee" else "upper_long"))

def fit_pad(o, kind, J):
    pad = Smd(os.path.join(R.W, "z/field/modelsrc", o, "army", "part_%s.smd" % kind))
    body = body_of(o, kind)
    gs = girths(J, kind, F.sample(body.tri(), 80))
    comp = components(pad.pos)
    pos = pad.pos.copy(); weights = [dict(w) for w in pad.w]
    tree = cKDTree(body.pos)
    front = 0.0 if kind == "knee" else np.pi            # where the cup sits round the limb
    for sign, (side, g) in gs.items():
        idx = np.where(np.sign(pad.pos[:, 0]) == sign)[0]
        cup, loops, small = [], [], []
        parts = [idx[comp[idx] == c] for c in np.unique(comp[idx])]
        full = max(np.ptp(pad.pos[i], axis=0)[0] for i in parts)       # width of a strap loop
        for i in parts:
            off = np.abs(np.angle(np.exp(1j * (g.coords(pad.pos[i])[0] - front))))
            (loops if np.ptp(pad.pos[i], axis=0)[0] > 0.9 * full else cup if np.median(off) < 0.9 else small).append(i)
        shells = [i for i in cup if np.ptp(pad.pos[i], axis=0).max() > 1.5]
        xs = np.concatenate([pad.pos[i, 0] for i in shells])
        small += [i for i in cup if not xs.min() < pad.pos[i, 0].mean() < xs.max()]   # side buckles
        cup = np.concatenate([i for i in cup if xs.min() < pad.pos[i, 0].mean() < xs.max()])
        core = np.isin(cup, np.concatenate(shells))
        # ---- rigid cup: scale towards this limb, slide onto it
        p = pad.pos[cup]
        cc = p.mean(0)
        th, ax, r, u, d = g.coords(cc[None])
        out_dir = u[0]
        width = np.ptp(p[:, 0])
        leg_w = 2 * g.radius(np.array([front - np.pi / 2, front + np.pi / 2]), np.array([ax[0], ax[0]])).mean()
        s = float(np.clip(leg_w * 1.02 / width, 0.82, 1.0)) if kind == "knee" else 1.15
        q = cc + (p - cc) * s
        thq, axq, rq, _, _ = g.coords(q)
        h = rq - g.radius(thq, axq)
        mid = np.abs(np.angle(np.exp(1j * (thq - front)))) < 0.6
        q = q + out_dir * (-0.12 - np.percentile(h[mid], 2))
        pos[cup] = q
        # seat on the real cloth, not on the smooth girth: closest inner point 2 mm over it
        cloth, cn = surface_of(body.tri()); ct = cKDTree(cloth)
        for _ in range(4):
            dd, j = ct.query(pos[cup[core]])
            signed = np.where(g.coords(pos[cup[core]])[2] >= g.coords(cloth[j])[2], dd, -dd)
            pos[cup] += out_dir * (0.1 - np.percentile(signed, 1 if kind == "knee" else 12))
        bone = "ValveBiped.Bip01_%s_%s" % (side, CHAIN[kind][1])
        for i in cup:
            weights[i] = {bone: 1.0}
        # ---- strap loops on the girth
        sel = np.concatenate(loops)
        p = pad.pos[sel]
        th, ax, r, u, d = g.coords(p)
        bins = ((th + np.pi) / (2 * np.pi) * 36).astype(int) % 36
        rin = np.full(36, np.nan)
        for b in range(36):
            if (bins == b).any():
                rin[b] = np.percentile(r[bins == b], 2)
        k = np.arange(36); have = ~np.isnan(rin)
        rin = gaussian_filter1d(np.interp(k, k[have], rin[have], period=36), 1.5, mode="wrap")
        x = (th + np.pi) / (2 * np.pi) * 36 - 0.5
        thick = np.clip(r - np.interp(x, k, rin, period=36), 0, 0.3)
        if kind == "elbow":                                  # pull the two loops a little apart along the arm
            mid = (ax.min() + ax.max()) / 2; ax = mid + (ax - mid) * 1.25
        r2 = g.radius(th, ax) + 0.10 + thick
        pos[sel] = g.b + ax[:, None] * d + r2[:, None] * u
        dist, near = tree.query(pos[sel], k=6)
        for n, i in enumerate(sel):
            acc = {}
            for dd, j in zip(dist[n], near[n]):
                for b, v in body.w[j].items():
                    acc[b] = acc.get(b, 0) + v / (dd + 0.05)
            tot = sum(acc.values())
            weights[i] = {b: v / tot for b, v in acc.items()}
        # ---- buckles: rigid, carried by the closest strap point
        st = cKDTree(pad.pos[sel])
        for i in small:
            d0, j = st.query(pad.pos[i])
            a = int(np.argmin(d0)); j = sel[j[a]]
            pos[i] = pad.pos[i] + (pos[j] - pad.pos[j])
            for v in i:
                weights[v] = dict(weights[j])
    return pad, body, pos, weights

# ------------------------------------------------------------ bend test
def bend(smd, pos, weights, J, kind, deg):
    """flex both knees / elbows by deg degrees (linear blend skinning)"""
    out = pos.copy()
    for side in "LR":
        joint = J["ValveBiped.Bip01_%s_%s" % (side, CHAIN[kind][1])]
        a0 = J["ValveBiped.Bip01_%s_%s" % (side, CHAIN[kind][0])]; a2 = J["ValveBiped.Bip01_%s_%s" % (side, CHAIN[kind][2])]
        if kind == "knee":
            axis, sgn = np.array([1.0, 0, 0]), 1.0            # foot goes back (+Y)
        else:
            axis = np.cross(a2 - joint, np.array([0, -1.0, 0])); axis /= np.linalg.norm(axis); sgn = 1.0
        t = np.radians(deg) * sgn
        K = np.array([[0, -axis[2], axis[1]], [axis[2], 0, -axis[0]], [-axis[1], axis[0], 0]])
        M = np.eye(3) + np.sin(t) * K + (1 - np.cos(t)) * K @ K
        child = {n for n, nm in smd.names.items() if nm == "ValveBiped.Bip01_%s_%s" % (side, CHAIN[kind][1])}
        while True:
            more = {n for n, p in smd.parent.items() if p in child} - child
            if not more:
                break
            child |= more
        names = {smd.names[n] for n in child} | {"ValveBiped.Bip01_%s_%s" % (side, b) for b in (CHAIN[kind][1], CHAIN[kind][2])}
        wc = np.array([sum(v for b, v in w.items() if b in names or ("Bip01_%s_Finger" % side in b and kind == "elbow")
                           or ("Bip01_%s_Toe" % side in b and kind == "knee")) for w in weights])
        rot = (out - joint) @ M.T + joint
        out = out * (1 - wc[:, None]) + rot * wc[:, None]
    return out

def surface_of(tri):
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]); n /= np.maximum(np.linalg.norm(n, axis=1), 1e-9)[:, None]
    rng = np.random.default_rng(1)
    area = np.linalg.norm(np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0]), axis=1)
    k = rng.choice(len(tri), 120000, p=area / area.sum())
    a, b = np.sqrt(rng.random(len(k))), rng.random(len(k))
    return tri[k, 0] * (1 - a)[:, None] + tri[k, 1] * (a * (1 - b))[:, None] + tri[k, 2] * (a * b)[:, None], n[k]

def bend_metrics(o, kind, pad, body, J, variants, angles=(0, 45, 90)):
    res = {}
    comp = components(pad.pos)
    spans = {c: np.ptp(pad.pos[comp == c], axis=0) for c in np.unique(comp)}
    strap = np.array([spans[c][0] > 1.2 and spans[c][2] < 1.5 for c in comp])
    for deg in angles:
        bp = bend(body, body.pos, body.w, J, kind, deg)
        tree = cKDTree(bp)
        for name, (pos, w) in variants.items():
            q = bend(pad, pos, w, J, kind, deg)[strap][::4]
            d = tree.query(q)[0]                      # distance strap -> cloth vertex cloud
            pts, _ = surface_of(bp.reshape(-1, 3, 3)); d = cKDTree(pts).query(q)[0]
            big = max(spans[c][0] for c in spans)
            cupm = np.array([spans[c][0] < 0.9 * big and spans[c][0] > 0.6 * big for c in comp])
            cq = bend(pad, pos, w, J, kind, deg)[cupm]
            res.setdefault(name, {})[str(deg)] = {"cup_gap_cm": round(float(cKDTree(pts).query(cq)[0].min()) * CM, 2),
                                                  "strap_off_cloth_cm_p90": round(float(np.percentile(d, 90)) * CM, 2),
                                                  "strap_off_cloth_cm_max": round(float(d.max()) * CM, 2)}
    return res

def fit():
    out = R.j("pads3"); report = {}
    for o in R.WOMEN:
        J = F.joints(F.paths(o)[0])
        for kind in ("knee", "elbow"):
            pad, body, pos, w = fit_pad(o, kind, J)
            pad.save(os.path.join(out, o, "part_%s.smd" % kind), pos, w)
            v2 = Smd(os.path.join(R.W, "fit2", o, "part_%s.smd" % kind))
            report.setdefault(o, {})[kind] = bend_metrics(o, kind, pad, body, J,
                {"v1": (pad.pos, pad.w), "v2": (v2.pos, v2.w), "v3": (pos, w)})
        print(o, report[o], flush=True)
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)

# ------------------------------------------------------------ renders
def renders(out):
    os.makedirs(out, exist_ok=True)
    for o in R.WOMEN:
        J = F.joints(F.paths(o)[0]); rows = []
        base = R.base_body(o)
        for kind in ("knee", "elbow"):
            body = body_of(o, kind); skin = R.mesh(R.v12(o, "fg", "native_f_pants_in_boots" if kind == "knee" else "upper_long"), "pants" if kind == "knee" else "tunic")
            for ver, d in (("v2", "fit2"), ("v3", "pads3")):
                pad = Smd(os.path.join(R.W, d, o, "part_%s.smd" % kind))
                cells = []
                for deg, views in ((0, (0, 90, 180)), (60, (90, 160)), (100, (90,))):
                    bp = bend(body, body.pos, body.w, J, kind, deg).reshape(-1, 3, 3)
                    pp = bend(pad, pad.pos, pad.w, J, kind, deg).reshape(-1, 3, 3)
                    nb = body.nrm.reshape(-1, 3, 3); npad = pad.nrm.reshape(-1, 3, 3)
                    ms = [(bp, nb, skin[2]), (pp, npad, np.tile((52.0, 55, 58) if kind == "knee" else (70.0, 74, 80), (len(pp), 1)))]
                    jt = J["ValveBiped.Bip01_L_%s" % CHAIN[kind][1]]
                    ms = [(m[0][m[0][..., 0].mean(1) * np.sign(jt[0]) > 0], m[1][m[0][..., 0].mean(1) * np.sign(jt[0]) > 0],
                           m[2][m[0][..., 0].mean(1) * np.sign(jt[0]) > 0]) for m in ms]
                    for az in views:
                        if kind == "elbow" and az == 0:
                            az = 40
                        cells.append(("%s %s bend %d / az%d" % (ver, kind, deg, az), R.render(ms, az, (270, 270), (jt, 13 if kind == "knee" else 10), el=8)))
                rows.append(cells)
        R.sheet("%s: pads v2 vs v3, straight and bent" % o, rows, os.path.join(out, "pads3_%s.jpg" % o))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True); ap.add_argument("--out", default="previews/pads_v3")
    ap.add_argument("--fit", action="store_true"); ap.add_argument("--render", action="store_true")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args(); R.W = a.work
    if a.only: R.WOMEN = a.only
    if a.fit: fit()
    if a.render: renders(a.out)
