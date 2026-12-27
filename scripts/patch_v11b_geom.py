"""v11b fixes: pouch flap proudness/wrap, canteen cover follows body profile to collar,
flap ears on the front shoulder, longer loop bridges, radio slot/LCD spacing."""
import pathlib, re

P = pathlib.Path('scripts/smd_geomlib.py')
s = P.read_text()

def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80])
    s = s.replace(old, new)

# ---- pouch: pillow, flap proud, wrap slimmer ----
rep("return 0.20 * max(0.0, 1.0 - (x / (hw0 * 1.03)) ** 2)",
    "return 0.26 * max(0.0, 1.0 - (x / (hw0 * 1.03)) ** 2)")
rep("P_fl, U_fl = beveled_box([0.0, y_front_f + 0.10, H * 0.26], [W * 0.96, 0.34, H * 0.52], bevel=0.30, n_corner=3)",
    "P_fl, U_fl = beveled_box([0.0, y_front_f + 0.28, H * 0.24], [W * 0.96, 0.34, H * 0.50], bevel=0.30, n_corner=3)")
rep("P_wr, U_wr = beveled_box([0.0, 0.30, 0.5 * H + 0.02], [W * 0.96, D * 0.98 + 0.6, 0.36], bevel=0.30, n_corner=3)",
    "P_wr, U_wr = beveled_box([0.0, -0.05, 0.5 * H + 0.05], [W * 0.96, D * 0.94 + 0.3, 0.36], bevel=0.30, n_corner=3)")
rep("flap_front_y = y_front_f + 0.27", "flap_front_y = y_front_f + 0.45")

# ---- radio: 3 speaker rows, LCD down a touch ----
rep("""    for k_, zs_ in enumerate((6.35, 6.80, 7.25)):
        if zs_ > 7.0:
            continue""",
    """    for k_, zs_ in enumerate((6.25, 6.55, 6.85)):""")
rep("P_bz, U_bz = beveled_box([0.0, fy + 0.08, 5.05], [4.75, 0.28, 2.35], bevel=0.32, n_corner=3)",
    "P_bz, U_bz = beveled_box([0.0, fy + 0.08, 4.85], [4.75, 0.28, 2.35], bevel=0.32, n_corner=3)")
rep("P_sc, U_sc = beveled_box([0.0, fy + 0.24, 5.05], [4.15, 0.14, 1.75], bevel=0.10, n_corner=2)",
    "P_sc, U_sc = beveled_box([0.0, fy + 0.24, 4.85], [4.15, 0.14, 1.75], bevel=0.10, n_corner=2)")

# ---- canteen: replace whole lc2 function ----
pat = re.compile(r"def lc2_canteen_cover_v11\(.*?\n\n\ndef prc148_radio_v11", re.DOTALL)
assert len(pat.findall(s)) == 1

NEW_FN = '''def lc2_canteen_cover_v11(center, yaw_rad=0.0, tilt_rad=0.0, detail=False):
    """LC-2 1-quart canteen cover exact form (refs_belt 01/02/05): lofted cover following the
    canteen profile up to a collar below the neck, two snap flap ears on the front shoulder,
    horizontal seam piping, front pocket, knurled cap with tether. Local frame/loops identical
    to tactical_canteen (loop centres (+/-3.51, -4.67, 5.5) on the belt centreline)."""
    center = np.asarray(center, dtype=np.float64)
    R = rot_z(yaw_rad) @ rot_x(tilt_rad)
    parts = []
    W, D, H = 13.5, 7.6, 17.5
    e_exp, nu = 2.7, 28

    def body_wh(z):
        """Plastic canteen body half-width/half-depth at local z (tactical_canteen profile)."""
        tz = min(1.0, max(0.0, (z + 0.5 * H) / H))
        if tz < 0.14:
            s_ = math.sin(0.5 * math.pi * tz / 0.14)
            return 0.44 * W * (0.55 + 0.45 * s_), 0.48 * D * (0.55 + 0.45 * s_)
        if tz > 0.82:
            s_ = math.cos(0.5 * math.pi * (tz - 0.82) / 0.18)
            return 0.44 * W * (0.35 + 0.65 * s_), 0.48 * D * (0.45 + 0.55 * s_)
        return 0.46 * W, 0.50 * D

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

    def cover_wh(z):
        wx, dy = body_wh(z)
        tz = min(1.0, max(0.0, (z + 0.5 * H) / H))
        return (wx + 0.24) * (1.0 - 0.04 * math.sin(math.pi * tz)), dy + 0.24

    # Plastic canteen body underneath (visible at neck above the cover collar)
    body_rings = []
    for iz in range(11):
        tz = iz / 10.0
        z = -0.5 * H + H * tz
        wx, dy = body_wh(z)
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

    # Fabric cover loft following the body profile, collar rim at z=+7.6 (below the neck)
    cov_rings = []
    for z_ in (-8.55, -8.05, -6.6, -4.2, -1.5, 1.2, 3.6, 5.4, 6.6, 7.3, 7.6):
        hw_, hd_ = cover_wh(z_)
        cov_rings.append(cover_ring(z_, hw_, hd_))
    P_cov, U_cov = loft_closed_solid(np.array(cov_rings), cap_start=True, cap_end=True)
    parts.append(('canteen_cover', P_cov, U_cov))

    # Collar rim piping + horizontal seam piping (LC-2 two-panel construction)
    for pname, pz_, pr_ in (('canteen_collar_pipe', 7.58, 0.17), ('canteen_seam_pipe', 1.20, 0.13)):
        hw_, hd_ = cover_wh(pz_)
        path = np.array(cover_ring(pz_, hw_, hd_)[::2], dtype=np.float64)
        P_pp, U_pp = piping_along_path(path, radius_cm=pr_, closed=True, n_rad=6)
        parts.append((pname, P_pp, U_pp))

    # Neck + knurled screw cap above the collar
    neck_rings = []
    for z_cap, rr in [(6.8, 2.60), (7.9, 2.30), (8.1, 2.48), (10.9, 2.48), (11.3, 2.15), (11.9, 1.55)]:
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
        tether = np.array([[2.45, 0.9, 10.6], [3.6, 2.0, 8.6], [4.35, 2.3, 6.6], [4.55, 2.1, 5.2]], dtype=np.float64)
        P_th2, U_th2 = piping_along_path(tether, radius_cm=0.14, closed=False, n_rad=6)
        parts.append(('canteen_cap_tether', P_th2, U_th2))

    # Two LC-2 flap ears lying on the front shoulder over the collar, brass snaps (refs 02/05)
    for sgn in (-1.0, 1.0):
        Re_ = rot_z(-sgn * 0.42) @ rot_x(0.30)
        axes = [Re_ @ np.array([1.0, 0.0, 0.0]), Re_ @ np.array([0.0, 1.0, 0.0]), Re_ @ np.array([0.0, 0.0, 1.0])]
        c_ear = np.array([sgn * 2.70, 3.55, 5.15])
        P_e, U_e = beveled_box([0.0, 0.0, 0.0], [4.5, 0.34, 3.4], bevel=0.50, n_corner=3, rot_R=np.column_stack(axes))
        parts.append((f'canteen_flap_ear_{int(sgn)}', P_e + c_ear[None, None, :], U_e))
        c_sn = c_ear + Re_ @ np.array([0.0, 0.30, -1.20])
        P_sd, U_sd = disc_part(c_sn, axes[1], axes[0], 0.52, 0.26, n=16)
        parts.append((f'canteen_snap_ear_{int(sgn)}', P_sd, U_sd))

    # Front pocket with flap + snap (lower front, refs 02)
    y_pk = _se_front_y(0.9, *cover_wh(-4.2), e_exp) + 0.42
    P_pk, U_pk = beveled_box([0.9, y_pk, -4.6], [6.4, 1.05, 5.6], bevel=0.42, n_corner=3)
    parts.append(('canteen_pocket', P_pk, U_pk))
    P_pf, U_pf = beveled_box([0.9, y_pk + 0.30, -2.15], [6.4, 0.32, 1.9], bevel=0.28, n_corner=3)
    parts.append(('canteen_pocket_flap', P_pf, U_pf))
    P_sd2, U_sd2 = disc_part([0.9, y_pk + 0.54, -2.45], [0.0, 1.0, 0.0], [1.0, 0.0, 0.0], 0.46, 0.26, n=16)
    parts.append(('canteen_snap_pocket', P_sd2, U_sd2))

    # Two closed ellipse belt loops + bridges (identical centres to tactical_canteen, v10 logic;
    # bridges lengthened in Y/Z to reach the cover back up to its collar)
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
            P_b, U_b = beveled_box([sx, -3.95, bz_], [2.4, 1.70, 1.25], bevel=0.10, n_corner=2)
            parts.append((f'canteen_loop_bridge_{int(np.sign(sx))}', P_b, U_b))

    if detail:
        _AX = [[1.0, 0.0, 0.0], [0.0, 1.0, 0.0], [0.0, 0.0, 1.0]]
        si_ = 0
        for sx_ in (-4.55, 4.55):  # cover front vertical seams
            for z_ in np.arange(-6.4, 4.6, 1.15):
                hw_, hd_ = cover_wh(float(z_))
                y_ = _se_front_y(sx_, hw_, hd_, e_exp) + 0.04
                P_d, U_d = micro_box([sx_, y_, float(z_)], [0.30, 0.13, 0.62], _AX)
                parts.append((f'canteen_seam_stitch_{si_}', P_d, U_d)); si_ += 1
        hw_h, hd_h = cover_wh(-7.55)
        for x_ in np.arange(-4.2, 4.21, 1.15):  # bottom hem row (skip pocket zone)
            if -1.5 < x_ < 3.4:
                continue
            y_ = _se_front_y(float(x_), hw_h, hd_h, e_exp) + 0.04
            P_d, U_d = micro_box([float(x_), y_, -7.55], [0.62, 0.13, 0.30], _AX)
            parts.append((f'canteen_hem_stitch_{si_}', P_d, U_d)); si_ += 1

    return [(sn, P @ R.T + center[None, None, :], U) for sn, P, U in parts]


def prc148_radio_v11'''

s = pat.sub(NEW_FN, s, count=1)
P.write_text(s)
print('v11b geom fixes applied')

# ---- study azimuths + builder-accurate canteen placement + pinpoint diag ----
q = pathlib.Path('scripts/study_v11.py'); t = q.read_text()
def repq(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:80])
    t = t.replace(old, new)
repq("('LC-2 pouch', [(arrs['pouch'], 0, 8, 'front'), (arrs['pouch'], 38, 10, '3/4'), (arrs['pouch'], 90, 6, 'side')])",
     "('LC-2 pouch', [(arrs['pouch'], 180, 8, 'FRONT (+Y)'), (arrs['pouch'], 135, 10, '3/4'), (arrs['pouch'], 90, 6, 'side +X'), (arrs['pouch'], 0, 8, 'back')])")
repq("('LC-2 canteen cover', [(arrs['canteen'], 0, 8, 'front'), (arrs['canteen'], 38, 10, '3/4'), (arrs['canteen'], 180, 8, 'back')])",
     "('LC-2 canteen cover', [(arrs['canteen'], 180, 8, 'FRONT (+Y)'), (arrs['canteen'], 135, 10, '3/4'), (arrs['canteen'], 0, 8, 'back: loops')])")
repq("('PRC-148 radio', [(arrs['radio'], 0, 8, 'front'), (arrs['radio'], 38, 10, '3/4'), (arrs['radio'], -90, 6, 'side PTT')])",
     "('PRC-148 radio', [(arrs['radio'], 180, 8, 'FRONT (+Y)'), (arrs['radio'], 135, 10, '3/4'), (arrs['radio'], 90, 6, 'side +X PTT'), (arrs['radio'], 0, 8, 'back')])")
repq("('Knife + stone pocket', [(arrs['knife'], 0, 8, 'front'), (arrs['knife'], 90, 6, 'side'), (arrs['knife'], 180, 8, 'back: pocket')])",
     "('Knife + stone pocket', [(arrs['knife'], 180, 8, 'FRONT (+Y)'), (arrs['knife'], 90, 6, 'side'), (arrs['knife'], 0, 8, 'BACK: pocket')])")
repq("can_p, can_clr = place_loop(126.0, lambda c, yw: G.lc2_canteen_cover_v11(c, yaw_rad=yw, tilt_rad=0.06, detail=True), (0, -4.67, 5.5))",
     """# canteen placement mirrors builder _place_canteen (chord yaw, tilt in centre calc, shifts)
def place_canteen_study():
    ang_c = math.radians(126.0)
    idx_c = int(round((ang_c % (2 * math.pi)) / (2 * math.pi) * len(sl['r']))) % len(sl['r'])
    Rb_c = float(sl['r'][idx_c]) + 1.17
    dth = math.atan2(3.51, Rb_c)
    Bp, _a1 = belt_pt(126.0 + math.degrees(dth)); Bm, _a2 = belt_pt(126.0 - math.degrees(dth))
    chord = Bp - Bm
    Xdir = -chord / np.linalg.norm(chord)
    yaw = math.atan2(Xdir[1], Xdir[0])
    Rf = G.rot_z(yaw) @ G.rot_x(0.06)
    c = 0.5 * (Bp + Bm) - Rf @ np.array([0.0, -4.67, 5.5])
    a_c = math.radians(126.0)
    u_r = np.array([math.cos(a_c), math.sin(a_c), 0.0])
    parts = G.lc2_canteen_cover_v11(c, yaw_rad=yaw, tilt_rad=0.06, detail=True)
    clr = body.signed_clearance_cm(np.concatenate([np.asarray(P).reshape(-1, 3) for _, P, _ in parts]), region='torso').min()
    steps = 0
    while clr < 0.30 and steps < 3:
        c = c + u_r * 0.12
        parts = G.lc2_canteen_cover_v11(c, yaw_rad=yaw, tilt_rad=0.06, detail=True)
        clr = body.signed_clearance_cm(np.concatenate([np.asarray(P).reshape(-1, 3) for _, P, _ in parts]), region='torso').min()
        steps += 1
    print(f'canteen study placement: clr={clr:+.3f} shifts={steps}')
    return parts, float(clr)
can_p, can_clr = place_canteen_study()""")
q.write_text(t)
print('study updated')
