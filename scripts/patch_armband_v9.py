"""Replace cloth_armband_parts with the exact-spec version (v9) + add make_band_material.

Changes vs v8 (user: 'too crude, scraps' - exact materials/sizes/parameters):
- Applique = swept felt RIBBONS (loft along surface path), not segmented boxes.
- Glyph library (M,P,G,U,I,D,E centerlines) with regulation letter heights;
  cross = one-piece felt cross ribbons; diamond+disc emblem; GUIDE text ribbons.
- Band UV: outer face v 0..1 full texture (dedicated band cloth texture with fine
  stitch lines at both hems drawn into diffuse+normal) - geometry hem dashes removed.
- Exact closures: 4 buttons / safety pins + back seam / 2 velcro straps / velcro tongue.
- make_band_material: fine weave (physical thread pitch), hem stitch dashes, cloth phong.
"""
import pathlib

p = pathlib.Path('scripts/smd_geomlib.py')
src = p.read_text()
start = src.index("def cloth_armband_parts(")
end = src.index("# =============================================================================\n# 5. PROCEDURAL")
new_func = r'''def cloth_armband_parts(arm_profile, width_cm=10.16, gap_cm=0.45, thick_cm=0.16, peak_cm=0.0,
                        band_mat='armband_wool_navy', symbol=None, symbol_mat='applique_white',
                        symbol2_mat=None, symbol_scale=1.0, symbol_yoff=0.0, symbol_roff_off=0.0,
                        closure='snaps', panel_mat=None, safety_pins=0, seam_back=False,
                        hem_mat=None):
    """Exact-spec cloth sleeve brassard on the true upper-arm envelope (v9).

    Regulation sizes (AR 670-1 21-30 / product specs): cloth brassard 4in (10.16cm) wide,
    MP letters 2.5in (6.35cm) high; USMC duty 9in (22.9cm) high at peak, EGA 2x2in;
    subdued MP device letters 1-5/16in (3.33cm). Applique symbols are swept felt ribbons
    bent onto the surface (loft along the glyph path), never segmented boxes.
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

    _out_w = np.array([-1.0 if c[0] < 0 else 1.0, 0.0, 0.0])
    out = _out_w - np.dot(_out_w, u) * u; out /= np.linalg.norm(out)
    theta_out = math.atan2(float(np.dot(out, f)), float(np.dot(out, s)))

    def angdiff(a, b):
        return (a - b + math.pi) % (2 * math.pi) - math.pi

    # shoulder-side edge (-u) carries the optional peak (USMC: +10.2cm at outer centre)
    _peak_shape = np.clip(1.0 - np.abs([angdiff(t, theta_out) for t in th]) / 0.95, 0.0, 1.0)
    z_elbow = np.full(M, 0.5 * width_cm)
    z_shoulder = -0.5 * width_cm - peak_cm * _peak_shape
    cs, sn = np.cos(th), np.sin(th)
    dirv = cs[:, None] * s[None, :] + sn[:, None] * f[None, :]
    r_in = r_env + gap_cm
    r_out = r_in + thick_cm
    L_ob = c[None, :] + z_shoulder[:, None] * u[None, :] + r_out[:, None] * dirv
    L_ot = c[None, :] + z_elbow[:, None] * u[None, :] + r_out[:, None] * dirv
    L_it = c[None, :] + z_elbow[:, None] * u[None, :] + r_in[:, None] * dirv
    L_ib = c[None, :] + z_shoulder[:, None] * u[None, :] + r_in[:, None] * dirv
    # UV: outer face gets the full texture height (v: shoulder 0 -> elbow 1) so the
    # dedicated band-cloth texture (hem stitch lines at v~0.06/0.94) lands correctly.
    v_pairs = [(0.0, 1.0), (0.99, 1.0), (1.0, 0.0), (0.0, 0.01)]
    tris, uvs = [], []
    loops = [L_ob, L_ot, L_it, L_ib]
    for li in range(4):
        la, lb = loops[li], loops[(li + 1) % 4]
        va, vb = v_pairs[li]
        for j in range(M):
            jn = (j + 1) % M
            tris.append([la[j], la[jn], lb[jn]])
            tris.append([la[j], lb[jn], lb[j]])
            u0, u1 = 0.998 * j / M, 0.998 * (j + 1) / M
            uvs.append([[u0, va], [u1, va], [u1, vb]])
            uvs.append([[u0, va], [u1, vb], [u0, vb]])
    parts = [(band_mat, 'band', np.array(tris), np.array(uvs))]
    ro_base = gap_cm + thick_cm

    def panel_patch(theta_c, half_arc_rad, height_cm, roff, mat, subname, z_c=0.0, thick_p=0.20):
        ths = np.linspace(theta_c - half_arc_rad, theta_c + half_arc_rad, 13)
        rings = []
        for zz in (z_c - 0.5 * height_cm, z_c, z_c + 0.5 * height_cm):
            outer = np.array([surfP(t_, zz, roff + thick_p) for t_ in ths])
            inner = np.array([surfP(t_, zz, roff) for t_ in ths[::-1]])
            rings.append(np.vstack([outer, inner]))
        P_p, U_p = loft_closed_solid(np.array(rings))
        return [(mat, subname, P_p, U_p)]

    # ---- swept felt ribbons on the surface (applique) ----
    up_vec = -u
    right_vec = np.cross(up_vec, out); right_vec /= np.linalg.norm(right_vec)
    right_sign = 1.0 if float(np.dot(right_vec, tang(theta_out))) >= 0 else -1.0
    r_mid = r_at(theta_out) + ro_base

    def to_sz(lx, ly):
        return theta_out + right_sign * lx / r_mid, -ly

    def ribbon_sz(pts_tz, width_r, roff, thick_r, mat, subname):
        S_pts = [surfP(t_, z_, roff) for t_, z_ in pts_tz]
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

    def ribbon_letter(pts_l, width_r, mat, subname, cy=0.0, roff=None, thick_r=0.14):
        # subdivide polyline in letter space (<=0.5cm steps) then bend onto surface
        dense = [pts_l[0]]
        for a_, b_ in zip(pts_l[:-1], pts_l[1:]):
            seg_len = math.hypot(b_[0] - a_[0], b_[1] - a_[1])
            nseg = max(1, int(math.ceil(seg_len / 0.5)))
            for k in range(1, nseg + 1):
                dense.append((a_[0] + (b_[0] - a_[0]) * k / nseg, a_[1] + (b_[1] - a_[1]) * k / nseg))
        pts_tz = [to_sz(lx, ly + cy) for lx, ly in dense]
        return ribbon_sz(pts_tz, width_r, ro_base - 0.05 + symbol_roff_off if roff is None else roff,
                         thick_r, mat, subname)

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

    def text_ribbons(text, H, sw, mat, subname, cy=0.0, roff=None):
        gap_t = 0.14 * H
        total_w = sum(ADV[ch_] * H for ch_ in text) + gap_t * (len(text) - 1)
        pen = -total_w / 2
        for ch_ in text:
            for poly in GLYPH[ch_]:
                pts_l = [(pen + px * H + ADV[ch_] * H / 2, py * H) for px, py in poly]
                parts.append(ribbon_letter(pts_l, sw, mat, subname, cy=cy, roff=roff))
            pen += ADV[ch_] * H + gap_t

    def tube_sz(pts_tz, radius, roff, mat, subname, closed=False, n_side=8):
        S_pts = [surfP(t_, z_, roff) for t_, z_ in pts_tz]
        if closed:
            S_pts = S_pts + [S_pts[0]]
            pts_tz2 = list(pts_tz) + [pts_tz[0]]
        else:
            pts_tz2 = list(pts_tz)
        rings = []
        for i, t_ in enumerate([p_[0] for p_ in pts_tz2]):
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
            Ea = np.cross(T_, N_); Ea /= np.linalg.norm(Ea)
            Eb = np.cross(T_, Ea)
            ring = []
            for k in range(n_side):
                a_ = 2 * math.pi * k / n_side
                ring.append(S_pts[i] + radius * (math.cos(a_) * Ea + math.sin(a_) * Eb))
            rings.append(np.array(ring))
        P_t, U_t = loft_closed_solid(np.array(rings), cap_start=not closed, cap_end=not closed)
        return (mat, subname, P_t, U_t)

    def safety_pin(theta_c, z_c):
        # 2in (5.08cm) safety pin lying flat: oval wire loop + cross bar, black steel
        roff_p = ro_base + 0.02
        pts_e = []
        for k in range(22):
            ph = 2 * math.pi * k / 22
            pts_e.append((theta_c + (0.62 / r_mid) * math.cos(ph), z_c + 2.54 * math.sin(ph)))
        parts.append(tube_sz(pts_e, 0.085, roff_p, 'gunmetal_steel', 'safety_pin', closed=True))
        bar = [(theta_c - 0.62 / r_mid, z_c + 2.05), (theta_c + 0.62 / r_mid, z_c + 2.05)]
        parts.append(tube_sz(bar, 0.085, roff_p, 'gunmetal_steel', 'safety_pin_bar'))

    # ---- applique symbols (exact regulation sizes) ----
    if symbol == 'MP':
        text_ribbons('MP', 6.35 * symbol_scale, 1.08 * symbol_scale, symbol_mat, 'applique_mp', cy=symbol_yoff)
    elif symbol == 'cross':
        # one-piece red felt Geneva cross: overall 7.62cm (3in), arm width 2.54cm (1in)
        _sc = symbol_scale
        parts.append(ribbon_letter([(0, -2.54 * _sc), (0, 2.54 * _sc)], 2.54 * _sc, symbol_mat, 'applique_cross', cy=symbol_yoff))
        parts.append(ribbon_letter([(-2.54 * _sc, 0), (2.54 * _sc, 0)], 2.54 * _sc, symbol_mat, 'applique_cross', cy=symbol_yoff, roff=ro_base - 0.04))
    elif symbol == 'diamond':
        # USMC EGA emblem field: 2in x 2in (5.08cm) embroidered centre + billet title below
        _sc = symbol_scale
        loop_d = [(0, 2.54 * _sc), (2.05 * _sc, 0), (0, -2.54 * _sc), (-2.05 * _sc, 0), (0, 2.54 * _sc)]
        parts.append(ribbon_letter(loop_d, 0.50 * _sc, symbol_mat, 'applique_diamond', cy=symbol_yoff))
        if symbol2_mat:
            P_dc, U_dc = disc_part(surfP(theta_out, -symbol_yoff, ro_base + 0.03), radial(theta_out), u, 1.12 * _sc, 0.16, n=18)
            parts.append((symbol2_mat, 'applique_disc', P_dc, U_dc))
            text_ribbons('GUIDE', 2.7 * _sc, 0.48 * _sc, symbol2_mat, 'applique_text', cy=symbol_yoff - 4.3 * _sc)
    if panel_mat:
        parts.extend(panel_patch(theta_out, 4.15 / r_mid, 4.6, ro_base - 0.04, panel_mat, 'id_panel'))
        if symbol == 'MP':
            text_ribbons('MP', 3.33, 0.58, symbol_mat, 'applique_mp', cy=symbol_yoff, roff=ro_base + 0.10)

    # ---- closure at inner-back side + optional back seam (WWII medic vertical seam) ----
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
    elif closure == 'overlap':
        parts.extend(panel_patch(theta_cl, 0.40, width_cm - 1.4, ro_base - 0.03, band_mat, 'closure_flap'))
        for zi in (-0.18 * width_cm, 0.18 * width_cm):
            P_sn, U_sn = disc_part(surfP(theta_cl + 0.18, zi, ro_base + 0.12), radial(theta_cl), u, 0.50, 0.20, n=16)
            parts.append(('gunmetal_steel', 'closure_snap', P_sn, U_sn))
    if safety_pins:
        for zi in (-2.6, 2.6)[:safety_pins]:
            safety_pin(theta_cl, zi)
    return parts


def make_band_material(out_dir, name, base_rgb, stitch_rgb=(200, 195, 180), size=1024, seed=42,
                       weave_x=3.5, weave_y=14.0, stitch_strength=1.0, phong_exp=12, phong_boost=0.35):
    """Dedicated sleeve-brassard cloth: fine plain weave at physical thread pitch,
    dashed hem stitch lines near both edges (drawn into diffuse + height), cloth phong.
    Returns the same dict shape as make_material_textures."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    base = np.array(base_rgb, dtype=np.float64)
    yy, xx = np.mgrid[0:size, 0:size]
    weave = 0.5 + 0.5 * np.sin(xx * 2 * math.pi / weave_x) * np.sin(yy * 2 * math.pi / weave_y)
    micro = _fbm_tileable(size, [(24, 0.4), (72, 0.35), (144, 0.25)], seed=seed)
    slub = 0.5 + 0.5 * np.sin(yy * 2 * math.pi / 37.0 + 1.7 * np.sin(xx * 2 * math.pi / 211.0))
    hmap = 0.52 * weave + 0.34 * micro + 0.14 * slub
    col = base[None, None, :] * (0.85 + 0.27 * hmap[:, :, None])
    if stitch_strength > 0:
        stitch_c = np.array(stitch_rgb, dtype=np.float64)
        dash = ((xx[0, :] % 34) < 20).astype(np.float64)
        for row_y in (int(size * 0.065), int(size * 0.935)):
            for dy in range(-3, 4):
                w_row = np.clip(1.0 - abs(dy) / 3.0, 0, 1) * stitch_strength
                col[row_y + dy, :, :] = (col[row_y + dy, :, :] * (1 - w_row * dash[None, :, None])
                                          + stitch_c[None, :, None] * w_row * dash[None, :, None])
                hmap[row_y + dy, :] += 0.22 * w_row * dash
    rgb = np.clip(col, 0, 255).astype(np.uint8)
    dx = np.roll(hmap, -1, axis=1) - np.roll(hmap, 1, axis=1)
    dy = np.roll(hmap, -1, axis=0) - np.roll(hmap, 1, axis=0)
    strength = 2.2
    nx = -dx * strength
    ny = +dy * strength
    nz = np.ones_like(nx)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nrgb = np.clip(np.stack([(nx / ln) * 0.5 + 0.5, (ny / ln) * 0.5 + 0.5, (nz / ln) * 0.5 + 0.5], axis=2) * 255.0, 0, 255).astype(np.uint8)
    diff_png = out_dir / f'{name}.png'
    norm_png = out_dir / f'{name}_normal.png'
    Image.fromarray(rgb, 'RGB').save(diff_png)
    Image.fromarray(nrgb, 'RGB').save(norm_png)
    diff_vtf = out_dir / f'{name}.vtf'
    norm_vtf = out_dir / f'{name}_normal.vtf'
    write_vtf72_rgba(rgb, diff_vtf)
    write_vtf72_rgba(nrgb, norm_vtf)
    vmt_txt = ('"VertexLitGeneric"\n{\n\t"$basetexture" "models/groennerland/training_gear_v3/%s"\n\t"$bumpmap" "models/groennerland/training_gear_v3/%s_normal"\n\t"$phong" "1"\n\t"$phongexponent" "%d"\n\t"$phongboost" "%.2f"\n\t"$phongalbedotint" "1"\n\t"$surfaceprop" "default"\n}\n' % (name, name, phong_exp, phong_boost))
    (out_dir / f'{name}.vmt').write_text(vmt_txt)
    return {'diffuse_png': str(diff_png), 'normal_png': str(norm_png), 'diffuse_vtf': str(diff_vtf), 'normal_vtf': str(norm_vtf), 'vmt': str(out_dir / f'{name}.vmt')}


'''
src = src[:start] + new_func + src[end:]
p.write_text(src)
print('cloth_armband_parts v9 + make_band_material written')
