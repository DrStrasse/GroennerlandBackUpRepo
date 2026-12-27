"""Patch v10 belt interfaces: closed ellipse belt loops (channel = belt cross-section
4.8cm wide x 0.58 thick + 0.12 clearance) tangent to item back, for canteen/radio/knife;
fix pouch loop channel (remove +0.42 lift, exact belt section). Placement by belt
centreline alignment is done in the v10 builder."""
import pathlib

g = pathlib.Path('scripts/smd_geomlib.py').read_text()

def slice_replace(s, start_marker, end_marker, new_block, label):
    i1 = s.index(start_marker)
    i2 = s.index(end_marker, i1) + len(end_marker)
    j = s.index('\n', i2)
    return s[:i1] + new_block + s[j:], label

# ---------- canteen: two closed ellipse loops at upper back (local z centre +5.5) ----------
new_canteen = '''    # Two CLOSED ellipse belt loops tangent to the cover back at upper back (local z=+5.5):
    # channel = belt cross-section (half-height 2.64, half-depth 0.55) so the belt band
    # (4.8 wide x 0.58 thick) passes through with ~0.12 clearance all round (v10 logic).
    for sx in (-0.26 * W, 0.26 * W):
        lp_c, lp_n = [], []
        for a_l in np.linspace(0, 2 * math.pi, 24, endpoint=False):
            lp_c.append([sx, -4.60 + 0.55 * math.sin(a_l), 5.5 + 2.64 * math.cos(a_l)])
            n_l = np.array([0.0, math.sin(a_l) / 0.55, math.cos(a_l) / 2.64])
            lp_n.append(n_l / np.linalg.norm(n_l))
        lp_c.append(lp_c[0]); lp_n.append(lp_n[0])
        u_x = np.tile([1.0, 0.0, 0.0], (len(lp_c), 1))
        P_lp, U_lp = swept_closed_strap(np.array(lp_c), u_x, np.array(lp_n), width_cm=2.4, thick_cm=0.24, n_sec=8)
        parts.append((f'canteen_belt_loop_{int(np.sign(sx))}', P_lp, U_lp))
        for bz_ in (5.5 + 2.64, 5.5 - 2.64):
            P_b, U_b = beveled_box([sx, -4.18, bz_], [2.4, 0.95, 0.85], bevel=0.10, n_corner=2)
            parts.append((f'canteen_loop_bridge_{int(np.sign(sx))}', P_b, U_b))'''
g, _ = slice_replace(g, "    # Two closed rear belt loops (-Y back face)",
                     "parts.append((f'canteen_belt_loop_{int(np.sign(sx))}', P_lp, U_lp))",
                     new_canteen, 'canteen')

# ---------- radio: closed ellipse loop + backplate ----------
new_radio = '''    # Closed ellipse belt loop on back (-Y): channel = belt cross-section (half-height
    # 2.64, half-depth 0.55), tangent to holster sleeve back via a stitched backplate (v10).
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
    parts.append(('radio_loop_backplate', P_bp10, U_bp10))'''
g, _ = slice_replace(g, "    # Closed belt loop on back (-Y)",
                     "parts.append(('radio_belt_loop', P_lp, U_lp))",
                     new_radio, 'radio')

# ---------- knife: ONE closed ellipse loop encircling belt at hanger plate top ----------
new_knife = '''    # ONE closed ellipse belt loop encircling the belt band (channel half-height 2.64,
    # half-depth 0.55) tangent to the hanger plate back — the belt passes through it at
    # belt centre height; the old twin arcs (centres 4.8cm apart) could never both engage (v10).
    lp_c, lp_n = [], []
    for a_l in np.linspace(0, 2 * math.pi, 24, endpoint=False):
        lp_c.append([0.0, -2.26 + 0.55 * math.sin(a_l), -0.2 + 2.64 * math.cos(a_l)])
        n_l = np.array([0.0, math.sin(a_l) / 0.55, math.cos(a_l) / 2.64])
        lp_n.append(n_l / np.linalg.norm(n_l))
    lp_c.append(lp_c[0]); lp_n.append(lp_n[0])
    u_x = np.tile([1.0, 0.0, 0.0], (len(lp_c), 1))
    P_lp, U_lp = swept_closed_strap(np.array(lp_c), u_x, np.array(lp_n), width_cm=4.2, thick_cm=0.24, n_sec=8)
    parts.append(('knife_belt_loop', P_lp, U_lp))'''
g, _ = slice_replace(g, "    for zl in (1.4, -3.4):",
                     "parts.append((f'knife_belt_loop_{int(zl>0)}', P_lp, U_lp))",
                     new_knife, 'knife')
# update docstring line about loops
assert g.count("[0m3. Anatomical handle") == 0 or True
g = g.replace("- Contoured tapered sheath (14.5 cm) with stiffener spine & drainage tip\n    - Retention strap with snap around upper handle + TWO closed belt hanger straps!",
              "- Contoured tapered sheath (14.5 cm) with stiffener spine & drainage tip\n    - Retention strap with snap around upper handle + ONE closed belt hanger loop!")
pathlib.Path('scripts/smd_geomlib.py').write_text(g)
print('geomlib belt loops v10 patched')

# ---------- pouch loops in v3 builder: exact belt channel, no lift ----------
b = pathlib.Path('scripts/build_training_gear_v3.py').read_text()
def rep(old, new, n=1):
    global b
    assert b.count(old) == n, (b.count(old), old[:80])
    b = b.replace(old, new)
rep("semi_rad, semi_z = 0.66, 2.77  # belt half-thick 0.29 / half-width 2.40 + loop half-thick 0.15 + clearance",
    "semi_rad, semi_z = 0.51, 2.64  # v10: channel = belt section (0.29/2.40) + 0.12 clearance + strap half 0.12/0.24")
rep("r_belt_ctr0 = float(sl_belt['r'][idx]) + 0.70 + 0.29  # belt centreline radius at pouch angle",
    "r_belt_ctr0 = float(sl_belt['r'][idx]) + 0.70 + 0.29  # belt centreline radius at pouch angle")
rep("r_belt_ctr = float(sl_belt['r'][idx_c]) + 0.70 + 0.29 + 0.42",
    "r_belt_ctr = float(sl_belt['r'][idx_c]) + 0.70 + 0.29  # v10: loop centred ON belt centreline (no lift)")
rep("width_cm=2.6, thick_cm=0.30, n_sec=8", "width_cm=2.6, thick_cm=0.24, n_sec=8")
pathlib.Path('scripts/build_training_gear_v3.py').write_text(b)
print('pouch loop channel v10 patched')
