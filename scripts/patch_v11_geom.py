"""One-shot: append v11 exact-form item builders to smd_geomlib.py before make_band_material."""
import pathlib

P = pathlib.Path('scripts/smd_geomlib.py')
s = P.read_text()
ANCHOR = "def make_band_material("
assert s.count(ANCHOR) == 1, s.count(ANCHOR)

NEW = '''# =============================================================================
# v11 exact-form items (LC-2 pouch / LC-2 canteen cover / PRC-148 radio / knife stone pocket)
# =============================================================================

def _se_ring(hw, hd, e, nu, z):
    """Superellipse ring points (CCW from +Z) for a rounded-rectangle section."""
    pts = []
    for iu in range(nu):
        a = 2.0 * math.pi * iu / nu
        ca, sa = math.cos(a), math.sin(a)
        x = hw * (1.0 if ca >= 0 else -1.0) * abs(ca) ** (2.0 / e)
        y = hd * (1.0 if sa >= 0 else -1.0) * abs(sa) ** (2.0 / e)
        pts.append([x, y, z])
    return pts


def _se_front_y(x, hw, hd, e):
    """Front (+Y) superellipse surface height at given x."""
    t = max(0.0, 1.0 - abs(x / hw) ** e)
    return hd * t ** (1.0 / e)


def alice_mag_pouch_v11(center, size_wdh, yaw_rad=0.0, tilt_rad=0.0, side_bellows=True):
    """LC-2 magazine pouch exact form (refs: front flap + centre snap-tab/clasp, panel seams).
    Local frame identical to curved_flapped_pouch: +Y front, +Z up, centre origin."""
    center = np.asarray(center, dtype=np.float64)
    W, D, H = size_wdh
    R = rot_z(yaw_rad) @ rot_x(tilt_rad)
    parts = []
    hw0, hd0, e_exp, nu = 0.5 * W, 0.5 * D, 3.2, 28

    def prof(tz):
        # (hw, hd) scale profile: rounded base, mid bulge, slight top taper
        if tz < 0.06:
            sc = 0.76 + 0.24 * (tz / 0.06)
        elif tz < 0.16:
            sc = 0.97 + 0.03 * ((tz - 0.06) / 0.10)
        elif tz < 0.55:
            sc = 1.0 + 0.03 * math.sin(math.pi * (tz - 0.16) / 0.39 * 0.5)
        elif tz < 0.9:
            sc = 1.03 - 0.02 * ((tz - 0.55) / 0.35)
        else:
            sc = 1.01 - 0.04 * ((tz - 0.9) / 0.10)
        return hw0 * sc, hd0 * (0.94 + 0.06 * sc)

    def pillow(x, tz):
        return 0.20 * max(0.0, 1.0 - (x / (hw0 * 1.03)) ** 2) * math.sin(math.pi * min(1.0, 0.12 + 0.8 * tz)) ** 0.7

    rings = []
    for tz in (0.0, 0.05, 0.12, 0.25, 0.45, 0.65, 0.82, 0.93, 1.0):
        z = -0.5 * H + H * tz
        hw, hd = prof(tz)
        pleat_z = math.sin(math.pi * tz) ** 1.5 if side_bellows else 0.0
        ring = []
        for iu in range(nu):
            a = 2.0 * math.pi * iu / nu
            ca, sa = math.cos(a), math.sin(a)
            x = hw * (1.0 if ca >= 0 else -1.0) * abs(ca) ** (2.0 / e_exp)
            y = hd * (1.0 if sa >= 0 else -1.0) * abs(sa) ** (2.0 / e_exp)
            if y > 0:
                y += pillow(x, tz)
            # side bellows pleat: radial inset near +/-X side centres
            d0 = min(abs((a + math.pi) % (2 * math.pi) - math.pi), abs((a - math.pi + math.pi) % (2 * math.pi) - math.pi))
            inset = 1.0 - 0.085 * pleat_z * math.exp(-(d0 / 0.42) ** 2)
            ring.append([x * inset, y, z])
        rings.append(ring)
    P_body, U_body = loft_closed_solid(np.array(rings), cap_start=True, cap_end=True)
    parts.append(('pouch_body', P_body, U_body))

    # Front flap: proud panel (bottom edge at ~10% H) + top wrap over the lid
    tz_f = 0.72
    hw_f, hd_f = prof(tz_f)
    y_front_f = _se_front_y(0.0, hw_f, hd_f, e_exp) + pillow(0.0, tz_f)
    P_fl, U_fl = beveled_box([0.0, y_front_f + 0.10, H * 0.26], [W * 0.96, 0.34, H * 0.52], bevel=0.30, n_corner=3)
    parts.append(('pouch_flap', P_fl, U_fl))
    P_wr, U_wr = beveled_box([0.0, 0.30, 0.5 * H + 0.02], [W * 0.96, D * 0.98 + 0.6, 0.36], bevel=0.30, n_corner=3)
    parts.append(('pouch_flap_wrap', P_wr, U_wr))
    flap_front_y = y_front_f + 0.27

    # Centre snap tab + clasp over the flap bottom edge (LC-2 buckle fastener)
    P_tab, U_tab = beveled_box([0.0, flap_front_y + 0.14, H * 0.10], [2.3, 0.30, 3.6], bevel=0.12, n_corner=2)
    parts.append(('pouch_clasp_tab', P_tab, U_tab))
    P_cl, U_cl = beveled_box([0.0, flap_front_y + 0.34, -0.02 * H], [2.5, 0.42, 1.9], bevel=0.14, n_corner=2)
    parts.append(('pouch_clasp', P_cl, U_cl))
    P_sd, U_sd = disc_part([0.0, flap_front_y + 0.62, H * 0.10], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0], 0.44, 0.30, n=14)
    parts.append(('pouch_snap_disc', P_sd, U_sd))

    # Geometry stitch detail: flap perimeter, two front panel seams, bottom seam row
    _AX = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    si = 0
    for x_ in np.arange(-4.05, 4.06, 1.15):  # flap bottom edge row
        P_d, U_d = micro_box([float(x_), flap_front_y + 0.03, 0.55], [0.62, 0.13, 0.30], _AX)
        parts.append((f'pouch_flap_stitch_b{si}', P_d, U_d)); si += 1
    for sx_ in (-4.32, 4.32):  # flap side columns
        for z_ in np.arange(1.15, 5.4, 1.15):
            P_d, U_d = micro_box([sx_, flap_front_y + 0.03, float(z_)], [0.30, 0.13, 0.62], _AX)
            parts.append((f'pouch_flap_stitch_s{si}', P_d, U_d)); si += 1
    for sx_ in (-0.26 * W, 0.26 * W):  # body front panel seams below flap
        for z_ in np.arange(-5.15, -0.75, 1.15):
            tz_ = (float(z_) + 0.5 * H) / H
            hw_z, hd_z = prof(tz_)
            y_ = _se_front_y(sx_, hw_z, hd_z, e_exp) + pillow(sx_, tz_) + 0.02
            P_d, U_d = micro_box([sx_, y_, float(z_)], [0.30, 0.13, 0.62], _AX)
            parts.append((f'pouch_seam_stitch_{si}', P_d, U_d)); si += 1
    hw_b, hd_b = prof(0.09)  # bottom hem row
    for x_ in np.arange(-3.9, 3.91, 1.15):
        y_ = _se_front_y(float(x_), hw_b, hd_b, e_exp) + pillow(float(x_), 0.09) + 0.02
        P_d, U_d = micro_box([float(x_), y_, -0.5 * H + 1.05], [0.62, 0.13, 0.30], _AX)
        parts.append((f'pouch_hem_stitch_{si}', P_d, U_d)); si += 1

    return [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in parts]


def lc2_canteen_cover_v11(center, yaw_rad=0.0, tilt_rad=0.0, detail=False):
    """LC-2 1-quart canteen cover exact form (refs_belt 01/02/05): lofted cover following the
    canteen, collar + two snap flap ears at the neck, horizontal seam piping, front pocket,
    knurled cap with tether. Local frame/loops identical to tactical_canteen."""
    center = np.asarray(center, dtype=np.float64)
    R = rot_z(yaw_rad) @ rot_x(tilt_rad)
    parts = []
    W, D, H = 13.5, 7.6, 17.5
    e_exp, nu = 2.7, 28

    def cover_ring(z, hw, hd):
        ring = []
        for iu in range(nu):
            a = 2.0 * math.pi * iu / nu
            ca, sa = math.cos(a), math.sin(a)
            x = hw * (1.0 if ca >= 0 else -1.0) * abs(ca) ** (2.0 / e_exp)
            y = hd * (1.0 if sa >= 0 else -1.0) * abs(sa) ** (2.0 / e_exp)
            if y < 0:  # hip-hugging concave back
                y += 0.55 * max(0.0, 1.0 - (x / hw) ** 2) * abs(y) / max(hd, 1e-3)
            ring.append([x, y, z])
        return ring

    # Plastic canteen body underneath (visible at neck/shoulder above the cover collar)
    body_rings = []
    for iz in range(11):
        tz = iz / 10.0
        z = -0.5 * H + H * tz
        if tz < 0.14:
            s_ = math.sin(0.5 * math.pi * tz / 0.14)
            wx, dy = 0.44 * W * (0.55 + 0.45 * s_), 0.48 * D * (0.55 + 0.45 * s_)
        elif tz > 0.82:
            s_ = math.cos(0.5 * math.pi * (tz - 0.82) / 0.18)
            wx, dy = 0.44 * W * (0.35 + 0.65 * s_), 0.48 * D * (0.45 + 0.55 * s_)
        else:
            wx, dy = 0.46 * W, 0.50 * D
        waist = 1.0 - 0.10 * math.sin(math.pi * tz)
        ring = []
        for iu in range(28):
            a = 2.0 * math.pi * iu / 28
            xb, yb = wx * math.cos(a), dy * math.sin(a)
            if yb < 0:
                yb += 0.7 * (1.0 - (xb / max(wx, 1e-3)) ** 2) * abs(yb) / max(dy, 1e-3)
            ring.append([xb * waist, yb, z])
        body_rings.append(ring)
    P_cb0, U_cb0 = loft_closed_solid(np.array(body_rings))
    parts.append(('canteen_body', P_cb0, U_cb0))

    # Fabric cover loft (bottom z=-8.6 to collar z=+5.4), offset outside the body
    cov_prof = [(-8.60, 4.55, 2.45), (-8.05, 5.85, 3.30), (-6.20, 6.45, 3.85), (-2.50, 6.65, 3.98),
                (1.20, 6.60, 3.95), (3.60, 6.05, 3.62), (4.80, 4.85, 3.05), (5.40, 3.55, 2.35)]
    cov_rings = [cover_ring(z_, hw_ * (1.0 - 0.03 * math.sin(math.pi * (z_ + 8.6) / 14.0)), hd_) for z_, hw_, hd_ in cov_prof]
    P_cov, U_cov = loft_closed_solid(np.array(cov_rings), cap_start=True, cap_end=True)
    parts.append(('canteen_cover', P_cov, U_cov))

    # Collar rim piping + horizontal seam piping (LC-2 two-panel construction)
    for pname, (pz, phw, phd, pr_) in {'canteen_collar_pipe': (5.42, 3.55, 2.35, 0.17),
                                       'canteen_seam_pipe': (1.20, 6.60, 3.95, 0.13)}.items():
        path = np.array([[p[0], p[1], pz] for p in cover_ring(pz, phw, phd)[::2]], dtype=np.float64)
        P_pp, U_pp = piping_along_path(path, radius_cm=pr_, closed=True, n_rad=6)
        parts.append((pname, P_pp, U_pp))

    # Neck + knurled screw cap above the collar
    neck_rings = []
    for z_cap, rr in [(5.2, 2.55), (6.6, 2.15), (7.9, 2.30), (8.1, 2.48), (10.9, 2.48), (11.3, 2.15), (11.9, 1.55)]:
        th = np.linspace(0, 2 * math.pi, 18, endpoint=False)
        neck_rings.append(np.column_stack([rr * np.cos(th), 0.3 + rr * np.sin(th), np.full(18, z_cap)]))
    P_cap, U_cap = loft_closed_solid(np.array(neck_rings))
    parts.append(('canteen_cap', P_cap, U_cap))
    if detail:
        for ki_ in range(12):  # cap knurl ribs
            aa_ = 2 * math.pi * ki_ / 12 + 0.2
            rad_k = np.array([math.cos(aa_), math.sin(aa_), 0.0])
            tan_k = np.array([-math.sin(aa_), math.cos(aa_), 0.0])
            P_k, U_k = micro_box([2.52 * math.cos(aa_), 0.30 + 2.52 * math.sin(aa_), 9.55], [0.55, 0.20, 2.2], [tan_k, rad_k, [0.0, 0.0, 1.0]])
            parts.append((f'canteen_cap_knurl_{ki_}', P_k, U_k))
        # Cap retaining tether strap looping down to the cover side
        tether = np.array([[2.45, 0.9, 10.6], [3.6, 2.0, 8.6], [4.35, 2.3, 6.4], [4.55, 2.0, 4.9]], dtype=np.float64)
        P_th2, U_th2 = piping_along_path(tether, radius_cm=0.14, closed=False, n_rad=6)
        parts.append(('canteen_cap_tether', P_th2, U_th2))

    # Two LC-2 flap ears over the collar front with brass snaps (refs 02/05)
    for sgn in (-1.0, 1.0):
        th_yaw = -sgn * 0.42
        Rz = rot_z(th_yaw)
        c_ear = np.array([sgn * 2.85, 2.30, 5.05])
        axes = [Rz @ np.array([1.0, 0.0, 0.0]), Rz @ np.array([0.0, 1.0, 0.0]), Rz @ np.array([0.0, 0.0, 1.0])]
        P_e, U_e = beveled_box([0.0, 0.0, 0.0], [4.5, 0.34, 3.3], bevel=0.50, n_corner=3, rot_R=np.column_stack(axes))
        parts.append((f'canteen_flap_ear_{int(sgn)}', P_e + c_ear[None, None, :], U_e))
        nrm = axes[1]
        c_sn = c_ear + nrm * 0.30 + np.array([0.0, 0.0, -0.5])
        P_sd, U_sd = disc_part(c_sn, nrm, axes[0], 0.52, 0.26, n=16)
        parts.append((f'canteen_snap_ear_{int(sgn)}', P_sd, U_sd))

    # Front pocket with flap + snap (lower front, refs 02)
    y_pk = _se_front_y(0.9, 6.60, 3.95, e_exp) + 0.42
    P_pk, U_pk = beveled_box([0.9, y_pk, -4.6], [6.4, 1.05, 5.6], bevel=0.42, n_corner=3)
    parts.append(('canteen_pocket', P_pk, U_pk))
    P_pf, U_pf = beveled_box([0.9, y_pk + 0.28, -2.15], [6.4, 0.32, 1.9], bevel=0.28, n_corner=3)
    parts.append(('canteen_pocket_flap', P_pf, U_pf))
    P_sd2, U_sd2 = disc_part([0.9, y_pk + 0.52, -2.45], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0], 0.46, 0.26, n=16)
    parts.append(('canteen_snap_pocket', P_sd2, U_sd2))

    # Two closed ellipse belt loops + bridges (identical to tactical_canteen, v10 logic)
    for sx in (-0.26 * W, 0.26 * W):
        lp_c, lp_n = [], []
        for a_l in np.linspace(0, 2 * math.pi, 24, endpoint=False):
            lp_c.append([sx, -4.67 + 0.62 * math.sin(a_l), 5.5 + 2.64 * math.cos(a_l)])
            n_l = np.array([0.0, math.sin(a_l) / 0.62, math.cos(a_l) / 2.64])
            lp_n.append(n_l / np.linalg.norm(n_l))
        lp_c.append(lp_c[0]); lp_n.append(lp_n[0])
        u_x = np.tile([1.0, 0.0, 0.0], (len(lp_c), 1))
        P_lp, U_lp = swept_closed_strap(np.array(lp_c), u_x, np.array(lp_n), width_cm=2.4, thick_cm=0.24, n_sec=8)
        parts.append((f'canteen_belt_loop_{int(np.sign(sx))}', P_lp, U_lp))
        for bz_ in (5.5 + 2.64, 5.5 - 2.64):
            P_b, U_b = beveled_box([sx, -4.28, bz_], [2.4, 0.95, 0.85], bevel=0.10, n_corner=2)
            parts.append((f'canteen_loop_bridge_{int(np.sign(sx))}', P_b, U_b))

    if detail:
        _AX = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
        si_ = 0
        for sx_ in (-4.55, 4.55):  # cover front vertical seams
            for z_ in np.arange(-6.4, 3.6, 1.15):
                y_ = _se_front_y(sx_, 6.60, 3.95, e_exp) + 0.04
                P_d, U_d = micro_box([sx_, y_, float(z_)], [0.30, 0.13, 0.62], _AX)
                parts.append((f'canteen_seam_stitch_{si_}', P_d, U_d)); si_ += 1
        for x_ in np.arange(-4.2, 4.21, 1.15):  # bottom hem row (skip pocket zone front-centre-right)
            if -1.5 < x_ < 3.4:
                continue
            y_ = _se_front_y(float(x_), 6.20, 3.80, e_exp) + 0.04
            P_d, U_d = micro_box([float(x_), y_, -7.55], [0.62, 0.13, 0.30], _AX)
            parts.append((f'canteen_hem_stitch_{si_}', P_d, U_d)); si_ += 1

    return [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in parts]


def prc148_radio_v11(center, yaw_rad=0.0, pitch_rad=0.0, roll_rad=0.0, detail=False):
    """AN/PRC-148 MBITR exact front (refs: speaker slots, LCD, 2x3 oval keys + ALT, faceplate
    screws, top knobs + blade antenna, side PTT). Frame/envelope/loop identical to tactical_radio."""
    center = np.asarray(center, dtype=np.float64)
    R = rot_z(yaw_rad) @ rot_y(roll_rad) @ rot_x(pitch_rad)
    parts = []
    W, D = 6.4, 4.4

    P_body, U_body = beveled_box([0.0, 0.0, 1.2], [W, D, 11.6], bevel=0.50, n_corner=3)
    parts.append(('radio_body', P_body, U_body))
    for sx in (-1.0, 1.0):  # rubber side rails
        P_bp, U_bp = beveled_box([sx * (W * 0.49), 0.0, 1.0], [0.45, D * 0.82, 10.2], bevel=0.16, n_corner=2)
        parts.append((f'radio_bumper_{int(sx)}', P_bp, U_bp))

    # Faceplate + speaker slots + LCD + keys (PRC-148 layout, front +Y)
    P_fp, U_fp = beveled_box([0.0, D * 0.5 + 0.08, 2.4], [5.9, 0.45, 9.2], bevel=0.38, n_corner=3)
    parts.append(('radio_faceplate', P_fp, U_fp))
    fy = D * 0.5 + 0.30
    for k_, zs_ in enumerate((6.35, 6.80, 7.25)):
        if zs_ > 7.0:
            continue
        P_sl, U_sl = beveled_box([0.0, fy, zs_], [4.7, 0.16, 0.30], bevel=0.06, n_corner=1)
        parts.append((f'radio_speaker_slot_{k_}', P_sl, U_sl))
    P_bz, U_bz = beveled_box([0.0, fy + 0.08, 5.05], [4.75, 0.28, 2.35], bevel=0.32, n_corner=3)
    parts.append(('radio_lcd_bezel', P_bz, U_bz))
    P_sc, U_sc = beveled_box([0.0, fy + 0.24, 5.05], [4.15, 0.14, 1.75], bevel=0.10, n_corner=2)
    parts.append(('radio_lcd_screen', P_sc, U_sc))
    bi = 0
    for zr_ in (3.45, 2.45):
        for xc_ in (-1.85, 0.0, 1.85):
            P_kb, U_kb = beveled_box([xc_, fy + 0.18, zr_], [1.55, 0.42, 0.85], bevel=0.34, n_corner=3)
            parts.append((f'radio_button_{bi}', P_kb, U_kb)); bi += 1
    P_alt, U_alt = disc_part([-1.85, fy + 0.18, 1.35], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0], 0.64, 0.36, n=18)
    parts.append(('radio_button_alt', P_alt, U_alt))
    P_np, U_np = beveled_box([1.05, fy + 0.10, 1.35], [3.1, 0.22, 0.85], bevel=0.10, n_corner=2)
    parts.append(('radio_nameplate', P_np, U_np))
    # Six faceplate screws with slots
    for sj_, (scx_, scz_) in enumerate([(-2.55, 6.55), (2.55, 6.55), (-2.55, 2.95), (2.55, 2.95), (-2.55, -1.55), (2.55, -1.55)]):
        P_scr, U_scr = disc_part([scx_, fy + 0.16, scz_], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0], 0.27, 0.16, n=12)
        parts.append((f'radio_screw_{sj_}', P_scr, U_scr))
        P_slot, U_slot = micro_box([scx_, fy + 0.25, scz_], [0.36, 0.08, 0.11], [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
        parts.append((f'radio_screw_slot_{sj_}', P_slot, U_slot))

    # Top deck: antenna collar + blade whip (left), volume + channel knobs (knurled)
    ant_rings = []
    for za_, rr_ in [(7.0, 0.80), (7.5, 0.80), (7.75, 0.62), (8.15, 0.55)]:
        th = np.linspace(0, 2 * math.pi, 16, endpoint=False)
        ant_rings.append(np.column_stack([-2.0 + rr_ * np.cos(th), rr_ * np.sin(th), np.full(16, za_)]))
    P_ac, U_ac = loft_closed_solid(np.array(ant_rings))
    parts.append(('radio_antenna_collar', P_ac, U_ac))
    blade = []
    for i_ in range(9):
        t_ = i_ / 8.0
        zb = 8.1 + 11.3 * t_
        rx_ = 0.40 - 0.27 * t_
        ry_ = 0.19 - 0.13 * t_
        th = np.linspace(0, 2 * math.pi, 14, endpoint=False)
        blade.append(np.column_stack([-2.0 + 0.12 * (t_ ** 1.4) + rx_ * np.cos(th), -0.35 * (t_ ** 1.6) + ry_ * np.sin(th), np.full(14, zb)]))
    P_bl, U_bl = loft_closed_solid(np.array(blade))
    parts.append(('radio_antenna', P_bl, U_bl))
    for kname_, kx_ in (('radio_knob_vol', 0.15), ('radio_knob_chan', 2.15)):
        kr = []
        for zk_, rk_ in [(7.0, 0.98), (7.18, 1.02), (8.25, 1.02), (8.45, 0.88)]:
            th = np.linspace(0, 2 * math.pi, 16, endpoint=False)
            kr.append(np.column_stack([kx_ + rk_ * np.cos(th), rk_ * np.sin(th), np.full(16, zk_)]))
        P_kn, U_kn = loft_closed_solid(np.array(kr))
        parts.append((kname_, P_kn, U_kn))
        if detail:
            for ki_ in range(12):  # knurl ribs
                aa_ = 2 * math.pi * ki_ / 12 + 0.13
                rad_k = np.array([math.cos(aa_), math.sin(aa_), 0.0])
                tan_k = np.array([-math.sin(aa_), math.cos(aa_), 0.0])
                P_k, U_k = micro_box([kx_ + 1.04 * math.cos(aa_), 1.04 * math.sin(aa_), 7.72], [0.34, 0.16, 1.15], [tan_k, rad_k, [0.0, 0.0, 1.0]])
                parts.append((f'{kname_}_knurl_{ki_}', P_k, U_k))
            P_im, U_im = micro_box([kx_, 0.55, 8.48], [0.75, 0.20, 0.10], [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]])
            parts.append((f'{kname_}_indicator', P_im, U_im))

    # Side PTT (+X) with guard rails; accessory connector cap (-X)
    P_pt, U_pt = beveled_box([W * 0.53, 0.25, 4.6], [0.55, 2.0, 3.0], bevel=0.18, n_corner=2)
    parts.append(('radio_ptt_btn', P_pt, U_pt))
    for gz_ in (6.35, 2.85):
        P_gr2, U_gr2 = beveled_box([W * 0.53, 0.25, gz_], [0.50, 2.3, 0.55], bevel=0.14, n_corner=2)
        parts.append((f'radio_ptt_guard_{int(gz_)}', P_gr2, U_gr2))
    P_ap, U_ap = disc_part([-W * 0.53, 0.25, 3.6], [-1.0, 0.0, 0.0], [0.0, 1.0, 0.0], 0.85, 0.32, n=16)
    parts.append(('radio_accessory_cap', P_ap, U_ap))

    # Fabric belt holster sleeve (lower) + flap + closed rear belt loop (v10 coords)
    P_slv, U_slv = beveled_box([0.0, 0.0, -3.0], [W + 0.95, D + 0.95, 6.4], bevel=0.50, n_corner=3)
    parts.append(('radio_holster_sleeve', P_slv, U_slv))
    P_rfl, U_rfl = beveled_box([0.0, 0.5 * (D + 0.95), -1.5], [W * 0.80, 0.42, 2.7], bevel=0.14, n_corner=2)
    parts.append(('radio_holster_flap', P_rfl, U_rfl))
    P_hs, U_hs = disc_part([0.0, 0.5 * (D + 0.95) + 0.28, -1.5], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0], 0.42, 0.28, n=14)
    parts.append(('radio_holster_snap', P_hs, U_hs))
    lp_c, lp_n = [], []
    for a_l in np.linspace(0, 2 * math.pi, 24, endpoint=False):
        lp_c.append([0.0, -3.35 + 0.55 * math.sin(a_l), 0.4 + 2.64 * math.cos(a_l)])
        n_l = np.array([0.0, math.sin(a_l) / 0.55, math.cos(a_l) / 2.64])
        lp_n.append(n_l / np.linalg.norm(n_l))
    lp_c.append(lp_c[0]); lp_n.append(lp_n[0])
    u_x = np.tile([1.0, 0.0, 0.0], (len(lp_c), 1))
    P_lp, U_lp = swept_closed_strap(np.array(lp_c), u_x, np.array(lp_n), width_cm=3.6, thick_cm=0.24, n_sec=8)
    parts.append(('radio_belt_loop', P_lp, U_lp))
    P_bp10, U_bp10 = beveled_box([0.0, -2.95, 0.2], [3.8, 0.55, 5.2], bevel=0.10, n_corner=2)
    parts.append(('radio_loop_backplate', P_bp10, U_bp10))

    if detail:
        _AX = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
        si_ = 0
        for sx_ in (-2.95, 2.95):  # sleeve front stitch columns
            for z_ in np.arange(-5.5, -0.1, 1.15):
                P_d, U_d = micro_box([sx_, 2.72, float(z_)], [0.30, 0.13, 0.62], _AX)
                parts.append((f'radio_sleeve_stitch_{si_}', P_d, U_d)); si_ += 1
        for x_ in np.arange(-2.4, 2.41, 1.2):  # sleeve bottom row
            P_d, U_d = micro_box([float(x_), 2.72, -5.75], [0.62, 0.13, 0.30], _AX)
            parts.append((f'radio_sleeve_stitch_{si_}', P_d, U_d)); si_ += 1
        for ki_ in range(10):  # antenna collar knurl teeth
            aa_ = 2 * math.pi * ki_ / 10 + 0.31
            rad_k = np.array([math.cos(aa_), math.sin(aa_), 0.0])
            tan_k = np.array([-math.sin(aa_), math.cos(aa_), 0.0])
            P_k, U_k = micro_box([-2.0 + 0.82 * math.cos(aa_), 0.82 * math.sin(aa_), 7.25], [0.30, 0.16, 0.5], [tan_k, rad_k, [0.0, 0.0, 1.0]])
            parts.append((f'radio_antenna_knurl_{ki_}', P_k, U_k))

    return [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in parts]


def field_knife_in_sheath_v11(center, yaw_rad=0.0, cant_rad=0.0, lean_rad=0.0, detail=False):
    """v10 knife/sheath + sharpening-stone pocket on the sheath back (US sheath pattern)."""
    parts = field_knife_in_sheath(center, yaw_rad=yaw_rad, cant_rad=cant_rad, lean_rad=lean_rad, detail=detail)
    if not detail:
        return parts
    center = np.asarray(center, dtype=np.float64)
    R = rot_z(yaw_rad) @ rot_y(lean_rad) @ rot_x(cant_rad)
    extra = []
    # Pocket follows the sheath taper (top toward the back face): tilt about X at pocket centre
    tilt = rot_x(-0.10)
    P_pk0, U_pk0 = beveled_box([0.0, 0.0, 0.0], [3.3, 0.55, 6.6], bevel=0.16, n_corner=2)
    c_pk = np.array([0.0, -1.02, -9.3])
    extra.append(('knife_sheath_pocket', P_pk0 @ tilt.T + c_pk[None, None, :], U_pk0))
    P_pf0, U_pf0 = beveled_box([0.0, 0.0, 0.0], [3.3, 0.30, 2.0], bevel=0.12, n_corner=2)
    c_pf = np.array([0.0, -1.34, -6.55])
    extra.append(('knife_pocket_flap', P_pf0 @ tilt.T + c_pf[None, None, :], U_pf0))
    P_sd, U_sd = disc_part([0.0, -1.55, -7.1], [0.0, -1.0, 0.0], [1.0, 0.0, 0.0], 0.40, 0.24, n=14)
    extra.append(('knife_pocket_snap', P_sd, U_sd))
    _AX = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
    si_ = 0
    for sx_ in (-1.32, 1.32):
        for z_ in np.arange(-11.9, -7.2, 1.15):
            # pocket back face y follows its tilt: y ≈ -1.30 - tan(0.10)*(z+9.3)
            y_ = -1.32 - 0.10 * (float(z_) + 9.3)
            P_d, U_d = micro_box([sx_, y_, float(z_)], [0.28, 0.12, 0.58], _AX)
            extra.append((f'knife_pocket_stitch_{si_}', P_d, U_d)); si_ += 1
    parts = parts + [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in extra]
    return parts


'''

s = s.replace(ANCHOR, NEW + ANCHOR, 1)
P.write_text(s)
print('v11 geom functions inserted')
