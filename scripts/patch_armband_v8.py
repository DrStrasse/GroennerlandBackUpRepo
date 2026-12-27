"""Insert cloth_armband_parts() into smd_geomlib.py (v8 armband training).

Real brassards are flat cloth bands with a flat appliqued symbol (MP letters, red cross,
USMC peaked cut, tactical ID panel) - NOT a hollow cuff with piping tubes and a raised
shield box (v3-v7 flaw). This builder: band follows the true arm envelope (rolling-max,
no percentile floor), thin cloth (0.22cm), optional triangular peak at the outer side,
applique strokes bent onto the surface, hem stitch dashes, closure panel/snaps at the
inner-back side. Returns [(mat_key, subname, P, U), ...].
"""
import pathlib

p = pathlib.Path('scripts/smd_geomlib.py')
src = p.read_text()
anchor = "# =============================================================================\n# 5. PROCEDURAL 512x512 TEXTURES, SOURCE DIRECTX NORMAL MAPS, VTF 7.2 & VMT"
assert src.count(anchor) == 1

func = '''
def cloth_armband_parts(arm_profile, width_cm=9.5, gap_cm=0.45, thick_cm=0.22, peak_cm=0.0,
                        band_mat='armband_cloth', hem_mat=None, symbol=None,
                        symbol_mat='applique_white', symbol2_mat=None, symbol_scale=1.0,
                        closure='velcro', panel_mat=None):
    """Flat cloth sleeve brassard conforming to the true upper-arm envelope.

    arm_profile: dict from BodySurface.slice_limb_band (ctr/u/f/s/r).
    Symbol strokes are laid onto the curved outer surface (subdivided placed_boxes),
    never floating boxes. Closure sits at the inner-back side (theta_out + ~150deg).
    Returns [(mat_key, subname, P, U), ...].
    """
    c = np.asarray(arm_profile['ctr'], dtype=np.float64)
    u = np.asarray(arm_profile['u_axis'], dtype=np.float64); u /= np.linalg.norm(u)
    f = np.asarray(arm_profile['fwd_axis'], dtype=np.float64); f = f - np.dot(f, u) * u; f /= np.linalg.norm(f)
    s = np.cross(u, f); s /= np.linalg.norm(s)
    th = np.asarray(arm_profile['thetas'], dtype=np.float64)
    r_raw = np.asarray(arm_profile['r'], dtype=np.float64)
    M = len(r_raw)
    r_env = r_raw.copy()
    for _sh in (-2, -1, 1, 2):
        r_env = np.maximum(r_env, np.roll(r_raw, _sh))
    th_ext = np.concatenate([th - 2 * math.pi, th, th + 2 * math.pi])
    r_ext = np.concatenate([r_env, r_env, r_env])

    def r_at(theta):
        return float(np.interp(np.mod(theta, 2 * math.pi), th_ext, r_ext))

    def radial(theta):
        return math.cos(theta) * s + math.sin(theta) * f

    def tang(theta):
        return -math.sin(theta) * s + math.cos(theta) * f

    def surfP(theta, z, roff):
        return c + z * u + (r_at(theta) + roff) * radial(theta)

    # outward (lateral) direction for the R arm: away from torso axis (-X side)
    _out_w = np.array([-1.0 if c[0] < 0 else 1.0, 0.0, 0.0])
    out = _out_w - np.dot(_out_w, u) * u; out /= np.linalg.norm(out)
    theta_out = math.atan2(float(np.dot(out, f)), float(np.dot(out, s)))

    def angdiff(a, b):
        return (a - b + math.pi) % (2 * math.pi) - math.pi

    # top edge: flat, with optional triangular peak centred on the outer side (USMC brassard)
    z_top = 0.5 * width_cm + peak_cm * np.clip(1.0 - np.abs([angdiff(t, theta_out) for t in th]) / 1.15, 0.0, 1.0)
    z_bot = -0.5 * width_cm
    cs, sn = np.cos(th), np.sin(th)
    dirv = cs[:, None] * s[None, :] + sn[:, None] * f[None, :]
    r_in = r_env + gap_cm
    r_out = r_in + thick_cm
    L_ob = c[None, :] + z_bot * u[None, :] + r_out[:, None] * dirv
    L_ot = c[None, :] + z_top[:, None] * u[None, :] + r_out[:, None] * dirv
    L_it = c[None, :] + z_top[:, None] * u[None, :] + r_in[:, None] * dirv
    L_ib = c[None, :] + z_bot * u[None, :] + r_in[:, None] * dirv
    tris, uvs = [], []
    loops = [L_ob, L_ot, L_it, L_ib]
    for li in range(4):
        la, lb = loops[li], loops[(li + 1) % 4]
        for j in range(M):
            jn = (j + 1) % M
            tris.append([la[j], la[jn], lb[jn]])
            tris.append([la[j], lb[jn], lb[j]])
            u0, u1 = 3.0 * j / M, 3.0 * (j + 1) / M
            v0, v1 = li / 4.0, (li + 1) / 4.0
            uvs.append([[u0, v0], [u1, v0], [u1, v1]])
            uvs.append([[u0, v0], [u1, v1], [u0, v1]])
    parts = [(band_mat, 'band', np.array(tris), np.array(uvs))]

    ro_base = gap_cm + thick_cm  # offset of outer cloth face above envelope

    def panel_strips(theta_c, half_arc_rad, height_cm, roff, mat, subname, n_strips=7):
        out_parts = []
        for i in range(n_strips):
            tc = theta_c + (i - 0.5 * (n_strips - 1)) * (2 * half_arc_rad / max(n_strips - 1, 1)) if n_strips > 1 else theta_c
            ctr_p = surfP(tc, 0.0, roff)
            seg_arc = 2 * half_arc_rad * (r_at(tc) + roff) / max(n_strips - 1, 1) * 1.35
            P_p, U_p = placed_box(ctr_p, [seg_arc, 0.18, height_cm], [tang(tc), radial(tc), u], bevel=0.03, n_corner=1)
            out_parts.append((mat, subname, P_p, U_p))
        return out_parts

    # hem stitch dashes (geometry) just inside both cloth edges, following the peak
    if hem_mat:
        for row_i in range(2):
            for i in range(0, M, 2):
                t_ = th[i]
                zt = (z_top[i] - 0.55) if row_i == 0 else (z_bot + 0.55)
                ctr_d = surfP(t_, zt, ro_base + 0.03)
                P_d, U_d = micro_box(ctr_d, [0.55, 0.10, 0.16], [tang(t_), radial(t_), u])
                parts.append((hem_mat, 'hem_stitch', P_d, U_d))

    # ---- applique symbols on the outer face (letter space: x=right viewed from outside, y=up arm) ----
    up_vec = -u
    right_vec = np.cross(up_vec, out); right_vec /= np.linalg.norm(right_vec)
    right_sign = 1.0 if float(np.dot(right_vec, tang(theta_out))) >= 0 else -1.0
    r_mid = r_at(theta_out) + ro_base

    def to_sz(lx, ly):
        return theta_out + right_sign * lx / r_mid, -ly * symbol_scale

    def stroke(p1, p2, sw, mat, roff, subname):
        (t1, z1), (t2, z2) = to_sz(*p1), to_sz(*p2)
        L_cm = math.hypot(delta := (t2 - t1) * r_mid, z2 - z1)
        nseg = max(1, int(math.ceil(L_cm / 1.1)))
        res = []
        for k in range(nseg):
            fa, fb = k / nseg, (k + 1) / nseg
            ta, za = t1 + (t2 - t1) * fa, z1 + (z2 - z1) * fa
            tb, zb = t1 + (t2 - t1) * fb, z1 + (z2 - z1) * fb
            Pa, Pb = surfP(ta, za, roff), surfP(tb, zb, roff)
            seg = Pb - Pa; seg = seg - np.dot(seg, radial(0.5 * (ta + tb))) * radial(0.5 * (ta + tb))
            seg = seg / np.linalg.norm(seg)
            nrm = radial(0.5 * (ta + tb))
            acr = np.cross(seg, nrm)
            ctr_s = 0.5 * (Pa + Pb)
            sub_len = float(np.linalg.norm(Pb - Pa)) + 0.12
            P_s, U_s = placed_box(ctr_s, [sub_len, 0.16, sw * symbol_scale], [seg, nrm, acr], bevel=0.02, n_corner=1)
            res.append((mat, subname, P_s, U_s))
        return res

    def add_strokes(segs, sw, mat, roff, subname):
        for a, b in segs:
            parts.extend(stroke(a, b, sw, mat, roff, subname))

    def mp_strokes():
        S_ = symbol_scale
        M_segs = [((-3.2, -1.8), (-3.2, 1.8)), ((-0.5, -1.8), (-0.5, 1.8)),
                  ((-3.2, 1.8), (-1.85, -0.2)), ((-0.5, 1.8), (-1.85, -0.2))]
        P_segs = [((0.5, -1.8), (0.5, 1.8)), ((0.5, 1.8), (2.3, 1.8)),
                  ((2.3, 1.8), (2.3, 0.2)), ((2.3, 0.2), (0.5, 0.2))]
        return [(tuple(vv * S_ for vv in a), tuple(vv * S_ for vv in b)) for a, b in M_segs + P_segs]

    if symbol == 'MP':
        add_strokes(mp_strokes(), 0.80, symbol_mat, ro_base + 0.08, 'applique_mp')
    elif symbol == 'cross':
        add_strokes([((0, -2.3), (0, 2.3)), ((-2.3, 0), (2.3, 0))], 1.15, symbol_mat, ro_base + 0.08, 'applique_cross')
    elif symbol == 'diamond':
        pts_d = [(0, 2.0), (1.7, 0), (0, -2.0), (-1.7, 0)]
        segs_d = [(pts_d[i], pts_d[(i + 1) % 4]) for i in range(4)]
        add_strokes(segs_d, 0.45, symbol_mat, ro_base + 0.08, 'applique_diamond')
        if symbol2_mat:
            P_dc, U_dc = disc_part(surfP(theta_out, 0.0, ro_base + 0.10), radial(theta_out), u, 0.62 * symbol_scale, 0.18, n=18)
            parts.append((symbol2_mat, 'applique_disc', P_dc, U_dc))
            add_strokes([((-1.9, -2.7), (1.9, -2.7))], 0.55, symbol2_mat, ro_base + 0.08, 'applique_bar')
    if panel_mat:
        parts.extend(panel_strips(theta_out, 0.58, 5.2, ro_base + 0.07, panel_mat, 'id_panel', n_strips=7))
        if symbol == 'MP':
            add_strokes(mp_strokes(), 0.80, symbol_mat, ro_base + 0.24, 'applique_mp')

    # ---- closure at inner-back side ----
    theta_cl = theta_out - right_sign * 2.65
    if closure == 'velcro':
        parts.extend(panel_strips(theta_cl, 0.42, 4.8, ro_base + 0.05, panel_mat or 'neoprene_dark', 'closure_velcro', n_strips=5))
    elif closure == 'snaps':
        for zi in (-2.2, 0.0, 2.2):
            P_sn, U_sn = disc_part(surfP(theta_cl, zi, ro_base + 0.10), radial(theta_cl), u, 0.55, 0.22, n=16)
            parts.append(('gunmetal_steel', 'closure_snap', P_sn, U_sn))
    elif closure == 'overlap':
        parts.extend(panel_strips(theta_cl, 0.40, width_cm - 1.2, ro_base + 0.04, band_mat, 'closure_flap', n_strips=5))
        for zi in (-1.6, 1.6):
            P_sn, U_sn = disc_part(surfP(theta_cl + 0.18, zi, ro_base + 0.12), radial(theta_cl), u, 0.50, 0.20, n=16)
            parts.append(('gunmetal_steel', 'closure_snap', P_sn, U_sn))
    return parts


'''
src = src.replace(anchor, func + anchor)
p.write_text(src)
print('cloth_armband_parts inserted')
