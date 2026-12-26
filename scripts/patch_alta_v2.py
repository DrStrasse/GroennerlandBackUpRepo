"""Alta v2 refinements: back-arc straps only, wider foam sectors, no cup tabs/sleeve binding in alta mode."""
import pathlib

p = pathlib.Path('scripts/smd_geomlib.py')
src = p.read_text()

def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f'count {c} != {n} for: {old[:90]!r}'
    src = src.replace(old, new)

# 1 sector arc wider (ends past sides toward back), thinner shell
rep("angs = np.linspace(0.5 * math.pi - 1.45, 0.5 * math.pi + 1.45, 19)",
    "angs = np.linspace(0.5 * math.pi - 2.0, 0.5 * math.pi + 2.0, 25)")
rep("r_ctr = r_base + 0.18 + 0.425  # sector inner face 0.18 above sleeve outer, thick 0.85",
    "r_ctr = r_base + 0.18 + 0.35  # sector inner face 0.18 above sleeve outer, thick 0.70")
rep("width_cm=width_s, thick_cm=0.85, n_sec=10)",
    "width_cm=width_s, thick_cm=0.70, n_sec=10)")

# 2 no sleeve binding hoops in alta (sleeve is just a liner behind the foam body)
rep("""        if detail:
            # Contrasting bound edges on both sleeve rims + a back seam strip (micro-detail v5)""",
    """        if detail and not alta_style:
            # Contrasting bound edges on both sleeve rims + a back seam strip (micro-detail v5)""")

# 3 no v4 cup connector tabs in alta (cap is held by its 6 grommets, real Alta logic)
rep("""    if has_sleeve_up:
        for ti, (un_, vn_) in enumerate(tab_specs):""",
    """    if has_sleeve_up and not alta_style:
        for ti, (un_, vn_) in enumerate(tab_specs):""")

# 4 alta strap = BACK arc only, tab end at -15deg, dive-under end at -165deg
rep("""        th_s = np.linspace(0.0, 2.0 * math.pi, n_s, endpoint=False)
        r_safe = float(np.max(r_l)) + gap_cm + 0.42  # strictly outside entire limb cross-section + strap half-thick!""",
    """        if alta_style:
            th_s = np.linspace(-0.26, -2.88, 25)  # back arc: NO front segment (real Alta strap path!)
        else:
            th_s = np.linspace(0.0, 2.0 * math.pi, n_s, endpoint=False)
        r_safe = float(np.max(r_l)) + gap_cm + 0.42  # strictly outside entire limb cross-section + strap half-thick!""")
rep("""        ctrs.append(ctrs[0]); ups.append(u_l); rads.append(rads[0])
        P_st, U_st = swept_closed_strap(np.array(ctrs), np.array(ups), np.array(rads),""",
    """        if not alta_style:
            ctrs.append(ctrs[0]); ups.append(u_l); rads.append(rads[0])
        P_st, U_st = swept_closed_strap(np.array(ctrs), np.array(ups), np.array(rads),""")
rep("width_cm=strap_w_cm, thick_cm=0.42, n_sec=10)",
    "width_cm=((4.2 if s_idx == 0 else 3.2) if alta_style else strap_w_cm), thick_cm=0.42, n_sec=10)")

# 5 buckle angle/box: alta tab sits directly on strap end, no buckle box
rep("        b_ang = 0.22 if s_idx == 0 else -0.22",
    "        b_ang = -0.26 if alta_style else (0.22 if s_idx == 0 else -0.22)")
rep("""        b_rad = r_b_here + 0.21 + 0.275 - 0.12  # strap half-thick + buckle half-thick - embed
        b_pos = c_l + b_rad * b_dir
        R_bk = np.column_stack([u_l, b_dir, np.cross(u_l, b_dir)])
        P_bk2, U_bk2 = beveled_box([0.0, 0.0, 0.0], [strap_w_cm + 0.45, 0.55, 2.1], bevel=0.14, rot_R=R_bk, n_corner=2)
        P_bk2 = P_bk2 + b_pos[None, None, :]
        parts.append((f'pad_strap_buckle_{"upper" if s_idx==0 else "lower"}', P_bk2, U_bk2, b_target))""",
    """        if alta_style:
            b_pos = c_l + (r_b_here + 0.21 + 0.02) * b_dir  # triangle tab sits ON strap outer at its end
        else:
            b_rad = r_b_here + 0.21 + 0.275 - 0.12  # strap half-thick + buckle half-thick - embed
            b_pos = c_l + b_rad * b_dir
            R_bk = np.column_stack([u_l, b_dir, np.cross(u_l, b_dir)])
            P_bk2, U_bk2 = beveled_box([0.0, 0.0, 0.0], [strap_w_cm + 0.45, 0.55, 2.1], bevel=0.14, rot_R=R_bk, n_corner=2)
            P_bk2 = P_bk2 + b_pos[None, None, :]
            parts.append((f'pad_strap_buckle_{"upper" if s_idx==0 else "lower"}', P_bk2, U_bk2, b_target))""")

# 6 tab: apex TOWARD joint (u points distal: upper strap apex +u), sized to strap, seated on strap
rep("            _sgn = -1.0 if s_idx == 0 else 1.0",
    "            _sgn = 1.0 if s_idx == 0 else -1.0  # apex toward joint (u_l points distal)")
rep("""            _tab_c = b_pos + b_dir * 0.34
            _tri = np.array([[-1.55, -1.15 * _sgn], [1.55, -1.15 * _sgn], [0.0, 1.40 * _sgn]])""",
    """            _tab_c = b_pos + b_dir * 0.02
            _sw = 4.2 if s_idx == 0 else 3.2
            _tri = np.array([[-0.40 * _sw, -0.30 * _sw * _sgn], [0.40 * _sw, -0.30 * _sw * _sgn], [0.0, 0.36 * _sw * _sgn]])""")
rep("disc_part(_tab_c + u_l * (0.75 * _sgn) + b_dir * 0.40, b_dir, u_l, 0.52, 0.24, n=18)",
    "disc_part(_tab_c + u_l * (0.20 * _sw * _sgn) + b_dir * 0.40, b_dir, u_l, 0.52, 0.24, n=18)")

# 7 no v5 buckle pin bar in alta (tab+post is the fastener)
rep("""        if detail:
            P_pb, U_pb = micro_box(b_pos + b_dir * 0.36,""",
    """        if detail and not alta_style:
            P_pb, U_pb = micro_box(b_pos + b_dir * 0.36,""")

p.write_text(src)
print('alta v2 patch OK')

q = pathlib.Path('scripts/build_training_gear_v3.py')
t = q.read_text()
old = "cup_w_cm=(10.8 if alta_style else 9.0), cup_h_cm=(11.8 if alta_style else 10.4)"
assert t.count(old) == 1
q.write_text(t.replace(old, "cup_w_cm=(10.4 if alta_style else 9.0), cup_h_cm=(11.2 if alta_style else 10.4)"))
print('elbow cap size OK')
