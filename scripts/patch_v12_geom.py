"""v12 geom additions: canteen drain grommet + pocket stitches, pouch side stitches + bottom
piping, radio rear battery seam/latch/screws + antenna ferrules, knife pocket-flap + throat
stitches, belt eyelet punched holes."""
import pathlib

P = pathlib.Path('scripts/smd_geomlib.py'); s = P.read_text()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80])
    s = s.replace(old, new)

# ---- pouch: bottom piping (insert before flap section) ----
rep("    # Front flap: proud panel (bottom edge at ~10% H) + top wrap over the lid",
"""    # Bottom edge piping ring following the lowest body section
    tz_b = 0.045
    hw_b2, hd_b2 = prof(tz_b)
    z_b = -0.5 * H + H * tz_b
    path_b = []
    for iu in range(24):
        a_ = 2.0 * math.pi * iu / 24
        ca_, sa_ = math.cos(a_), math.sin(a_)
        xb_ = hw_b2 * 1.015 * (1.0 if ca_ >= 0 else -1.0) * abs(ca_) ** (2.0 / e_exp)
        yb_ = hd_b2 * 1.015 * (1.0 if sa_ >= 0 else -1.0) * abs(sa_) ** (2.0 / e_exp)
        if yb_ > 0:
            yb_ += pillow(xb_, tz_b)
        path_b.append([xb_, yb_, z_b])
    P_bp, U_bp = piping_along_path(np.array(path_b, dtype=np.float64), radius_cm=0.12, closed=True, n_rad=6)
    parts.append(('pouch_bottom_piping', P_bp, U_bp))

    # Front flap: proud panel (bottom edge at ~10% H) + top wrap over the lid""")

# ---- pouch: side stitch columns (insert before alice return) ----
rep("""        parts.append((f'pouch_hem_stitch_{si}', P_d, U_d)); si += 1

    return [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in parts]""",
"""        parts.append((f'pouch_hem_stitch_{si}', P_d, U_d)); si += 1
    for sgn_x in (-1.0, 1.0):  # side-face stitch columns following the bellows pleat
        for z_ in np.arange(-4.4, 4.41, 1.15):
            tz_ = (float(z_) + 0.5 * H) / H
            hw_z, hd_z = prof(tz_)
            pleat_z = math.sin(math.pi * tz_) ** 1.5 if side_bellows else 0.0
            x_ = sgn_x * (hw_z * (1.0 - 0.085 * pleat_z) - 0.04)
            P_d, U_d = micro_box([x_, 0.0, float(z_)], [0.12, 0.30, 0.62], _AX)
            parts.append((f'pouch_side_stitch_{si}', P_d, U_d)); si += 1

    return [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in parts]""")

# ---- canteen: drain grommet + pocket flap stitches (detail block end) ----
rep("""            parts.append((f'canteen_hem_stitch_{si_}', P_d, U_d)); si_ += 1

    return [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in parts]""",
"""            parts.append((f'canteen_hem_stitch_{si_}', P_d, U_d)); si_ += 1
        for x_ in np.arange(-1.9, 3.71, 1.15):  # pocket flap stitch row
            P_d, U_d = micro_box([float(x_), y_pk + 0.50, -1.78], [0.62, 0.13, 0.30], _AX)
            parts.append((f'canteen_pocket_stitch_{si_}', P_d, U_d)); si_ += 1
        # Drain grommet at the cover bottom centre
        P_gr, U_gr = disc_part([0.0, 0.0, -8.62], [0.0, 0.0, -1.0], [1.0, 0.0, 0.0], 0.46, 0.18, n=16)
        parts.append(('canteen_drain_grommet', P_gr, U_gr))

    return [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in parts]""")

# ---- radio: antenna ferrules (after blade) ----
rep("    parts.append(('radio_antenna', P_bl, U_bl))",
"""    parts.append(('radio_antenna', P_bl, U_bl))
    for fi_, zb_ in enumerate((12.6, 16.4)):  # blade ferrule rings
        t_ = (zb_ - 8.1) / 11.3
        fr = []
        for zz_ in (zb_ - 0.55, zb_ + 0.55):
            rx_ = 0.40 - 0.27 * t_ + 0.05
            ry_ = 0.19 - 0.13 * t_ + 0.05
            th = np.linspace(0, 2 * math.pi, 14, endpoint=False)
            fr.append(np.column_stack([-2.0 + 0.12 * (t_ ** 1.4) + rx_ * np.cos(th), -0.35 * (t_ ** 1.6) + ry_ * np.sin(th), np.full(14, zz_)]))
        P_fr, U_fr = loft_closed_solid(np.array(fr))
        parts.append((f'radio_antenna_ferrule_{fi_}', P_fr, U_fr))""")

# ---- radio: rear battery seam/latch/screws (before sleeve section) ----
rep("    # Fabric belt holster sleeve (lower) + flap + closed rear belt loop (v10 coords)",
"""    # Rear battery seam + latch + screws (upper back face, above the loop backplate)
    P_bs, U_bs = beveled_box([0.0, -D * 0.5 - 0.04, 4.35], [5.6, 0.16, 0.26], bevel=0.06, n_corner=1)
    parts.append(('radio_battery_seam', P_bs, U_bs))
    P_bl2, U_bl2 = beveled_box([0.0, -D * 0.5 - 0.16, 5.55], [2.3, 0.42, 1.15], bevel=0.12, n_corner=2)
    parts.append(('radio_battery_latch', P_bl2, U_bl2))
    for sj_, scx_ in enumerate((-2.45, 2.45)):
        P_scr2, U_scr2 = disc_part([scx_, -D * 0.5 - 0.10, 6.35], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0], 0.27, 0.16, n=12)
        parts.append((f'radio_screw_back_{sj_}', P_scr2, U_scr2))

    # Fabric belt holster sleeve (lower) + flap + closed rear belt loop (v10 coords)""")

# ---- knife wrapper: pocket flap stitches + throat stitch row ----
rep("""    parts = parts + [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in extra]""",
"""    for x_ in np.arange(-1.15, 1.16, 0.77):  # pocket flap stitch row
        P_d, U_d = micro_box([float(x_), -1.56, -7.15], [0.5, 0.12, 0.26], _AX)
        extra.append((f'knife_pocket_stitch_f{si_}', P_d, U_d)); si_ += 1
    for x_ in np.arange(-2.1, 2.11, 0.85):  # throat collar stitch row (front)
        P_d, U_d = micro_box([float(x_), 1.34, 0.45], [0.55, 0.12, 0.28], _AX)
        extra.append((f'knife_throat_stitch_{si_}', P_d, U_d)); si_ += 1
    parts = parts + [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in extra]""")

P.write_text(s)
print('geomlib v12 additions OK')

# ---- belt eyelet punched holes (v3 builder) ----
Q = pathlib.Path('scripts/build_training_gear_v3.py'); t = Q.read_text()
old = """        b_steel.add_solid(P_e, U_e, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_eyelet_{k_e}')"""
assert t.count(old) == 1
new = """        b_steel.add_solid(P_e, U_e, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_eyelet_{k_e}')
        # dark punched hole centred on the eyelet outer face (v12)
        P_h, U_h = G.disc_part(p_e + u_r * 0.13, u_r, np.array([-math.sin(a_e), math.cos(a_e), 0.0]), 0.17, 0.07, n=12)
        b_leather.add_solid(P_h, U_h, bone='ValveBiped.Bip01_Pelvis', sub_name=f'belt_eyelet_hole_{k_e}')"""
t = t.replace(old, new)
Q.write_text(t)
print('belt eyelet holes OK')
