"""Elbow-specific alta redesign (v7): wide oval WRAPPED cap, pocket stitching instead of grommets,
short body sections, close straps. All gated by new params; knee v6 defaults unchanged."""
import pathlib

p = pathlib.Path('scripts/smd_geomlib.py')
src = p.read_text()

def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f'count {c} != {n} for: {old[:90]!r}'
    src = src.replace(old, new)

# A signature params
rep("sleeve_gap_cm=0.50, sleeve_thick_cm=0.40, sleeve_width_cm=5.2, detail=False, alta_style=False):",
    "sleeve_gap_cm=0.50, sleeve_thick_cm=0.40, sleeve_width_cm=5.2, detail=False, alta_style=False,\n                      alta_cup_wrap_cm=0.0, alta_grommet_spec='6', alta_sec_dist_cm=None, alta_sec_w_cm=None,\n                      alta_sector_halfang=2.0, alta_strap_w_upper_cm=None, alta_strap_w_lower_cm=None, alta_gusset_w_cm=2.6):")

# B cap wrap in eval_cup_pt
rep("        y_loc = cup_depth_cm * dome + rib - thick_off",
    """        y_loc = cup_depth_cm * dome + rib - thick_off
        if alta_style and alta_cup_wrap_cm > 0:
            y_loc -= (x_loc * x_loc) / (2.0 * alta_cup_wrap_cm)  # cap moulded around limb (elbow!)""")

# C backing wrap follows cap
rep("            y_from_cup_origin = cup_depth_cm * dome - (cup_thick_cm + backing_thick * t_th)",
    """            y_from_cup_origin = cup_depth_cm * dome - (cup_thick_cm + backing_thick * t_th)
            if alta_style and alta_cup_wrap_cm > 0:
                y_from_cup_origin -= (un * rx_c) ** 2 / (2.0 * alta_cup_wrap_cm)""")

# D sector arc half-angle param
rep("angs = np.linspace(0.5 * math.pi - 2.0, 0.5 * math.pi + 2.0, 25)",
    "angs = np.linspace(0.5 * math.pi - alta_sector_halfang, 0.5 * math.pi + alta_sector_halfang, 25)")

# E section dist/width overrides
rep("        _sec_dist = 0.32 * cup_h_cm\n        _sec_w = 0.52 * cup_h_cm",
    "        _sec_dist = alta_sec_dist_cm if alta_sec_dist_cm is not None else 0.32 * cup_h_cm\n        _sec_w = alta_sec_w_cm if alta_sec_w_cm is not None else 0.52 * cup_h_cm")

# F gusset width param
rep("P_g2, U_g2 = swept_closed_strap(path, ups, rads, width_cm=2.6, thick_cm=0.30, n_sec=8)",
    "P_g2, U_g2 = swept_closed_strap(path, ups, rads, width_cm=alta_gusset_w_cm, thick_cm=0.30, n_sec=8)")

# G grommet spec + pocket stitching for 'none'
rep("""        for gi, (un_, vn_) in enumerate([(-0.52, 0.72), (0.52, 0.72), (-0.85, 0.0), (0.85, 0.0), (-0.52, -0.72), (0.52, -0.72)]):
            ctr_g = eval_cup_pt(un_, vn_, -0.02)
            n_g = f + (un_ * s + vn_ * u) * 0.45; n_g = n_g / np.linalg.norm(n_g)
            P_g, U_g = disc_part(ctr_g, n_g, s, 0.40, 0.20, n=16)
            parts.append((f'pad_rivet_grommet_{gi}', P_g, U_g, bone_cup))""",
    """        _gspec = ([(-0.52, 0.72), (0.52, 0.72), (-0.85, 0.0), (0.85, 0.0), (-0.52, -0.72), (0.52, -0.72)]
                  if alta_grommet_spec == '6' else
                  ([(-0.58, 0.60), (0.58, 0.60), (-0.58, -0.60), (0.58, -0.60)] if alta_grommet_spec == '4' else []))
        for gi, (un_, vn_) in enumerate(_gspec):
            ctr_g = eval_cup_pt(un_, vn_, -0.02)
            n_g = f + (un_ * s + vn_ * u) * 0.45; n_g = n_g / np.linalg.norm(n_g)
            P_g, U_g = disc_part(ctr_g, n_g, s, 0.40, 0.20, n=16)
            parts.append((f'pad_rivet_grommet_{gi}', P_g, U_g, bone_cup))
        if alta_grommet_spec == 'none':
            # Pocket stitching (Alta360 / US-issue elbow): thread dashes on cap face just inside bead
            for si_ in range(26):
                _aa = 2 * math.pi * si_ / 26
                _cs, _sn = math.cos(_aa), math.sin(_aa)
                _ctr_d = eval_cup_pt(0.88 * _cs, 0.88 * _sn, -0.04)
                _e_t = -_sn * s + _cs * u; _e_r = _cs * s + _sn * u
                P_d, U_d = micro_box(_ctr_d + f * 0.06, [0.55, 0.16, 0.24], [_e_t, f, _e_r])
                parts.append((f'pad_sector_pocketstitch_{si_}', P_d, U_d, bone_cup))""")

# H alta strap widths param (strap + tab)
rep("width_cm=((4.2 if s_idx == 0 else 3.2) if alta_style else strap_w_cm), thick_cm=0.42, n_sec=10)",
    "width_cm=(((alta_strap_w_upper_cm or 4.2) if s_idx == 0 else (alta_strap_w_lower_cm or 3.2)) if alta_style else strap_w_cm), thick_cm=0.42, n_sec=10)")
rep("            _sw = 4.2 if s_idx == 0 else 3.2",
    "            _sw = (alta_strap_w_upper_cm or 4.2) if s_idx == 0 else (alta_strap_w_lower_cm or 3.2)")

p.write_text(src)
print('geomlib elbow patch OK')

q = pathlib.Path('scripts/build_training_gear_v3.py')
t = q.read_text()

def repq(old, new, n=1):
    global t
    c = t.count(old)
    assert c == n, f'builder count {c} != {n}: {old[:90]!r}'
    t = t.replace(old, new)

# slices: cup slice closer to tip, strap slices closer to joint (alta elbow)
repq("sl_el = body.slice_limb_band(ua, fa, 0.97, span_frac=0.10, n_samples=3, max_rad=9.0, n_ang=72)",
     "sl_el = body.slice_limb_band(ua, fa, (0.99 if alta_style else 0.97), span_frac=0.10, n_samples=3, max_rad=9.0, n_ang=72)")
repq("sl_ua_l = body.slice_limb_band(ua, fa, 0.78, span_frac=0.12, n_samples=3, max_rad=9.0, n_ang=72)",
     "sl_ua_l = body.slice_limb_band(ua, fa, (0.87 if alta_style else 0.78), span_frac=0.12, n_samples=3, max_rad=9.0, n_ang=72)")
repq("sl_fa_u = body.slice_limb_band(fa, ha, 0.24, span_frac=0.12, n_samples=3, max_rad=9.0, n_ang=72)",
     "sl_fa_u = body.slice_limb_band(fa, ha, (0.13 if alta_style else 0.24), span_frac=0.12, n_samples=3, max_rad=9.0, n_ang=72)")

# cup/strap params: wide oval cap (wider than tall!), close narrow straps
repq("""            el_prof, cup_w_cm=(10.4 if alta_style else 9.0), cup_h_cm=(11.2 if alta_style else 10.4),
            cup_depth_cm=(1.1 if alta_style else 1.7), cup_thick_cm=0.48,
            gap_cm=gap_cm, strap_offsets_cm=((5.4, -5.4) if alta_style else (3.4, -3.4)),
            strap_w_cm=(3.0 if alta_style else 2.6),""",
     """            el_prof, cup_w_cm=(11.4 if alta_style else 9.0), cup_h_cm=(8.8 if alta_style else 10.4),
            cup_depth_cm=(1.5 if alta_style else 1.7), cup_thick_cm=0.48,
            gap_cm=gap_cm, strap_offsets_cm=((3.9, -3.9) if alta_style else (3.4, -3.4)),
            strap_w_cm=(2.8 if alta_style else 2.6),""")
repq("""            sleeve_gap_cm=0.58, sleeve_thick_cm=0.38, sleeve_width_cm=4.0, detail=detail,
            alta_style=alta_style,
        )""",
     """            sleeve_gap_cm=(0.48 if alta_style else 0.58), sleeve_thick_cm=0.38, sleeve_width_cm=(3.6 if alta_style else 4.0), detail=detail,
            alta_style=alta_style,
            alta_cup_wrap_cm=(6.5 if alta_style else 0.0), alta_grommet_spec=('none' if alta_style else '6'),
            alta_sec_dist_cm=(3.1 if alta_style else None), alta_sec_w_cm=(4.6 if alta_style else None),
            alta_sector_halfang=(1.85 if alta_style else 2.0),
            alta_strap_w_upper_cm=(3.4 if alta_style else None), alta_strap_w_lower_cm=(2.8 if alta_style else None),
            alta_gusset_w_cm=(2.0 if alta_style else 2.6),
        )""")

q.write_text(t)
print('builder elbow patch OK')
