"""Insert v10 armband construction into smd_geomlib.py before make_band_material.

v10 fixes vs v9 (user: still not reality):
- per-station contours along the arm axis (band TAPERS with the arm; v9 was a rigid
  cylinder of the max envelope radius, standing off the arm at the thin end);
- flattened front panel (cloth panel bridges slightly, letters not wrapped on a drum),
  side fold dents, bottom-edge flare + edge waviness (cloth, not a tube);
- symbol sizes are TOTAL incl. stroke (v9 centreline+stroke overshot spec by ~15%);
  letters get rounded corners (Chaikin) + dashed perimeter stitch tubes;
- USMC peak is a smooth hill profile (reference photos), not a triangle;
- medic cross sized to worn photos (~63% of band width).
"""
import pathlib

NEW_CODE = '''
# ================= v10 armband: per-station tapered cloth brassard =================

def band_profile_stations(body, p0, p1, t_center, z_lo, z_hi, n_st=11, n_ang=72, max_rad=9.0):
    """Arm contours at stations along the bone axis (z relative to t_center, cm).

    Each station is sliced on its own centre, so the lofted band follows the true
    taper and centre drift of the limb (v9 used one max-envelope contour = rigid tube).
    """
    p0a, p1a = np.asarray(p0, dtype=np.float64), np.asarray(p1, dtype=np.float64)
    u = p1a - p0a
    L = float(np.linalg.norm(u)); u = u / L
    sl_c = body.slice_limb(p0a, p1a, float(t_center), n_ang=n_ang, max_rad=max_rad)
    c0 = np.asarray(sl_c['ctr'], dtype=np.float64)
    f = np.asarray(sl_c['fwd_axis'], dtype=np.float64); f = f - np.dot(f, u) * u; f /= np.linalg.norm(f)
    s = np.cross(u, f); s /= np.linalg.norm(s)
    th = np.linspace(0.0, 2.0 * math.pi, n_ang, endpoint=False)
    zs = np.linspace(z_lo, z_hi, n_st)
    ctrs, rs = [], []
    ctr_prev = c0
    for z_ in zs:
        t_ = float(np.clip(t_center + z_ / L, 0.03, 0.97))
        sl = body.slice_limb(p0a, p1a, t_, ctr_init=ctr_prev, n_ang=n_ang, max_rad=max_rad)
        ctr_i = np.asarray(sl['ctr'], dtype=np.float64)
        ctr_prev = ctr_i
        rel = np.asarray(sl['pts3d'], dtype=np.float64) - ctr_i[None, :]
        rel_p = rel - (rel @ u)[:, None] * u[None, :]
        ang = np.arctan2(rel_p @ f, rel_p @ s) % (2.0 * math.pi)
        rad = np.linalg.norm(rel_p, axis=1)
        ang_ext = np.concatenate([ang - 2 * math.pi, ang, ang + 2 * math.pi])
        rad_ext = np.concatenate([rad, rad, rad])
        order = np.argsort(ang_ext)
        r_i = np.interp(th, ang_ext[order], rad_ext[order])
        r_s = r_i.copy()
        for _sh in (-1, 1):
            r_s = np.maximum(r_s, np.roll(r_i, _sh))
        r_s = np.minimum(r_s, 1.35 * float(np.median(r_s)))
        ctrs.append(ctr_i); rs.append(r_s)
    rs = np.array(rs)
    # safety: a station band must cover the limb between stations too (0.97 neighbour max)
    rs2 = rs.copy()
    for i in range(len(rs)):
        if i > 0:
            rs2[i] = np.maximum(rs2[i], 0.97 * rs[i - 1])
        if i < len(rs) - 1:
            rs2[i] = np.maximum(rs2[i], 0.97 * rs[i + 1])
    return {'zs': zs, 'ctrs': np.array(ctrs), 'rs': rs2, 'th': th, 'u': u, 'f': f, 's': s,
            'L': L, 'c0': c0, 't_center': float(t_center)}


def armband_t_center(p0, p1, bottom_above_elbow_cm, width_cm):
    """t_center (from shoulder joint) so the band lower edge sits bottom_above_elbow_cm
    above the elbow joint along the bone axis."""
    L = float(np.linalg.norm(np.asarray(p1, float) - np.asarray(p0, float)))
    return 1.0 - (bottom_above_elbow_cm + 0.5 * width_cm) / L


def cloth_armband_parts_v10(body, p0, p1, t_center, width_cm=10.16, peak_cm=0.0,
                            gap_cm=0.65, thick_cm=0.16, band_mat='armband_wool_navy',
                            symbol=None, symbol_mat='applique_white', symbol2_mat=None,
                            stitch_mat=None, closure='snaps', panel_mat=None,
                            safety_pins=0, seam_back=False, flat_amt=0.30):
    """Cloth brassard v10: per-station tapered band with flattened front panel, side
    fold dents, bottom-edge flare and edge waviness; felt applique ribbons with exact
    TOTAL symbol sizes and dashed perimeter stitching. Returns [(mat, sub, P, U)]."""
    p0a, p1a = np.asarray(p0, float), np.asarray(p1, float)
    prof = band_profile_stations(body, p0a, p1a, t_center,
                                 -(0.5 * width_cm + peak_cm + 1.5), 0.5 * width_cm + 1.5)
    zs = prof['zs']; ctrs = prof['ctrs']; rs = prof['rs']; th = prof['th']
    u = prof['u']; f = prof['f']; s = prof['s']; M = len(th)
    c0 = prof['c0']

    def _seg(z):
        i = int(np.clip(np.searchsorted(zs, z) - 1, 0, len(zs) - 2))
        fr = float(np.clip((z - zs[i]) / max(zs[i + 1] - zs[i], 1e-9), 0.0, 1.0))
        return i, fr

    def ctr_at(z):
        i, fr = _seg(z)
        return ctrs[i] * (1 - fr) + ctrs[i + 1] * fr

    def r_at(theta, z):
        i, fr = _seg(z)
        r_z = rs[i] * (1 - fr) + rs[i + 1] * fr
        th_ext = np.concatenate([th - 2 * math.pi, th, th + 2 * math.pi])
        r_ext = np.concatenate([r_z, r_z, r_z])
        return float(np.interp(np.mod(theta, 2 * math.pi), th_ext, r_ext))

    def radial(theta):
        return math.cos(theta) * s + math.sin(theta) * f

    def tang(theta):
        return -math.sin(theta) * s + math.cos(theta) * f

    def angdiff(a, b):
        return (a - b + math.pi) % (2 * math.pi) - math.pi

    _out_w = np.array([-1.0 if c0[0] < 0 else 1.0, 0.0, 0.0])
    out = _out_w - np.dot(_out_w, u) * u; out /= np.linalg.norm(out)
    theta_out = math.atan2(float(np.dot(out, f)), float(np.dot(out, s)))

    def peak_shape(theta):
        d = abs(angdiff(theta, theta_out)) / 1.05
        if d >= 1.0:
            return 0.0
        return (0.5 + 0.5 * math.cos(math.pi * d)) ** 1.35

    def z_top(theta):
        return -0.5 * width_cm - peak_cm * peak_shape(theta)

    def z_bot(theta):
        return 0.5 * width_cm

    def surfP(theta, z, extra):
        zt, zb = z_top(theta), z_bot(theta)
        d_top = max(z - zt, 0.0); d_bot = max(zb - z, 0.0)
        dz = 0.10 * math.sin(3 * theta + 0.7) * (math.exp(-(d_top / 1.1) ** 2) + math.exp(-(d_bot / 1.1) ** 2))
        ze = z + dz
        d = angdiff(theta, theta_out)
        dr = -flat_amt * math.exp(-(d / 0.95) ** 2)
        frac = float(np.clip((ze - zt) / max(zb - zt, 1e-6), 0.0, 1.0))
        fold_c = 1.35 + 0.10 * math.sin(ze * 0.55)
        fold_amp = 0.12 * (0.55 + 0.45 * math.sin(math.pi * frac))
        dr += -fold_amp * (math.exp(-((d - fold_c) / 0.28) ** 2) + math.exp(-((d + fold_c) / 0.28) ** 2))
        dr += 0.20 * math.exp(-(d_bot / 1.3) ** 2) * (0.40 + 0.60 * math.exp(-(d / 1.6) ** 2))
        dr += -0.07 * math.exp(-(d_top / 0.9) ** 2)
        return ctr_at(ze) + (r_at(theta, ze) + gap_cm + extra + dr) * radial(theta)

    # ---- band solid: outer/inner grids + edge strips ----
    n_row = 6
    O = np.zeros((M, n_row, 3)); I = np.zeros((M, n_row, 3))
    for j, t_ in enumerate(th):
        zt, zb = z_top(t_), z_bot(t_)
        for irow in range(n_row):
            zz = zt + (zb - zt) * irow / (n_row - 1)
            O[j, irow] = surfP(t_, zz, thick_cm)
            I[j, irow] = surfP(t_, zz, 0.0)
    tris, uvs = [], []
    for j in range(M):
        jn = (j + 1) % M
        u0, u1 = 0.998 * j / M, 0.998 * (j + 1) / M
        for irow in range(n_row - 1):
            v0 = irow / (n_row - 1); v1 = (irow + 1) / (n_row - 1)
            a_, b_, c_, d_ = O[j, irow], O[jn, irow], O[jn, irow + 1], O[j, irow + 1]
            tris.append([a_, c_, b_]); tris.append([a_, d_, c_])
            uvs.append([[u0, v0], [u1, v1], [u1, v0]]); uvs.append([[u0, v0], [u0, v1], [u1, v1]])
            a_, b_, c_, d_ = I[j, irow], I[jn, irow], I[jn, irow + 1], I[j, irow + 1]
            tris.append([a_, b_, c_]); tris.append([a_, c_, d_])
            uvs.append([[u0, v0], [u1, v0], [u1, v1]]); uvs.append([[u0, v0], [u1, v1], [u0, v1]])
        # top edge strip (row 0) and bottom edge strip (row n_row-1)
        a_, b_, c_, d_ = O[j, 0], O[jn, 0], I[jn, 0], I[j, 0]
        tris.append([a_, b_, c_]); tris.append([a_, c_, d_])
        uvs.append([[u0, 0.0], [u1, 0.0], [u1, 0.02]]); uvs.append([[u0, 0.0], [u1, 0.02], [u0, 0.02]])
        a_, b_, c_, d_ = O[j, n_row - 1], O[jn, n_row - 1], I[jn, n_row - 1], I[j, n_row - 1]
        tris.append([a_, c_, b_]); tris.append([a_, d_, c_])
        uvs.append([[u0, 1.0], [u1, 0.98], [u1, 1.0]]); uvs.append([[u0, 1.0], [u0, 0.98], [u1, 0.98]])
    parts = [(band_mat, 'band', np.array(tris), np.array(uvs))]
    ro_base = thick_cm  # extra offset of band outer surface

    def panel_patch(theta_c, half_arc_rad, height_cm, extra_base, mat, subname, z_c=0.0, thick_p=0.20):
        ths = np.linspace(theta_c - half_arc_rad, theta_c + half_arc_rad, 13)
        rings = []
        for zz in (z_c - 0.5 * height_cm, z_c, z_c + 0.5 * height_cm):
            outer = np.array([surfP(t_, zz, extra_base + thick_p) for t_ in ths])
            inner = np.array([surfP(t_, zz, extra_base) for t_ in ths[::-1]])
            rings.append(np.vstack([outer, inner]))
        P_p, U_p = loft_closed_solid(np.array(rings))
        return [(mat, subname, P_p, U_p)]

    # ---- swept felt ribbons + perimeter stitch dashes ----
    up_vec = -u
    right_vec = np.cross(up_vec, out); right_vec /= np.linalg.norm(right_vec)
    right_sign = 1.0 if float(np.dot(right_vec, tang(theta_out))) >= 0 else -1.0
    r_mid = r_at(theta_out, 0.0) + gap_cm + thick_cm

    def to_sz(lx, ly):
        return theta_out + right_sign * lx / r_mid, -ly

    def ribbon_sz(pts_tz, width_r, extra, thick_r, mat, subname):
        S_pts = [surfP(t_, z_, extra) for t_, z_ in pts_tz]
        rings = []
        for i, (t_, z_) in enumerate(pts_tz):
            N_ = radial(t_)
            if i == 0:
                T_ = S_pts[1] - S_pts[0]
            elif i == len(S_pts) - 1:
                T_ = S_pts[-1] - S_pts[-2]
            else:
                T_ = S_pts[i + 1] - S_pts[i - 1]
            T_ = T_ - np.dot(T_, N_) * N_
            nT = np.linalg.norm(T_)
            T_ = T_ / nT if nT > 1e-9 else tang(t_)
            A_ = np.cross(T_, N_); A_ /= np.linalg.norm(A_)
            C_ = S_pts[i]
            rings.append(np.array([C_ - A_ * width_r / 2, C_ + A_ * width_r / 2,
                                   C_ + A_ * width_r / 2 + N_ * thick_r, C_ - A_ * width_r / 2 + N_ * thick_r]))
        P_r, U_r = loft_closed_solid(np.array(rings))
        return (mat, subname, P_r, U_r)

    def tube_sz(pts_tz, radius, extra, mat, subname, closed=False, n_side=6):
        S_pts = [surfP(t_, z_, extra) for t_, z_ in pts_tz]
        Np = len(S_pts)
        rings = []
        for i, t_ in enumerate([p_[0] for p_ in pts_tz]):
            N_ = radial(t_)
            if closed:
                T_ = S_pts[(i + 1) % Np] - S_pts[(i - 1) % Np]
            elif i == 0:
                T_ = S_pts[1] - S_pts[0]
            elif i == Np - 1:
                T_ = S_pts[-1] - S_pts[-2]
            else:
                T_ = S_pts[i + 1] - S_pts[i - 1]
            T_ = T_ - np.dot(T_, N_) * N_
            nT = np.linalg.norm(T_)
            T_ = T_ / nT if nT > 1e-9 else tang(t_)
            Ea = np.cross(T_, N_); Ea /= np.linalg.norm(Ea)
            Eb = np.cross(T_, Ea)
            ring = []
            for k in range(n_side):
                a_ = 2 * math.pi * k / n_side
                ring.append(S_pts[i] + radius * (math.cos(a_) * Ea + math.sin(a_) * Eb))
            rings.append(np.array(ring))
        if closed:
            rings.append(rings[0].copy())
        P_t, U_t = loft_closed_solid(np.array(rings), cap_start=not closed, cap_end=not closed)
        return (mat, subname, P_t, U_t)

    def _chaikin(pts):
        if len(pts) < 3:
            return pts
        out_p = [pts[0]]
        for a_, b_ in zip(pts[:-1], pts[1:]):
            out_p.append((0.75 * a_[0] + 0.25 * b_[0], 0.75 * a_[1] + 0.25 * b_[1]))
            out_p.append((0.25 * a_[0] + 0.75 * b_[0], 0.25 * a_[1] + 0.75 * b_[1]))
        out_p.append(pts[-1])
        return out_p

    def _stitch_dashes(pts_ls, cy, extra_top, mat, subname):
        # pts_ls: letter-space dense polyline (one edge of the applique); dashes 0.34 on / 0.30 off
        pts_tz = [to_sz(lx, ly + cy) for lx, ly in pts_ls]
        P3 = [surfP(t_, z_, extra_top) for t_, z_ in pts_tz]
        seg = [float(np.linalg.norm(P3[i + 1] - P3[i])) for i in range(len(P3) - 1)]
        total = sum(seg)
        def _interp_tz(s_target):
            acc = 0.0
            for i, ln in enumerate(seg):
                if acc + ln >= s_target:
                    fr = 0.0 if ln < 1e-9 else (s_target - acc) / ln
                    return (pts_tz[i][0] * (1 - fr) + pts_tz[i + 1][0] * fr,
                            pts_tz[i][1] * (1 - fr) + pts_tz[i + 1][1] * fr), i
                acc += ln
            return pts_tz[-1], len(seg) - 1
        s0 = 0.0
        emitted = []
        while s0 < total - 0.05:
            s1 = min(s0 + 0.34, total)
            dash = [_interp_tz(s0)[0]]
            acc = 0.0
            for i, ln in enumerate(seg):
                acc += ln
                if s0 < acc < s1:
                    dash.append(pts_tz[i + 1])
            dash.append(_interp_tz(s1)[0])
            # drop near-duplicate consecutive points
            dd = [dash[0]]
            for p_ in dash[1:]:
                if abs(p_[0] - dd[-1][0]) > 1e-6 or abs(p_[1] - dd[-1][1]) > 1e-6:
                    dd.append(p_)
            if len(dd) >= 2:
                emitted.append(tube_sz(dd, 0.05, extra_top, mat, subname))
            s0 += 0.64
        return emitted

    def ribbon_letter(pts_l, width_r, mat, subname, cy=0.0, extra=None, thick_r=0.14, stitch=None):
        dense = [pts_l[0]]
        for a_, b_ in zip(pts_l[:-1], pts_l[1:]):
            seg_len = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
            nseg = max(1, int(math.ceil(seg_len / 0.45)))
            for k in range(1, nseg + 1):
                dense.append((a_[0] + (b_[0] - a_[0]) * k / nseg, a_[1] + (b_[1] - a_[1]) * k / nseg))
        dense = _chaikin(dense)
        pts_tz = [to_sz(lx, ly + cy) for lx, ly in dense]
        ex = ro_base - 0.05 if extra is None else extra
        parts.append(ribbon_sz(pts_tz, width_r, ex, thick_r, mat, subname))
        if stitch:
            for sgn in (-1.0, 1.0):
                edge = []
                for i, p_ in enumerate(dense):
                    if i == 0:
                        tv = (dense[1][0] - p_[0], dense[1][1] - p_[1])
                    elif i == len(dense) - 1:
                        tv = (p_[0] - dense[i - 1][0], p_[1] - dense[i - 1][1])
                    else:
                        tv = (dense[i + 1][0] - dense[i - 1][0], dense[i + 1][1] - dense[i - 1][1])
                    tn = math.hypot(tv[0], tv[1])
                    if tn < 1e-9:
                        edge.append(p_); continue
                    nv = (-tv[1] / tn, tv[0] / tn)
                    off = sgn * max(width_r / 2 - 0.17, 0.02)
                    edge.append((p_[0] + nv[0] * off, p_[1] + nv[1] * off))
                parts.extend(_stitch_dashes(edge, cy, ex + thick_r - 0.02, stitch, subname + '_st'))

    GLYPH = {
        'M': [[(-0.30, -0.5), (-0.30, 0.5)], [(-0.30, 0.5), (0.0, -0.15)],
              [(0.30, 0.5), (0.0, -0.15)], [(0.30, -0.5), (0.30, 0.5)]],
        'P': [[(-0.28, -0.5), (-0.28, 0.5)],
              [(-0.28, 0.5), (0.14, 0.5), (0.26, 0.36), (0.28, 0.14), (0.28, -0.02), (0.16, -0.14), (-0.28, -0.14)]],
        'G': [[(-0.28, 0.5), (-0.28, -0.5), (0.24, -0.5), (0.24, -0.05), (-0.02, -0.05)],
              [(-0.28, 0.5), (0.22, 0.5), (0.30, 0.43)]],
        'U': [[(-0.28, 0.5), (-0.28, -0.30), (-0.17, -0.45), (0.0, -0.5), (0.17, -0.45), (0.28, -0.30), (0.28, 0.5)]],
        'I': [[(0.0, -0.5), (0.0, 0.5)]],
        'D': [[(-0.28, -0.5), (-0.28, 0.5)],
              [(-0.28, 0.5), (0.10, 0.5), (0.22, 0.37), (0.28, 0.16), (0.28, -0.16), (0.22, -0.37), (0.10, -0.5), (-0.28, -0.5)]],
        'E': [[(-0.26, -0.5), (-0.26, 0.5)], [(-0.26, 0.5), (0.28, 0.5)],
              [(-0.26, 0.03), (0.18, 0.03)], [(-0.26, -0.5), (0.28, -0.5)]],
    }
    ADV = {'M': 0.74, 'P': 0.68, 'G': 0.72, 'U': 0.68, 'I': 0.32, 'D': 0.70, 'E': 0.64}

    def text_ribbons(text, H_total, stroke, mat, subname, cy=0.0, extra=None, stitch=None):
        # H_total INCLUDES the stroke width (regulation letter height); centreline = H_total - stroke
        Hc = H_total - stroke
        gap_t = 0.16 * H_total
        total_w = sum(ADV[ch_] * H_total for ch_ in text) + gap_t * (len(text) - 1)
        pen = -total_w / 2
        for ch_ in text:
            for poly in GLYPH[ch_]:
                pts_l = [(pen + px * Hc + ADV[ch_] * H_total / 2, py * Hc) for px, py in poly]
                ribbon_letter(pts_l, stroke, mat, subname, cy=cy, extra=extra, stitch=stitch)
            pen += ADV[ch_] * H_total + gap_t

    def safety_pin(theta_c, z_c):
        roff_p = ro_base + 0.02
        pts_e = []
        for k in range(22):
            ph = 2 * math.pi * k / 22
            pts_e.append((theta_c + (2.54 / r_mid) * math.cos(ph), z_c + 0.62 * math.sin(ph)))
        parts.append(tube_sz(pts_e, 0.085, roff_p, 'gunmetal_steel', 'safety_pin', closed=True))
        bar = [(theta_c + 2.05 / r_mid, z_c - 0.62), (theta_c + 2.05 / r_mid, z_c + 0.62)]
        parts.append(tube_sz(bar, 0.085, roff_p, 'gunmetal_steel', 'safety_pin_bar'))

    # ---- applique symbols (exact TOTAL sizes) ----
    if symbol == 'MP' and not panel_mat:
        text_ribbons('MP', 6.35, 1.27, symbol_mat, 'applique_mp', stitch=stitch_mat)
    elif symbol == 'cross':
        # one-piece red felt Geneva cross: overall 6.4cm (~63% of band, worn photos), arm 2.13cm
        Ov, Aw = 3.2, 2.13
        ribbon_letter([(0, -Ov), (0, Ov)], Aw, symbol_mat, 'applique_cross', stitch=None)
        ribbon_letter([(-Ov, 0), (Ov, 0)], Aw, symbol_mat, 'applique_cross', extra=ro_base - 0.03, stitch=None)
        if stitch_mat:
            ha, hf, d_ = Aw / 2, Ov, 0.18
            poly = [(-ha + d_, hf - d_), (ha - d_, hf - d_), (ha - d_, ha - d_), (hf - d_, ha - d_),
                    (hf - d_, -ha + d_), (ha - d_, -ha + d_), (ha - d_, -hf + d_), (-ha + d_, -hf + d_),
                    (-ha + d_, -ha + d_), (-hf + d_, -ha + d_), (-hf + d_, ha - d_), (-ha + d_, ha - d_),
                    (-ha + d_, hf - d_)]
            dense_p = []
            for a_, b_ in zip(poly[:-1], poly[1:]):
                seg_len = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
                nseg = max(1, int(math.ceil(seg_len / 0.45)))
                for k in range(nseg):
                    dense_p.append((a_[0] + (b_[0] - a_[0]) * k / nseg, a_[1] + (b_[1] - a_[1]) * k / nseg))
            dense_p.append(poly[-1])
            parts.extend(_stitch_dashes(dense_p, 0.0, ro_base - 0.03 + 0.14 - 0.02, stitch_mat, 'applique_cross_st'))
    elif symbol == 'diamond':
        loop_d = [(0, 2.54), (2.05, 0), (0, -2.54), (-2.05, 0), (0, 2.54)]
        ribbon_letter(loop_d, 0.50, symbol_mat, 'applique_diamond', cy=8.0)
        if symbol2_mat:
            P_dc, U_dc = disc_part(surfP(theta_out, -8.0, ro_base + 0.03), radial(theta_out), u, 0.85, 0.18, n=18)
            parts.append((symbol2_mat, 'applique_disc', P_dc, U_dc))
            text_ribbons('GUIDE', 2.9, 0.52, symbol2_mat, 'applique_text', cy=3.2)
    if panel_mat:
        parts.extend(panel_patch(theta_out, 4.10 / r_mid, 4.8, ro_base - 0.04, panel_mat, 'id_panel'))
        if symbol == 'MP':
            text_ribbons('MP', 3.33, 0.62, symbol_mat, 'applique_mp', extra=ro_base + 0.11, stitch=None)

    # ---- closure at inner-back side + optional back seam ----
    theta_cl = theta_out - right_sign * 2.65
    if seam_back:
        pts_seam = [(theta_cl, -0.5 * width_cm + 0.9), (theta_cl, 0.0), (theta_cl, 0.5 * width_cm - 0.9)]
        parts.append(ribbon_sz(pts_seam, 0.34, ro_base - 0.03, 0.09, 'thread_grey', 'back_seam'))
    if closure == 'velcro':
        parts.extend(panel_patch(theta_cl, 0.52, width_cm - 2.6, ro_base - 0.04, 'neoprene_dark', 'closure_velcro'))
        parts.extend(panel_patch(theta_cl + right_sign * 0.72, 0.40, 3.4, ro_base + 0.12, 'neoprene_dark', 'closure_tongue'))
    elif closure == 'velcro2':
        for zc_ in (-0.24 * width_cm, 0.24 * width_cm):
            parts.extend(panel_patch(theta_cl, 0.55, 0.34 * width_cm, ro_base - 0.04, 'neoprene_dark', 'closure_velcro', z_c=zc_))
            parts.extend(panel_patch(theta_cl + right_sign * 0.78, 0.42, 2.4, ro_base + 0.12, 'neoprene_dark', 'closure_tongue', z_c=zc_))
    elif closure == 'snaps':
        for zf_ in (-0.34, -0.11, 0.11, 0.34):
            P_sn, U_sn = disc_part(surfP(theta_cl, zf_ * width_cm, ro_base + 0.08), radial(theta_cl), u, 0.72, 0.20, n=16)
            parts.append(('gunmetal_steel', 'closure_snap', P_sn, U_sn))
    if safety_pins:
        for zi in (-2.4, 2.4)[:safety_pins]:
            safety_pin(theta_cl, zi)
    return parts


'''

p = pathlib.Path('scripts/smd_geomlib.py')
s = p.read_text()
marker = "def make_band_material("
assert s.count(marker) == 1
i = s.index(marker)
# back up to the blank lines before def
s = s[:i] + NEW_CODE + s[i:]
p.write_text(s)
print('v10 armband inserted')
