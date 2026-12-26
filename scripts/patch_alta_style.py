"""One-shot patch: add alta_style mode to sculpted_limb_pad (scripts/smd_geomlib.py).
Gated behind alta_style=False default -> v3/v4/v5 rebuilds unchanged."""
import pathlib

p = pathlib.Path('scripts/smd_geomlib.py')
src = p.read_text()

def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f'count {c} != {n} for: {old[:80]!r}'
    src = src.replace(old, new)

# A signature
rep("sleeve_gap_cm=0.50, sleeve_thick_cm=0.40, sleeve_width_cm=5.2, detail=False):",
    "sleeve_gap_cm=0.50, sleeve_thick_cm=0.40, sleeve_width_cm=5.2, detail=False, alta_style=False):")

# B cup floats over foam sectors in alta mode
rep("""    backing_thick = 0.55
    cup_back_dist = r_fwd_body + gap_cm + backing_thick""",
    """    backing_thick = 0.55
    cup_back_dist = r_fwd_body + gap_cm + backing_thick + (0.85 if alta_style else 0.0)  # alta: cap over foam sectors""")

# C eval_cup_pt: flatter dome + horizontal ribs in alta mode
rep("""        dome = (max(0.0, 1.0 - r2) ** 0.62)  # flatter shell, dome->0 at rim (was 0.47 ball!)
        x_loc = u_n * rx_c
        z_loc = v_n * rz_c
        rib = 0.0
        if add_ribs and r2 < 0.78:
            rib = 0.28 * (math.exp(-((u_n - 0.30) / 0.12) ** 2) +
                          math.exp(-((u_n + 0.30) / 0.12) ** 2) +
                          0.75 * math.exp(-(u_n / 0.11) ** 2)) * (1.0 - r2 / 0.78)""",
    """        dome = (max(0.0, 1.0 - r2) ** (0.92 if alta_style else 0.62))  # alta: flat plate crown, steep rim falloff
        x_loc = u_n * rx_c
        z_loc = v_n * rz_c
        rib = 0.0
        if add_ribs and r2 < 0.78:
            if alta_style:  # horizontal stiffening ribs (Viper/Alta shell), low profile
                rib = 0.16 * (math.exp(-((v_n - 0.34) / 0.11) ** 2) +
                              math.exp(-((v_n + 0.34) / 0.11) ** 2) +
                              0.8 * math.exp(-((v_n) / 0.12) ** 2)) * (1.0 - r2 / 0.78)
            else:
                rib = 0.28 * (math.exp(-((u_n - 0.30) / 0.12) ** 2) +
                              math.exp(-((u_n + 0.30) / 0.12) ** 2) +
                              0.75 * math.exp(-(u_n / 0.11) ** 2)) * (1.0 - r2 / 0.78)""")

# D backing dome exponent must match eval (12-space indent occurrence)
rep("            dome = (max(0.0, 1.0 - r2) ** 0.62)  # flatter shell, dome->0 at rim (was 0.47 ball!)",
    "            dome = (max(0.0, 1.0 - r2) ** (0.92 if alta_style else 0.62))")

# E rolled rim bead stronger in alta
rep("rim_out = r_out[-1] + 0.24 * (r_out[-1] - rim_mid)",
    "rim_out = r_out[-1] + (0.55 if alta_style else 0.24) * (r_out[-1] - rim_mid)")
rep("rim_in = r_in[-1] + 0.24 * (r_in[-1] - rim_mid)",
    "rim_in = r_in[-1] + (0.55 if alta_style else 0.24) * (r_in[-1] - rim_mid)")

# F alta sectors + cap bead + grommets, inserted after backing append
rep("    parts.append(('pad_backing', P_bk, U_bk, bone_cup))",
    """    parts.append(('pad_backing', P_bk, U_bk, bone_cup))

    if alta_style:
        # --- ALTA-STYLE (learned from real AltaCONTOUR/Viper photos 2026-12-25) ---
        # Front foam body in TWO sections (upper/lower bone) with a 1.6cm fabric interval at
        # the joint axis instead of v4 hinge plates. Cap sits in a pocket on the sections.
        def _sector(prof, off_u, width_s, b_tgt, nm):
            u_s = np.asarray(prof['u_axis'], dtype=np.float64); u_s /= np.linalg.norm(u_s)
            f_s = np.asarray(prof['fwd_axis'], dtype=np.float64); f_s = f_s - np.dot(f_s, u_s) * u_s; f_s /= np.linalg.norm(f_s)
            s_s = np.cross(u_s, f_s); s_s /= np.linalg.norm(s_s)
            r_s = np.asarray(prof['r'], dtype=np.float64)
            r_floor = float(np.percentile(r_s, 75))
            c_s = c_limb + off_u * u_s
            angs = np.linspace(0.5 * math.pi - 1.45, 0.5 * math.pi + 1.45, 19)
            ctrs, ups, rads, dlist = [], [], [], []
            for a in angs:
                d_out = math.cos(a) * s_s + math.sin(a) * f_s
                idx_a = int(round(a / (2.0 * math.pi) * len(r_s))) % len(r_s)
                r_base = max(float(r_s[idx_a]), r_floor) + sleeve_gap_cm + sleeve_thick_cm + 0.18  # sleeve outer
                r_ctr = r_base + 0.18 + 0.425  # sector inner face 0.18 above sleeve outer, thick 0.85
                ctrs.append(c_s + r_ctr * d_out); ups.append(u_s); rads.append(d_out); dlist.append(d_out)
            P_sc, U_sc = swept_closed_strap(np.array(ctrs), np.array(ups), np.array(rads),
                                            width_cm=width_s, thick_cm=0.85, n_sec=10)
            parts.append((nm, P_sc, U_sc, b_tgt))
            for ei, e_off in enumerate((-(0.5 * width_s - 0.15), (0.5 * width_s - 0.15))):
                pts = [ct + e_off * u_s + 0.30 * d for ct, d in zip(ctrs, dlist)]
                P_pp, U_pp = piping_along_path(pts, radius_cm=0.17, closed=False, n_rad=8)
                parts.append((f'{nm}_binding_{ei}', P_pp, U_pp, b_tgt))
        _sec_dist = 0.32 * cup_h_cm
        _sec_w = 0.52 * cup_h_cm
        if has_sleeve_up:
            _sector(sleeve_upper_profile, 0.8 - _sec_dist, _sec_w, bone_upper, 'pad_sector_upper')
        if has_sleeve_lo:
            _sector(sleeve_lower_profile, 0.8 + _sec_dist, _sec_w, bone_lower, 'pad_sector_lower')
        # Rolled bead ring around cap rim (Alta cap signature) + 6 grommet eyelets
        _bead = [eval_cup_pt(0.94 * math.cos(2 * math.pi * i / 36), 0.94 * math.sin(2 * math.pi * i / 36), -0.06) for i in range(36)]
        P_bd, U_bd = piping_along_path(_bead, radius_cm=0.20, closed=True, n_rad=10)
        parts.append(('pad_cupbead', P_bd, U_bd, bone_cup))
        for gi, (un_, vn_) in enumerate([(-0.52, 0.72), (0.52, 0.72), (-0.85, 0.0), (0.85, 0.0), (-0.52, -0.72), (0.52, -0.72)]):
            ctr_g = eval_cup_pt(un_, vn_, -0.02)
            n_g = f + (un_ * s + vn_ * u) * 0.45; n_g = n_g / np.linalg.norm(n_g)
            P_g, U_g = disc_part(ctr_g, n_g, s, 0.40, 0.20, n=16)
            parts.append((f'pad_rivet_grommet_{gi}', P_g, U_g, bone_cup))""")

# G no hinge plates in alta mode (fabric interval instead)
rep("""    if has_sleeve_lo:
        prof_lo = sleeve_lower_profile""",
    """    if has_sleeve_lo and not alta_style:
        prof_lo = sleeve_lower_profile""")

# H no front stitch patch in alta mode (fabric tabs at sides instead)
rep("""        # Stitch patch peeking out from under strap front (reinforced bartack rectangle on sleeve!)
        if (s_idx == 0 and has_sleeve_up) or (s_idx == 1 and has_sleeve_lo):""",
    """        # Stitch patch peeking out from under strap front (reinforced bartack rectangle on sleeve!)
        if not alta_style and ((s_idx == 0 and has_sleeve_up) or (s_idx == 1 and has_sleeve_lo)):""")

# I AltaLok triangle tab + post over the side buckle (alta only), after buckle append
rep("""        parts.append((f'pad_strap_buckle_{"upper" if s_idx==0 else "lower"}', P_bk2, U_bk2, b_target))""",
    """        parts.append((f'pad_strap_buckle_{"upper" if s_idx==0 else "lower"}', P_bk2, U_bk2, b_target))
        if alta_style:
            # AltaLok triangle: apex toward the joint, base over the strap slot, ONE round post at apex
            _sgn = -1.0 if s_idx == 0 else 1.0
            _side_t = np.cross(b_dir, u_l); _side_t = _side_t / max(np.linalg.norm(_side_t), 1e-9)
            _tab_c = b_pos + b_dir * 0.34
            _tri = np.array([[-1.55, -1.15 * _sgn], [1.55, -1.15 * _sgn], [0.0, 1.40 * _sgn]])
            _rings_t = []
            for _rr in (0.0, 0.32):
                _rings_t.append(_tab_c[None, :] + _tri[:, 0:1] * _side_t[None, :] + _tri[:, 1:2] * u_l[None, :] + _rr * b_dir[None, :])
            P_t, U_t = loft_closed_solid(np.array(_rings_t))
            parts.append((f'pad_buckle_tab_{"upper" if s_idx==0 else "lower"}', P_t, U_t, b_target))
            P_tp, U_tp = disc_part(_tab_c + u_l * (0.75 * _sgn) + b_dir * 0.40, b_dir, u_l, 0.52, 0.24, n=18)
            parts.append((f'pad_rivet_tabpost_{"upper" if s_idx==0 else "lower"}', P_tp, U_tp, b_target))""")

p.write_text(src)
print('alta_style patch OK')
