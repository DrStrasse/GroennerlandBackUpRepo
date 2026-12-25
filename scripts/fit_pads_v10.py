#!/usr/bin/env python3
"""Women's knee / elbow pads v10.

What changed against v4 (and why):
  * cup     : rigid on ONE bone, no blend.  A rigid plate with mixed weights is rotated by the
              joint and squeezed at the same time (70/30 at 90 deg -> 67 deg turn, 24 % shrink),
              which is exactly why it slid off the knee.  Knee -> Thigh, elbow -> Forearm.
  * loops   : each loop is rigid on its own bone, no "front blended to the cup".  That blend
              dragged the front of the upper loop down with the shin and folded it.
  * straps  : 1.9 -> 3.0 cm wide (scaled about the middle of the band).
  * buckles : a buckle now follows the part it really sits on - the cup or its own strap.
  * report  : signed distances (stand-off and penetration), cup min/median/max.

  python3 scripts/fit_pads_v5.py --work /tmp/w --fit [--only female_04]
  python3 scripts/fit_pads_v5.py --work /tmp/w --render --out previews/pads_v5
"""
import argparse, json, os
import numpy as np
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
import render_split_parts as R
import fit_field_female as F
import fit_pads_v3 as P
import fit_pads_v4 as V4

CM = 1.905
PLACE10 = {"knee": (0.30, -2.4, 3.0), "elbow": (0.0, -1.7, 1.7)}
SPLIT = {"knee": 0.5, "elbow": 0.5}   # half the bend each: the cupped pad hinges over the joint
CUP_BONE = {"knee": 0, "elbow": 1}          # 0 = Thigh / UpperArm, 1 = Calf / Forearm
# the hard plate rides the lower segment (shin / forearm) like a trooper greave; the upper strap
# stays on the thigh / upper arm, so the pad hinges instead of tearing away at the bend
WIDEN = 1.58                                 # 1.9 cm strap -> 3.0 cm


def umeyama(src, dst):
    """similarity transform src -> dst (scale, rotation, translation)"""
    mu_s, mu_d = src.mean(0), dst.mean(0)
    s, d = src - mu_s, dst - mu_d
    C = d.T @ s / len(src)
    U, S, Vt = np.linalg.svd(C)
    D = np.eye(3)
    if np.linalg.det(U) * np.linalg.det(Vt) < 0:
        D[2, 2] = -1
    rot = U @ D @ Vt
    var = (s ** 2).sum() / len(src)
    sc = (S * np.diag(D)).sum() / var
    return sc, rot, mu_d - sc * rot @ mu_s


def signed(points, cloth, cn, tree):
    dd, j = tree.query(points)
    s = np.sign(np.einsum("ij,ij->i", points - cloth[j], cn[j]))
    return dd * np.where(s == 0, 1.0, s)


def fit_pad(o, kind, J):
    pad = P.Smd(os.path.join(R.W, "z/field/modelsrc", o, "army", "part_%s.smd" % kind))
    body = P.body_of(o, kind)
    gs = P.girths(J, kind, F.sample(body.tri(), 80))
    comp = P.components(pad.pos)
    pos = pad.pos.copy(); weights = [dict(w) for w in pad.w]
    cloth, cn = P.surface_of(body.tri()); ct = cKDTree(cloth)
    front = 0.0 if kind == "knee" else np.pi
    cup_at, up_at, low_at = PLACE10[kind]     # v10: the plate sits on the lower segment
    info = {}
    drop = np.zeros(len(pos) // 3, bool)
    for sign, (side, g) in gs.items():
        idx = np.where(np.sign(pad.pos[:, 0]) == sign)[0]
        ja = g.coords(J[V4.bone(side, kind, 1)][None])[1][0]
        parts = [idx[comp[idx] == c] for c in np.unique(comp[idx])]
        full = max(np.ptp(pad.pos[i], axis=0)[0] for i in parts)
        loops, cup, small = [], [], []
        for i in parts:
            off = np.abs(np.angle(np.exp(1j * (g.coords(pad.pos[i])[0] - front))))
            (loops if np.ptp(pad.pos[i], axis=0)[0] > 0.9 * full else cup if np.median(off) < 0.9 else small).append(i)
        shells = [i for i in cup if np.ptp(pad.pos[i], axis=0).max() > 1.5]
        xs = np.concatenate([pad.pos[i, 0] for i in shells])
        st_ = cKDTree(pad.pos[np.concatenate(shells)]); lt_ = cKDTree(pad.pos[np.concatenate(loops)])

        def inner(i):
            if not xs.min() < pad.pos[i, 0].mean() < xs.max():
                return False
            return any(i is j for j in shells) or np.median(st_.query(pad.pos[i])[0]) <= np.median(lt_.query(pad.pos[i])[0])

        small += [i for i in cup if not inner(i)]
        cup = np.concatenate([i for i in cup if inner(i)])
        core = np.isin(cup, np.concatenate(shells))

        # ---------------- cup: rigid, one bone, centred on the joint
        p = pad.pos[cup]; cc = p.mean(0)
        th, ax, r, u, d = g.coords(cc[None]); out_dir = u[0]
        leg_w = 2 * g.radius(np.array([front - np.pi / 2, front + np.pi / 2]), np.array([ja, ja])).mean()
        s = float(np.clip(leg_w * 1.02 / np.ptp(p[:, 0]), 0.82, 1.0)) if kind == "knee" else 1.15
        q = cc + (p - cc) * s
        # align the plate's own long axis with the limb: a knee pad's long axis runs along the
        # shin, an elbow pad's along the forearm (previous versions forced it to world Z, which
        # left the elbow plate turned across the arm)
        Q = q[core] - q[core].mean(0)
        w_, V_ = np.linalg.eigh(Q.T @ Q)
        long_ax = V_[:, int(np.argmax(w_))]
        if long_ax @ g.t < 0:
            long_ax = -long_ax
        v_ = np.cross(long_ax, g.t); c_ = float(long_ax @ g.t)
        if np.linalg.norm(v_) > 1e-6:
            K = np.array([[0, -v_[2], v_[1]], [v_[2], 0, -v_[0]], [-v_[1], v_[0], 0]])
            Rm = np.eye(3) + K + K @ K / (1 + c_)
            q = cc + (q - cc) @ Rm.T
        out_dir = out_dir - g.t * (out_dir @ g.t); out_dir /= np.linalg.norm(out_dir)
        side_dir = np.cross(g.t, out_dir); side_dir /= np.linalg.norm(side_dir)
        mid_ = (q[core] @ side_dir); q = q - side_dir * ((mid_.min() + mid_.max()) / 2 - g.b @ side_dir)
        for _ in range(5):
            sd = signed(q[core], cloth, cn, ct)
            q = q + out_dir * (0.1 - np.percentile(sd, 1 if kind == "knee" else 12))
        # centre on the garment band under the cup (not on the bone axis): zoey sat off to the side in v4
        thc, axc, rc, _, _ = g.coords(cloth)
        near = (np.abs(np.angle(np.exp(1j * (thc - front)))) < 0.9) & (np.abs(axc - ja - cup_at) < 1.3)
        if near.sum() > 50:
            q = q + side_dir * (np.median(cloth[near] @ side_dir) - np.median(q[core] @ side_dir))
        axq = g.coords(q[core])[1]                          # keep it centred on the joint along the limb
        q = q + g.d1 * (ja + cup_at - (axq.min() + axq.max()) / 2)
        dx = g.coords(q[core])[1]; dx = 0.0
        for _ in range(3):
            sd = signed(q[core], cloth, cn, ct)
            q = q + out_dir * (0.1 - np.percentile(sd, 1 if kind == "knee" else 12))
        pos[cup] = q
        cup_bone = V4.bone(side, kind, CUP_BONE[kind])
        # ---- bend the shell round the limb: the flat plate becomes a wrap-around armour
        # piece (like trooper greaves / Wolfenstein plates), UVs kept
        q6 = pos[cup].copy()
        th6, ax6, r6, _, _ = g.coords(q6)
        th_c = float(np.median(th6[core])); h0 = float(np.median(ax6[core]))
        v_ax = (ax6 - h0) * 0.78          # shorter plate: less of it crosses the joint
        d = q6 - (g.b + np.where((v_ax < 0)[:, None], g.d0, g.d1) * ax6[:, None])
        u_lat = d @ side_dir
        W = max(float(np.percentile(np.abs(u_lat[core]), 98)), 1.0)
        A = 1.10                                     # arc +-63 deg round the front of the limb
        th = th_c + A * np.clip(u_lat / W, -1.0, 1.0)
        hh = h0 + v_ax
        dd = np.where((hh < 0)[:, None], g.d0, g.d1)
        e1 = np.array([0, -1.0, 0]) - dd * (-dd[:, 1:2]); e1 /= np.linalg.norm(e1, axis=1)[:, None]
        uu = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * np.cross(dd, e1)
        t_raw = np.einsum("ij,ij->i", d, uu)
        t_prof = np.clip(t_raw - np.percentile(t_raw[core], 1), 0.0, 1.2)
        pos[cup] = g.b + hh[:, None] * dd + (g.radius(th, hh) + 0.12 + t_prof)[:, None] * uu
        for _ in range(2):                    # keep the inner face ~2 mm off the cloth
            sd = signed(pos[cup][core], cloth, cn, ct)
            pos[cup] += uu * np.clip(0.10 - np.percentile(sd, 3), -0.20, 0.20)
        q = pos[cup].copy()
        # straps ride on the shell's rims, tucked under it: webbing comes out from under the
        # shell edge (like real pads), so cup + two straps read as one assembly
        rim = g.coords(pos[cup][core])[1]
        H_ = float(rim.max() - rim.min())
        at_up, at_low = float(rim.min()) + 0.30 * H_, float(rim.max()) - 0.30 * H_   # straps under the shell
        # the pad rides the LOWER segment (shin / forearm) like a greave, so it stays on the leg when
        # the joint bends; the upper strap stays on the thigh / upper arm (that was the red-marked defect)
        # rigid hard shell on one bone (a split pad tears apart at 90 deg, see pads_v10 notes);
        # the plate is kept short (0,78 of its height) so it does not reach into the bend
        for i in cup:
            for v0 in np.atleast_1d(i):
                weights[v0] = {cup_bone: 1.0}
        # buckle / rivet parts that belong to the cup follow it rigidly
        sc, rot, tr = umeyama(pad.pos[cup], pos[cup])
        cup_small = [i for i in small if np.median(st_.query(pad.pos[i])[0]) < np.median(lt_.query(pad.pos[i])[0])]
        for i in cup_small:
            pos[i] = pad.pos[i] @ (sc * rot).T + tr
            for v0 in np.atleast_1d(i):
                weights[v0] = {cup_bone: 1.0}
        small = [i for i in small if i not in cup_small]

        # ---------------- loops: rigid, one bone each, wider band
        cen = [g.coords(pad.pos[i])[1].mean() for i in loops]
        split = (min(cen) + max(cen)) / 2
        members = [np.concatenate([i for i, c in zip(loops, cen) if (c < split) == top]) for top in (True, False)]
        extra = [[], []]
        trees = [cKDTree(pad.pos[m]) for m in members]
        for i in small:
            extra[int(np.argmin([t.query(pad.pos[i])[0].min() for t in trees]))].append(i)
        bands_here = []
        for n, (m, at) in enumerate(zip(members, (at_up, at_low))):
            cen_ = pad.pos[m].mean(0)
            turned = lambda i: cen_ + (pad.pos[i] - cen_) @ Rm.T
            th, ax, r, _, _ = g.coords(turned(m))
            basis = lambda t: np.stack([np.ones_like(t)] + [f(k * t) for k in (1, 2, 3, 4, 5) for f in (np.cos, np.sin)], 1)
            coef = np.linalg.lstsq(basis(th), ax, rcond=None)[0]
            b = ((th + np.pi) / (2 * np.pi) * 36).astype(int) % 36
            rin = np.full(36, np.nan)
            for k in range(36):
                if (b == k).any():
                    rin[k] = np.percentile(r[b == k], 2)
            k = np.arange(36); have = ~np.isnan(rin)
            rin = gaussian_filter1d(np.interp(k, k[have], rin[have], period=36), 1.5, mode="wrap")
            sel = np.concatenate([m] + extra[n])
            th, ax, r, _, _ = g.coords(turned(sel))
            off = np.clip((ax - basis(th) @ coef) * WIDEN, -0.8, 0.8)      # wider band, same middle
            ax2 = ja + at + off
            thick = np.clip(r - np.interp((th + np.pi) / (2 * np.pi) * 36 - 0.5, k, rin, period=36), 0, 0.45)
            d = np.where((ax2 < 0)[:, None], g.d0, g.d1)
            e1 = np.array([0, -1.0, 0]) - d * (-d[:, 1:2]); e1 /= np.linalg.norm(e1, axis=1)[:, None]
            u = np.cos(th)[:, None] * e1 + np.sin(th)[:, None] * np.cross(d, e1)
            base = g.b + ax2[:, None] * d
            t48 = -np.pi + (np.arange(48) + 0.5) * 2 * np.pi / 48
            prof = np.full(48, np.nan)
            for shift in (-0.35, 0.0, 0.35):
                a_ = np.full(48, ja + at + shift)
                d_ = np.where((a_ < 0)[:, None], g.d0, g.d1)
                e1_ = np.array([0, -1.0, 0]) - d_ * (-d_[:, 1:2]); e1_ /= np.linalg.norm(e1_, axis=1)[:, None]
                hit = V4.H.cast(body.tri(), g.b + a_[:, None] * d_, np.cos(t48)[:, None] * e1_ + np.sin(t48)[:, None] * np.cross(d_, e1_))[0]
                smooth = g.radius(t48, a_)
                hit = np.where(np.isnan(hit) | (np.abs(hit - smooth) > 0.8), smooth, hit)
                prof = np.fmax(prof, hit)
            B = np.stack([np.ones(48)] + [f(k_ * t48) for k_ in (1, 2, 3) for f in (np.cos, np.sin)], 1)
            fit_ = B @ np.linalg.lstsq(B, prof, rcond=None)[0]
            fit_ += max(np.percentile(prof - fit_, 85), 0)
            rad = np.interp(th, t48, fit_, period=2 * np.pi)
            pos[sel] = base + (rad + 0.08 + thick)[:, None] * u
            bands_here.append(sel)
            own = V4.bone(side, kind, 0 if n == 0 else 1)
            for v0 in sel:
                weights[v0] = {own: 1.0}
        # the webbing only shows at the sides: anything of the strap that crosses the front
        # window of the shell is deleted (reference mounts: strap disappears under the shell wing)
        ntri = len(pos) // 3
        th_all, ax_all, _, _, _ = g.coords(pos)
        near_cup = (np.abs(np.angle(np.exp(1j * (th_all - th_c)))) < A - 0.12) & \
                   (ax_all > float(rim.min()) + 0.15) & (ax_all < float(rim.max()) - 0.15)
        near_tri = near_cup.reshape(ntri, 3).all(1)
        for sel in bands_here:
            m = np.zeros(len(pos), bool)
            m[np.asarray(sel)] = True
            drop |= m.reshape(ntri, 3).all(1) & near_tri
        info[side] = (np.concatenate(bands_here), cup, cup[core])
    pad.parts = info
    pad.drop = drop
    return pad, body, pos, weights


def drop_tris(path, mask):
    """remove the triangles where mask is True (strap sections that are covered by the shell)"""
    L = open(path, errors="replace").read().split("\n")
    i = next(k for k, x in enumerate(L) if x.strip() == "triangles") + 1
    out = []
    t = 0
    while L[i].strip() != "end":
        blk = L[i:i + 4]
        if not mask[t]:
            out += blk
        i += 4; t += 1
    j = next(k for k, x in enumerate(L) if x.strip() == "triangles") + 1
    head, tail = L[:j], L[i:]
    open(path, "w").write("\n".join(head + out + tail))


def metrics(kind, J, pad, body, pos, w, deg):
    comp = P.components(pad.pos)
    spans = {c: np.ptp(pad.pos[comp == c], axis=0) for c in np.unique(comp)}
    big = max(s[0] for s in spans.values())
    loop = np.array([spans[c][0] > 0.9 * big for c in comp])
    shell = np.array([0.6 * big < spans[c][0] < 0.9 * big for c in comp])
    bp = P.bend(body, body.pos, body.w, J, kind, deg)
    pts, _ = P.surface_of(bp.reshape(-1, 3, 3)); t = cKDTree(pts)
    q = P.bend(pad, pos, w, J, kind, deg)
    d = t.query(q[loop][::4])[0]
    cup = t.query(q[shell])[0]
    # is the shell still touching its straps?  (the complaint: cup lives on its own)
    touch = []
    for sign, (sel, cp, core) in pad.parts.items():
        if len(core) and len(sel):
            touch.append(cKDTree(q[sel]).query(q[core])[0].min())
    touch = float(min(touch)) * CM if touch else float("nan")
    return {"strap_off_p90_cm": round(float(np.percentile(d, 90)) * CM, 2),
            "strap_off_max_cm": round(float(d.max()) * CM, 2),
            "cup_gap_cm": round(float(cup.min()) * CM, 2),
            "cup_gap_med_cm": round(float(np.median(cup)) * CM, 2),
            "cup_to_strap_cm": round(touch, 2)}


def fit():
    out = R.j("pads10"); report = {}
    for o in R.WOMEN:
        J = F.joints(F.paths(o)[0])
        for kind in ("knee", "elbow"):
            pad, body, pos, w = fit_pad(o, kind, J)
            pth = os.path.join(out, o, "part_%s.smd" % kind)
            pad.save(pth, pos, w)
            if getattr(pad, "drop", None) is not None and pad.drop.any():
                drop_tris(pth, pad.drop)
            v5 = P.Smd(R.j("pads5", o, "part_%s.smd" % kind))
            report.setdefault(o, {})[kind] = {n: {str(a): metrics(kind, J, pad, body, p, ww, a) for a in (0, 45, 90)}
                                              for n, p, ww in (("v5", v5.pos, v5.w), ("v6", pos, w))}
        print(o, json.dumps(report[o]), flush=True)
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
            for ver, d in (("v5", R.j("pads5")), ("v6", R.j("pads10"))):
                pad = P.Smd(os.path.join(d, o, "part_%s.smd" % kind))
                cells = []
                for deg, az in ((0, 0 if kind == "knee" else 180), (0, 90), (0, 270 if kind == "elbow" else 180),
                                (45, 90), (90, 90), (90, 135)):
                    bp = P.bend(body, body.pos, body.w, J, kind, deg).reshape(-1, 3, 3)
                    pp = P.bend(pad, pad.pos, pad.w, J, kind, deg).reshape(-1, 3, 3)
                    ms = [(bp, body.nrm.reshape(-1, 3, 3), col),
                          (pp, pad.nrm.reshape(-1, 3, 3), np.tile((150.0, 120, 70), (len(pp), 1)))]
                    ms = [tuple(x[m[0][..., 0].mean(1) * np.sign(jt[0]) > 0] for x in m) for m in ms]
                    if kind == "elbow":
                        a0 = J["ValveBiped.Bip01_L_UpperArm"]; v = a0 - jt
                        t = -np.arctan2(v[0], v[2]); ct_, sn = np.cos(t), np.sin(t)
                        M = np.array([[ct_, 0, sn], [0, 1, 0], [-sn, 0, ct_]])
                        ms = [((m[0] - jt) @ M.T + jt, m[1] @ M.T, m[2]) for m in ms]
                    cells.append(("%s %s %d deg az%d" % (ver, kind, deg, az),
                                  R.render(ms, az, (size, size), (jt, 14 if kind == "knee" else 11), el=8)))
                rows.append(cells)
        R.sheet("%s: pads v5 vs v6 (pads shown light)" % o, rows, os.path.join(out, "pads6_%s.jpg" % o))


VIEWS = ((0, 0), (45, 0), (90, 0), (135, 0), (180, 0), (270, 0), (0, 40), (0, -35))


def angles(out, size=300):
    os.makedirs(out, exist_ok=True)
    for o in R.WOMEN:
        J = F.joints(F.paths(o)[0]); rows = []
        for kind in ("knee", "elbow"):
            body = P.body_of(o, kind)
            col = R.mesh(R.v12(o, "fg", "native_f_pants_in_boots" if kind == "knee" else "upper_long"),
                         "pants" if kind == "knee" else "tunic")[2]
            pad = P.Smd(os.path.join(R.j("pads10"), o, "part_%s.smd" % kind))
            jt = J["ValveBiped.Bip01_L_%s" % P.CHAIN[kind][1]]
            for deg in (0, 45, 90):
                cells = []
                for az, el in VIEWS:
                    bp = P.bend(body, body.pos, body.w, J, kind, deg).reshape(-1, 3, 3)
                    pp = P.bend(pad, pad.pos, pad.w, J, kind, deg).reshape(-1, 3, 3)
                    ms = [(bp, body.nrm.reshape(-1, 3, 3), col),
                          (pp, pad.nrm.reshape(-1, 3, 3), np.tile((150.0, 120, 70), (len(pp), 1)))]
                    ms = [tuple(x[m[0][..., 0].mean(1) * np.sign(jt[0]) > 0] for x in m) for m in ms]
                    if kind == "elbow":
                        a0 = J["ValveBiped.Bip01_L_UpperArm"]; v = a0 - jt
                        t = -np.arctan2(v[0], v[2]); ct_, sn = np.cos(t), np.sin(t)
                        M = np.array([[ct_, 0, sn], [0, 1, 0], [-sn, 0, ct_]])
                        ms = [((m[0] - jt) @ M.T + jt, m[1] @ M.T, m[2]) for m in ms]
                    cells.append(("%s %s %d` az%d el%d" % (o, kind, deg, az, el),
                                  R.render(ms, az, (size, size), (jt, 13 if kind == "knee" else 10.5), el=el)))
                rows.append(cells)
        R.sheet("%s: pads v10, all angles" % o, rows, os.path.join(out, "angles_%s.jpg" % o))


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", required=True); ap.add_argument("--out", default="previews/pads_v5")
    ap.add_argument("--fit", action="store_true"); ap.add_argument("--render", action="store_true")
    ap.add_argument("--angle", action="store_true"); ap.add_argument("--only", nargs="*")
    a = ap.parse_args(); R.W = a.work
    if a.only: R.WOMEN = a.only
    if a.fit: fit()
    if a.render: renders(a.out)
    if a.angle: angles(a.out)
