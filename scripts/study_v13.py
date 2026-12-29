"""Prototype v13 LC-2 suspenders: shoulder straps over shoulders, front hooks to belt front,
back tails crossing (X) to opposite belt sides. Path follows torso slices (front/back) +
mesh projection over the shoulder. Outputs /tmp/study13 plates + clearance prints."""
import sys, math
sys.path.insert(0, 'scripts')
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import smd_geomlib as G
import build_training_gear_v3 as B

OUT = Path('/tmp/study13'); TEX = OUT / 'tex'
OUT.mkdir(parents=True, exist_ok=True); TEX.mkdir(parents=True, exist_ok=True)
mats = B.make_special_textures(TEX)
mats['stitch_cream'] = G.make_material_textures(TEX, 'stitch_cream', (214, 202, 175), style='cordura', size=256, seed=97)
tex_imgs = B.load_tex_images(mats)

def get_font(size=14, bold=False):
    pth = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    try:
        return ImageFont.truetype(pth, size)
    except Exception:
        return ImageFont.load_default()

f_t, f_s = get_font(17, True), get_font(12)
REF = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
REF_SMD = REF.smd

def sus_mat(sn):
    if 'stitch' in sn: return 'stitch_cream'
    if 'buckle' in sn: return 'polymer_pad'
    if 'hook' in sn or 'pin' in sn: return 'gunmetal_steel'
    return 'cordura_olive'

def builders_from(parts, prefix, matfn):
    by = {}
    for sn, P, U in parts:
        m = matfn(sn)
        bb = by.setdefault(m, G.MeshBuilder(f'{prefix}_{m}', m))
        bb.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
    return list(by.values())

def arr_of(builders):
    smd = {'nodes': {0: ('', -1)}, 'triangles': []}
    for b in builders:
        d = b.to_smd_dict(REF_SMD)
        for mn, tris in d['triangles']:
            smd['triangles'].append((mn, tris))
    return B.smd_dict_to_arrays(smd, tex_imgs)

def as_list(a):
    return a if isinstance(a, list) else [a]

def crop_arr(a, zmin=86.0, xmax=28.0):
    out = []
    for m in as_list(a):
        if m is None or 'P' not in m: continue
        P = m['P']; C = P.mean(axis=1)
        keep = (C[:, 2] > zmin) & (np.abs(C[:, 0]) < xmax)
        mm = dict(m)
        for kk, vv in m.items():
            if isinstance(vv, np.ndarray) and vv.ndim >= 1 and len(vv) == len(P):
                mm[kk] = vv[keep]
        out.append(mm)
    return out

# ---------- mesh projection (closest point on triangles, vectorised) ----------
def closest_on_mesh(tris, p):
    a, b, c = tris[:, 0], tris[:, 1], tris[:, 2]
    ab, ac = b - a, c - a
    ap = p - a
    d1 = np.einsum('ij,ij->i', ab, ap); d2 = np.einsum('ij,ij->i', ac, ap)
    # plane projection
    n = np.cross(ab, ac); nl = np.linalg.norm(n, axis=1); nl[nl < 1e-12] = 1e12
    n = n / nl[:, None]
    q_plane = p - np.einsum('ij,ij->i', n, ap)[:, None] * n
    aq = q_plane - a
    uu = np.einsum('ij,ij->i', ab, ab); vv = np.einsum('ij,ij->i', ac, ac); uv = np.einsum('ij,ij->i', ab, ac)
    w0 = np.einsum('ij,ij->i', aq, ab); w1 = np.einsum('ij,ij->i', aq, ac)
    den = uv * uv - uu * vv; den[np.abs(den) < 1e-12] = 1e12
    s = (uv * w1 - vv * w0) / den; t = (uv * w0 - uu * w1) / den
    inside = (s >= 0) & (t >= 0) & (s + t <= 1)
    def seg(p1, p2):
        e = p2 - p1; tt = np.clip(np.einsum('ij,ij->i', p - p1, e) / np.maximum(np.einsum('ij,ij->i', e, e), 1e-12), 0, 1)
        return p1 + tt[:, None] * e
    cands = [seg(a, b), seg(b, c), seg(c, a)]
    best = None; bestd = None
    for q in cands:
        d = np.linalg.norm(q - p, axis=1)
        if best is None: best, bestd = q, d
        else:
            m = d < bestd; best[m] = q[m]; bestd[m] = d[m]
    dpl = np.linalg.norm(q_plane - p, axis=1)
    use_pl = inside & (dpl <= bestd)
    best[use_pl] = q_plane[use_pl]
    i = int(np.argmin(np.where(use_pl, dpl, bestd)))
    return best[i]

def catmull(ctrl, per=3):
    P = [ctrl[0]] + list(ctrl) + [ctrl[-1]]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        for j in range(per):
            t = j / per; t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(ctrl[-1].copy())
    return out

TRIS = REF.tris_all

def ring_pt(bod, z, x_tgt, front):
    sl = bod.slice_torso_z(float(z), n_ang=160)
    P2 = sl['pts2d']; ct = sl['ctr_xy']
    m = (P2[:, 1] < ct[1]) if front else (P2[:, 1] > ct[1])
    idx = np.where(m)[0]
    j = idx[np.argmin(np.abs(P2[idx, 0] - x_tgt))]
    return np.array([P2[j, 0], P2[j, 1], float(z)]), ct

def ribbon_var(centers, Wv, Nv, widths, thicks, snap_tris=None, snap_gaps=None):
    rings = []
    for i in range(len(centers)):
        hw, ht = widths[i] * 0.5, thicks[i] * 0.5
        cr = min(ht * 0.85, hw * 0.40)
        s2 = G._round_rect_2d(hw, ht, cr, n_corner=2)
        ring = centers[i] + s2[:, 0:1] * Wv[i] + s2[:, 1:2] * Nv[i]
        if snap_tris is not None:
            for jv in range(len(ring)):
                q = closest_on_mesh(snap_tris, ring[jv] - Nv[i] * 0.9)
                if np.linalg.norm(q - ring[jv]) < 3.0:
                    ring[jv] = q + Nv[i] * (snap_gaps[i] + (s2[jv, 1] + ht))
        rings.append(ring)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(centers, axis=0), axis=1))])
    M = len(rings[0]); trisP = []; trisU = []
    for i in range(len(rings) - 1):
        for j in range(M):
            j2 = (j + 1) % M
            a, b = rings[i][j], rings[i][j2]; c, d = rings[i + 1][j2], rings[i + 1][j]
            trisP += [a, b, c, a, c, d]
            ua, ub, uc, ud = (j / M, arc[i] / 12), ((j + 1) % M / M, arc[i] / 12), ((j + 1) % M / M, arc[i + 1] / 12), (j / M, arc[i + 1] / 12)
            trisU += [ua, ub, uc, ua, uc, ud]
    for ri, flip in ((0, False), (len(rings) - 1, True)):
        cen = rings[ri].mean(axis=0); v = arc[ri] / 12
        for j in range(M):
            j2 = (j + 1) % M
            if flip: trisP += [cen, rings[ri][j], rings[ri][j2]]
            else: trisP += [cen, rings[ri][j2], rings[ri][j]]
            cu = (0.5, v)
            trisU += [cu, (j / M, v), ((j + 1) % M / M, v)] if not flip else [cu, ((j + 1) % M / M, v), (j / M, v)]
    P = np.array(trisP, dtype=np.float64).reshape(-1, 3, 3); U = np.array(trisU, dtype=np.float64).reshape(-1, 3, 2)
    vol = float(np.einsum('ij,ij->i', P[:, 0], np.cross(P[:, 1], P[:, 2])).sum() / 6.0)
    if vol < 0:
        P = P[:, [0, 2, 1]]; U = U[:, [0, 2, 1]]
    return P, U

def smoothstep(u):
    u = np.clip(u, 0, 1); return u * u * (3 - 2 * u)

def strap_parts(bod, side, side_name, belt_gap, over):
    pts, cts = [], []
    for z in np.arange(104.5, 139.01, 2.3):
        p, ct = ring_pt(bod, float(z), side * 9.2, True); pts.append(p); cts.append(ct)
    F = pts[-1].copy()
    Bk, ct139 = ring_pt(bod, 139.0, side * 11.0, False)
    V = bod.tris_all.reshape(-1, 3)
    m = (np.sign(V[:, 0]) == side) & (np.abs(V[:, 0]) > 9.0) & (np.abs(V[:, 0]) < 15.0) & (V[:, 2] > 143) & (V[:, 2] < 160) & (np.abs(V[:, 1]) < 11)
    apex = V[m][np.argmax(V[m][:, 2])].copy()
    midF = F + (apex - F) * 0.5 + np.array([0, 0, 1.2]); midB = Bk + (apex - Bk) * 0.5 + np.array([0, 0, 1.2])
    sh = catmull([F, midF, apex, midB, Bk], per=4)
    for p in sh[1:-1]:
        pts.append(p); cts.append(ct139)
    for z in np.arange(136.7, 104.49, -2.3):
        xt = side * (11.0 - (139.0 - float(z)) * (22.2 / 34.5))
        p, ct = ring_pt(bod, float(z), xt, False); pts.append(p); cts.append(ct)
    S = np.array(pts); CT = np.array(cts)
    # light smoothing, then re-project every station onto the mesh
    S1 = S.copy()
    _sm = S[:, 2] <= 137.0
    S1[1:-1] = np.where(_sm[1:-1, None], 0.25 * S[:-2] + 0.5 * S[1:-1] + 0.25 * S[2:], S[1:-1])
    S = S1
    for i in range(len(S)):
        S[i] = closest_on_mesh(bod.tris_all, S[i])
    # frames
    T = np.gradient(S, axis=0); T /= np.maximum(np.linalg.norm(T, axis=1, keepdims=True), 1e-12)
    radial = S[:, :2] - CT; radial = np.column_stack([radial, np.zeros(len(S))])
    radial /= np.maximum(np.linalg.norm(radial, axis=1, keepdims=True), 1e-12)
    s_blend = smoothstep((S[:, 2] - 140.0) / 9.0)
    n_ref = radial * (1 - s_blend[:, None]) + np.array([0, 0, 1.0]) * s_blend[:, None]
    W = np.cross(T, n_ref); W /= np.maximum(np.linalg.norm(W, axis=1, keepdims=True), 1e-12)
    for i in range(1, len(W)):
        if np.dot(W[i], W[i - 1]) < 0: W[i] = -W[i]
    N = np.cross(W, T); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-12)
    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(S, axis=0), axis=1))])
    i_apex = int(np.argmin(np.linalg.norm(S - apex, axis=1)))
    f_pad = smoothstep((11.0 - np.abs(arc - arc[i_apex])) / 3.0)
    widths = 3.8 + 1.3 * f_pad; thicks = 0.34 + 0.28 * f_pad
    # crossing bump for the over strap
    back_mask = S[:, 2] < 139.0
    back_idx = np.where(back_mask & (np.arange(len(S)) > i_apex))[0]
    i_cross = int(back_idx[np.argmin(np.abs(S[back_idx, 0]))]) if len(back_idx) else i_apex
    bump = 0.44 * np.exp(-((np.arange(len(S)) - i_cross) / 3.0) ** 2) if over else np.zeros(len(S))
    u_belt = smoothstep((S[:, 2] - 106.0) / 7.0)
    belt_off = belt_gap + 0.58 + thicks * 0.5
    off = (1 - u_belt) * belt_off + u_belt * (0.34 + thicks * 0.5 + bump) + 0.62 * smoothstep((S[:, 2] - 136.0) / 8.0)
    C = S + N * off[:, None]
    parts = []
    P_r, U_r = ribbon_var(C, W, N, widths, thicks, snap_tris=bod.tris_all, snap_gaps=(off - thicks * 0.5))
    parts.append((f'susp_strap_{side_name}', P_r, U_r))
    # edge stitch rows
    si = 0; arc_last = -10.0
    buckle_idx = []
    front_b = int(np.argmin(np.abs(S[:, 2] - 121.0)))
    back_b_candidates = [i for i in range(i_apex + 1, len(S)) if S[i, 2] < 139.0]
    back_b = int(back_b_candidates[int(np.argmin(np.abs(S[back_b_candidates, 2] - 132.0)))]) if back_b_candidates else front_b
    buckle_idx = [front_b, back_b]
    for i in range(len(S)):
        if S[i, 2] < 108.5 or arc[i] - arc_last < 1.5: continue
        if any(abs(i - bi) <= 2 for bi in buckle_idx): continue
        arc_last = arc[i]
        for sgn in (-1.0, 1.0):
            ctr = C[i] + W[i] * (sgn * (widths[i] * 0.5 - 0.32)) + N[i] * (thicks[i] * 0.5 + 0.07 + 0.18 * smoothstep((S[i, 2] - 134.0) / 8.0))
            P_d, U_d = G.micro_box(ctr, [0.66, 0.14, 0.10], [T[i], W[i], N[i]])
            parts.append((f'susp_stitch_{side_name}{si}', P_d, U_d)); si += 1
    # pad cross stitches
    for pi in (i_apex - 2, i_apex, i_apex + 2):
        if pi < 0 or pi >= len(S): continue
        for dw in np.arange(-(widths[pi] * 0.5 - 0.45), widths[pi] * 0.5 - 0.44, 0.95):
            ctr = C[pi] + W[pi] * float(dw) + N[pi] * (thicks[pi] * 0.5 + 0.03)
            P_d, U_d = G.micro_box(ctr, [0.14, 0.62, 0.09], [T[pi], W[pi], N[pi]])
            parts.append((f'susp_padstitch_{side_name}{si}', P_d, U_d)); si += 1
    # slide buckles (front + back)
    for bj, bi in enumerate(buckle_idx):
        tag = f'susp_buckle{side_name}{bj}'
        for sgn in (-1.0, 1.0):
            ctr = C[bi] + W[bi] * (sgn * (widths[bi] * 0.5 + 0.28)) + N[bi] * 0.85
            P_b, U_b = G.micro_box(ctr, [3.9, 0.50, 0.90], [T[bi], W[bi], N[bi]])
            parts.append((tag + f'_s{int(sgn>0)}', P_b, U_b))
        for sgn in (-1.0, 1.0):
            ctr = C[bi] + T[bi] * (sgn * 2.15) + N[bi] * 0.85
            P_b, U_b = G.micro_box(ctr, [0.50, widths[bi] + 0.95, 0.90], [T[bi], W[bi], N[bi]])
            parts.append((tag + f'_e{int(sgn>0)}', P_b, U_b))
        ctr = C[bi] + N[bi] * 0.85
        P_b, U_b = G.micro_box(ctr, [0.45, widths[bi] + 0.45, 0.72], [T[bi], W[bi], N[bi]])
        parts.append((tag + '_x', P_b, U_b))
    # hooks at both ends
    for end_tag, i in (('f', 0), ('b', len(S) - 1)):
        ct = CT[i]
        rad = np.array([S[i, 0] - ct[0], S[i, 1] - ct[1], 0.0]); rad /= max(np.linalg.norm(rad), 1e-12)
        tang = np.array([-rad[1], rad[0], 0.0])
        up = np.array([0, 0, 1.0])
        nm = f'susp_hook{end_tag}{side_name}'
        P_h, U_h = G.micro_box(C[i] + N[i] * 0.30, [3.0, 1.9, 0.30], [T[i], W[i], N[i]])
        parts.append((nm + 'plate', P_h, U_h))
        P_p, U_p = G.disc_part(C[i] + N[i] * 0.42, W[i], T[i], 0.20, 2.3, n=10)
        parts.append((nm + 'pin', P_p, U_p))
        belt_out = belt_gap + 0.58
        Ct_tip = S[i] + rad * (belt_out - 0.15); Ct_tip[2] = 107.05
        P_t, U_t = G.micro_box(Ct_tip, [1.5, 1.7, 0.34], [-rad, tang, up])
        parts.append((nm + 'tip', P_t, U_t))
        Cc = Ct_tip + rad * 0.85 + np.array([0, 0, -0.85])
        P_l, U_l = G.micro_box(Cc, [0.34, 1.7, 1.9], [rad, tang, up])
        parts.append((nm + 'link', P_l, U_l))
    az_f = math.degrees(math.atan2(S[0, 1] - CT[0, 1], S[0, 0] - CT[0, 0]))
    az_b = math.degrees(math.atan2(S[-1, 1] - CT[-1, 1], S[-1, 0] - CT[-1, 0]))
    print(f'  strap {side_name}: apex={np.round(apex,1)} front_end az={az_f:.0f} back_end az={az_b:.0f} cross i={i_cross} z={S[i_cross,2]:.0f} parts={len(parts)}')
    return parts

susp_parts = strap_parts(REF, +1, 'L', belt_gap=0.88, over=False) + strap_parts(REF, -1, 'R', belt_gap=0.88, over=True)
print('total parts:', len(susp_parts))
for reg in ('torso', 'all'):
    try:
        print(f'clearance[{reg}] = {B._parts_clearance(REF, susp_parts, reg):+.3f}')
    except Exception as e:
        print(f'clearance[{reg}] failed: {e}')
print('--- per-part worst (signed all) ---')
_worst = []
for sn, P, U in susp_parts:
    v = REF.signed_clearance_cm(P.reshape(-1, 3), region='all')
    i = int(np.argmin(v))
    _worst.append((float(v[i]), sn, np.round(P.reshape(-1, 3)[i], 1)))
for w_ in sorted(_worst)[:8]:
    print(w_)

arr_susp = arr_of(builders_from(susp_parts, 'susp', sus_mat))
arr_body = B.smd_dict_to_arrays(REF.smd, {}, (92, 102, 118))
belt_l, belt_hw, _sl = B.build_tactical_belt_v3(REF, z_center=104.0, gap_cm=0.88, belt_w_cm=4.8, detail=True)
arr_belt = arr_of([belt_l, belt_hw])
arr_torso = crop_arr(arr_body)

def plate(rows, fname, title, cw=470, ch=560):
    W = cw * len(rows[0][1]); H = ch * len(rows) + 64
    img = Image.new('RGB', (W, H), (18, 22, 28))
    dr = ImageDraw.Draw(img)
    dr.text((14, 10), title, font=f_t, fill=(225, 230, 238))
    for ri, (label, tiles) in enumerate(rows):
        dr.text((14, 44 + ri * ch), label, font=f_s, fill=(150, 165, 185))
        for ci, (arrs, az, el, sub) in enumerate(tiles):
            t = B.render_scene_ortho(as_list(arrs) if not isinstance(arrs, list) else arrs, az, el, (cw - 12, ch - 34), ss=2, bg=(28, 33, 42), pad_frac=0.90)
            img.paste(t, (ci * cw + 6, 64 + ri * ch))
            dr.text((ci * cw + 14, 64 + ri * ch + ch - 26), sub, font=f_s, fill=(180, 192, 208))
    p = OUT / fname
    img.save(p, quality=90)
    print('saved', p)

onbody = as_list(arr_torso) + as_list(arr_belt) + as_list(arr_susp)
plate([
    ('Suspenders on body + belt', [(onbody, 0, 6, 'FRONT'), (onbody, 38, 10, '3/4 FRONT'), (onbody, 180, 6, 'BACK: X crossing'), (onbody, 90, 6, 'SIDE (shoulder)')]),
], 'susp_onbody.jpg', 'v13 prototype — LC-2 suspenders on body')
plate([
    ('Suspenders alone (worn shape)', [(arr_susp, 0, 6, 'FRONT'), (arr_susp, 38, 12, '3/4'), (arr_susp, 180, 6, 'BACK: X'), (arr_susp, 0, 68, 'TOP: shoulder pads')]),
], 'susp_alone.jpg', 'v13 prototype — LC-2 suspenders isolation')
