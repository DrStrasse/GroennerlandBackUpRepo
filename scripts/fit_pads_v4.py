#!/usr/bin/env python3
"""Women's knee / elbow pads v4.

cup   : centred on the joint, rigid on Calf / Forearm
loops : two straps square to the limb, one ABOVE and one BELOW the joint; each follows its own bone,
        the front of the upper loop is blended to the cup's bone so it stays attached when bent
buckles: go through the same mapping as their strap

  python3 scripts/fit_pads_v4.py --work /tmp/w --fit [--render --out previews/pads_v4] [--only female_04]
"""
import argparse, json, os
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import render_split_parts as R
import fit_field_female as F
import fit_pads_v3 as P
import fit_hats_v14 as H

CM = 1.905
#          cup centre, upper loop, lower loop   (units along the limb from the joint)
SHARE = {"knee": 0.3, "elbow": 0.25}     # part of the cup that stays with the upper bone
PLACE = {"knee": (0.45, -2.4, 3.0), "elbow": (0.0, -1.7, 1.7)}

def bone(side, kind, k):
    return "ValveBiped.Bip01_%s_%s" % (side, P.CHAIN[kind][k])

def fit_pad(o, kind, J):
    pad = P.Smd(os.path.join(R.W, "z/field/modelsrc", o, "army", "part_%s.smd" % kind))
    body = P.body_of(o, kind)
    gs = P.girths(J, kind, F.sample(body.tri(), 80))
    comp = P.components(pad.pos)
    pos = pad.pos.copy(); weights = [dict(w) for w in pad.w]
    cloth, _ = P.surface_of(body.tri()); ct = cKDTree(cloth)
    front = 0.0 if kind == "knee" else np.pi
    cup_at, up_at, low_at = PLACE[kind]
    info = {}
    for sign, (side, g) in gs.items():
        idx = np.where(np.sign(pad.pos[:, 0]) == sign)[0]
        ja = g.coords(J[bone(side, kind, 1)][None])[1][0]           # joint along the limb
        parts = [idx[comp[idx] == c] for c in np.unique(comp[idx])]
        full = max(np.ptp(pad.pos[i], axis=0)[0] for i in parts)
        loops, cup, small = [], [], []
        for i in parts:
            off = np.abs(np.angle(np.exp(1j * (g.coords(pad.pos[i])[0] - front))))
            (loops if np.ptp(pad.pos[i], axis=0)[0] > 0.9 * full else cup if np.median(off) < 0.9 else small).append(i)
        shells = [i for i in cup if np.ptp(pad.pos[i], axis=0).max() > 1.5]
        xs = np.concatenate([pad.pos[i, 0] for i in shells])
        st_ = cKDTree(pad.pos[np.concatenate(shells)]); lt_ = cKDTree(pad.pos[np.concatenate(loops)])
        def inner(i):          # belongs to the cup, not to a strap (side buckles sit on the straps)
            if not xs.min() < pad.pos[i, 0].mean() < xs.max():
                return False
            return any(i is j for j in shells) or np.median(st_.query(pad.pos[i])[0]) <= np.median(lt_.query(pad.pos[i])[0])
        small += [i for i in cup if not inner(i)]
        cup = np.concatenate([i for i in cup if inner(i)])
        core = np.isin(cup, np.concatenate(shells))
        # ---- cup: centred on the joint, then down onto the cloth
        p = pad.pos[cup]; cc = p.mean(0)
        th, ax, r, u, d = g.coords(cc[None]); out_dir = u[0]
        leg_w = 2 * g.radius(np.array([front - np.pi / 2, front + np.pi / 2]), np.array([ja, ja])).mean()
        s = float(np.clip(leg_w * 1.02 / np.ptp(p[:, 0]), 0.82, 1.0)) if kind == "knee" else 1.15
        q = cc + (p - cc) * s
        # turn the cup so its long side runs along the limb (the arm hangs at an angle)
        up = -g.t; z = np.array([0, 0, 1.0]); v = np.cross(z, up); c_ = float(z @ up)
        K = np.array([[0, -v[2], v[1]], [v[2], 0, -v[0]], [-v[1], v[0], 0]])
        Rm = np.eye(3) + K + K @ K / (1 + c_)
        q = cc + (q - cc) @ Rm.T
        out_dir = out_dir - g.t * (out_dir @ g.t); out_dir /= np.linalg.norm(out_dir)
        # ... and centre it on the limb, seen from outside
        side_dir = np.cross(g.t, out_dir); side_dir /= np.linalg.norm(side_dir)
        mid_ = (q[core] @ side_dir); q = q - side_dir * ((mid_.min() + mid_.max()) / 2 - g.b @ side_dir)
        axq = g.coords(q[core])[1]
        q = q + g.d1 * (ja + cup_at - (axq.min() + axq.max()) / 2)
        for _ in range(5):
            dd, j = ct.query(q[core])
            signed = np.where(g.coords(q[core])[2] >= g.coords(cloth[j])[2], dd, -dd)
            q = q + out_dir * (0.1 - np.percentile(signed, 1 if kind == "knee" else 12))
        pos[cup] = q
        for i in cup:
            weights[i] = {bone(side, kind, 1): 1.0 - SHARE[kind], bone(side, kind, 0): SHARE[kind]}
        # ---- the two loops: plane fit, inner radius, then re-map (th, ax, r)
        cen = [g.coords(pad.pos[i])[1].mean() for i in loops]
        split = (min(cen) + max(cen)) / 2
        members = [np.concatenate([i for i, c in zip(loops, cen) if (c < split) == top]) for top in (True, False)]
        extra = [[], []]
        trees = [cKDTree(pad.pos[m]) for m in members]
        for i in small:
            extra[int(np.argmin([t.query(pad.pos[i])[0].min() for t in trees]))].append(i)
        for n, (m, at) in enumerate(zip(members, (up_at, low_at))):
            cen_ = pad.pos[m].mean(0)
            turned = lambda i: cen_ + (pad.pos[i] - cen_) @ Rm.T
            th, ax, r, _, _ = g.coords(turned(m))
            basis = lambda t: np.stack([np.ones_like(t)] + [f(k * t) for k in (1, 2, 3, 4, 5) for f in (np.cos, np.sin)], 1)
            coef = np.linalg.lstsq(basis(th), ax, rcond=None)[0]        # tilt and waves of this loop
            b = ((th + np.pi) / (2 * np.pi) * 36).astype(int) % 36
            rin = np.full(36, np.nan)
            for k in range(36):
                if (b == k).any():
                    rin[k] = np.percentile(r[b == k], 2)
            k = np.arange(36); have = ~np.isnan(rin)
            rin = gaussian_filter1d(np.interp(k, k[have], rin[have], period=36), 1.5, mode="wrap")
            sel = np.concatenate([m] + extra[n])
            th, ax, r, _, _ = g.coords(turned(sel))
            off = np.clip(ax - basis(th) @ coef, -0.5, 0.5)             # what is left is strap width
            ax2 = ja + at + off
            thick = np.clip(r - np.interp((th + np.pi) / (2 * np.pi) * 36 - 0.5, k, rin, period=36), 0, 0.45)
            d = np.where((ax2 < 0)[:, None], g.d0, g.d1)             # thigh / upper arm above the joint
            e1 = np.array([0, -1.0, 0]) - d * (-d[:, 1:2]); e1 /= np.linalg.norm(e1, axis=1)[:, None]
            u = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * np.cross(d, e1)
            base = g.b + ax2[:, None] * d
            # one smooth profile per loop: widest cloth under the band, three harmonics
            t48 = -np.pi + (np.arange(48) + 0.5) * 2 * np.pi / 48
            prof = np.full(48, np.nan)
            for shift in (-0.35, 0.0, 0.35):
                a_ = np.full(48, ja + at + shift)
                d_ = np.where((a_ < 0)[:, None], g.d0, g.d1)
                e1_ = np.array([0, -1.0, 0]) - d_ * (-d_[:, 1:2]); e1_ /= np.linalg.norm(e1_, axis=1)[:, None]
                hit = H.cast(body.tri(), g.b + a_[:, None] * d_, np.cos(t48)[:, None] * e1_ + np.sin(t48)[:, None] * np.cross(d_, e1_))[0]
                smooth = g.radius(t48, a_)
                hit = np.where(np.isnan(hit) | (np.abs(hit - smooth) > 0.8), smooth, hit)
                prof = np.fmax(prof, hit)
            B = np.stack([np.ones(48)] + [f(k_ * t48) for k_ in (1, 2, 3) for f in (np.cos, np.sin)], 1)
            fit_ = B @ np.linalg.lstsq(B, prof, rcond=None)[0]
            fit_ += max(np.percentile(prof - fit_, 85), 0)
            rad = np.interp(th, t48, fit_, period=2 * np.pi)
            pos[sel] = base + (rad + 0.08 + thick)[:, None] * u
            own = bone(side, kind, 0 if n == 0 else 1)
            x = np.clip((1.7 - np.abs(np.angle(np.exp(1j * (th - front))))) / 1.2, 0, 1)
            x = x * x * (3 - 2 * x)
            for v, t in zip(sel, x):
                weights[v] = {own: 1.0} if n == 1 else {own: float(1 - t * (1 - SHARE[kind])), bone(side, kind, 1): float(t * (1 - SHARE[kind]))}
        info[side] = sel
    return pad, body, pos, weights

def metrics(kind, J, pad, body, pos, w, deg):
    """straps against the bent cloth: how much sinks in, how far the rest stands off"""
    comp = P.components(pad.pos)
    spans = {c: np.ptp(pad.pos[comp == c], axis=0) for c in np.unique(comp)}
    big = max(s[0] for s in spans.values())
    loop = np.array([spans[c][0] > 0.9 * big for c in comp])
    shell = np.array([0.6 * big < spans[c][0] < 0.9 * big for c in comp])
    bp = P.bend(body, body.pos, body.w, J, kind, deg)
    pts, _ = P.surface_of(bp.reshape(-1, 3, 3)); t = cKDTree(pts)
    q = P.bend(pad, pos, w, J, kind, deg)
    d = t.query(q[loop][::4])[0]
    return {"strap_off_p90_cm": round(float(np.percentile(d, 90)) * CM, 2),
            "strap_off_max_cm": round(float(d.max()) * CM, 2),
            "cup_gap_cm": round(float(t.query(q[shell])[0].min()) * CM, 2)}

def fit():
    out = R.j("pads4"); report = {}
    for o in R.WOMEN:
        J = F.joints(F.paths(o)[0])
        for kind in ("knee", "elbow"):
            pad, body, pos, w = fit_pad(o, kind, J)
            pad.save(os.path.join(out, o, "part_%s.smd" % kind), pos, w)
            v3 = P.Smd(os.path.join(R.W, "pads3", o, "part_%s.smd" % kind))
            report.setdefault(o, {})[kind] = {n: {str(a): metrics(kind, J, pad, body, p, ww, a) for a in (0, 45, 90)}
                                              for n, p, ww in (("v3", v3.pos, v3.w), ("v4", pos, w))}
        print(o, report[o], flush=True)
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1)

def renders(out, size=330):
    os.makedirs(out, exist_ok=True)
    for o in R.WOMEN:
        J = F.joints(F.paths(o)[0]); rows = []
        for kind in ("knee", "elbow"):
            body = P.body_of(o, kind)
            col = R.mesh(R.v12(o, "fg", "native_f_pants_in_boots" if kind == "knee" else "upper_long"),
                         "pants" if kind == "knee" else "tunic")[2]
            jt = J["ValveBiped.Bip01_L_%s" % P.CHAIN[kind][1]]
            for ver, d in (("v3", "pads3"), ("v4", "pads4")):
                pad = P.Smd(os.path.join(R.W, d, o, "part_%s.smd" % kind))
                cells = []
                for deg, az in ((0, 0 if kind == "knee" else 180), (0, 90), (0, 270 if kind == "elbow" else 180),
                                (45, 90), (90, 90), (90, 135)):
                    bp = P.bend(body, body.pos, body.w, J, kind, deg).reshape(-1, 3, 3)
                    pp = P.bend(pad, pad.pos, pad.w, J, kind, deg).reshape(-1, 3, 3)
                    ms = [(bp, body.nrm.reshape(-1, 3, 3), col),
                          (pp, pad.nrm.reshape(-1, 3, 3), np.tile((150.0, 120, 70), (len(pp), 1)))]
                    ms = [tuple(x[m[0][..., 0].mean(1) * np.sign(jt[0]) > 0] for x in m) for m in ms]
                    if kind == "elbow":                              # show the arm upright (it hangs at an angle)
                        a0 = J["ValveBiped.Bip01_L_UpperArm"]; v = a0 - jt
                        t = -np.arctan2(v[0], v[2]); ct_, sn = np.cos(t), np.sin(t)
                        M = np.array([[ct_, 0, sn], [0, 1, 0], [-sn, 0, ct_]])
                        ms = [((m[0] - jt) @ M.T + jt, m[1] @ M.T, m[2]) for m in ms]
                    cells.append(("%s %s %d deg az%d" % (ver, kind, deg, az),
                                  R.render(ms, az, (size, size), (jt, 14 if kind == "knee" else 11), el=8)))
                rows.append(cells)
        R.sheet("%s: pads v3 vs v4 (pads shown light)" % o, rows, os.path.join(out, "pads4_%s.jpg" % o))

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True); ap.add_argument("--out", default="previews/pads_v4")
    ap.add_argument("--fit", action="store_true"); ap.add_argument("--render", action="store_true")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args(); R.W = a.work
    if a.only: R.WOMEN = a.only
    if a.fit: fit()
    if a.render: renders(a.out)
