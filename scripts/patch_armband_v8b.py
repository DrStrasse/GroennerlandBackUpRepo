"""v8 armband fixes: fixed-centre band envelope, finer hem dashes, bigger cross, sharper peak,
symbol vertical offset, panel-stroke coplanarity (nm) fix."""
import pathlib

p = pathlib.Path('scripts/smd_geomlib.py')
src = p.read_text()

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

# fixed-centre envelope helper before cloth_armband_parts
anchor = "def cloth_armband_parts(arm_profile,"
assert src.count(anchor) == 1
helper = '''def band_profile_fixed(body, p0, p1, t_center, span_frac=0.3, n_samples=5, n_ang=72, max_rad=9.0):
    """Limb envelope with radii measured from ONE fixed centre (centre slice).

    slice_limb_band measures each slice's radius about that slice's own centre, which
    under-covers the surface when the limb centre drifts along the bone (brassard clips
    at clr~0 even at gap 0.9). Here every sample contour is re-measured about the fixed
    centre c, so r(theta) truly bounds the limb inside the band volume.
    """
    p0a, p1a = np.asarray(p0, dtype=np.float64), np.asarray(p1, dtype=np.float64)
    u = p1a - p0a; u /= np.linalg.norm(u)
    sl_c = body.slice_limb(p0a, p1a, t_center, n_ang=n_ang, max_rad=max_rad)
    c = np.asarray(sl_c['ctr'], dtype=np.float64)
    f = np.asarray(sl_c['fwd_axis'], dtype=np.float64); f = f - np.dot(f, u) * u; f /= np.linalg.norm(f)
    s = np.cross(u, f); s /= np.linalg.norm(s)
    th = np.linspace(0.0, 2.0 * math.pi, n_ang, endpoint=False)
    r_max = np.zeros(n_ang)
    for t in np.linspace(max(0.05, t_center - 0.5 * span_frac), min(0.98, t_center + 0.5 * span_frac), n_samples):
        sl = body.slice_limb(p0a, p1a, float(t), ctr_init=c, n_ang=n_ang, max_rad=max_rad)
        rel = np.asarray(sl['pts3d'], dtype=np.float64) - c[None, :]
        rel_p = rel - (rel @ u)[:, None] * u[None, :]
        ang = np.arctan2(rel_p @ f, rel_p @ s) % (2.0 * math.pi)
        rad = np.linalg.norm(rel_p, axis=1)
        ang_ext = np.concatenate([ang - 2 * math.pi, ang, ang + 2 * math.pi])
        rad_ext = np.concatenate([rad, rad, rad])
        order = np.argsort(ang_ext)
        r_t = np.interp(th, ang_ext[order], rad_ext[order])
        r_max = np.maximum(r_max, r_t)
    # rolling-max +-1 for raycast jitter safety
    r_s = r_max.copy()
    for _sh in (-1, 1):
        r_s = np.maximum(r_s, np.roll(r_max, _sh))
    pts3d = c[None, :] + r_s[:, None] * (np.cos(th)[:, None] * s[None, :] + np.sin(th)[:, None] * f[None, :])
    return {'ctr': c, 'u_axis': u, 'fwd_axis': f, 'side_axis': s, 'r': r_s, 'thetas': th, 'pts3d': pts3d}


'''
src = src.replace(anchor, helper + anchor)

# sharper peak span
rep("peak_cm * np.clip(1.0 - np.abs([angdiff(t, theta_out) for t in th]) / 1.15, 0.0, 1.0)",
    "peak_cm * np.clip(1.0 - np.abs([angdiff(t, theta_out) for t in th]) / 0.85, 0.0, 1.0)")
# finer hem dashes
rep("P_d, U_d = micro_box(ctr_d, [0.55, 0.10, 0.16], [tang(t_), radial(t_), u])",
    "P_d, U_d = micro_box(ctr_d, [0.38, 0.07, 0.09], [tang(t_), radial(t_), u])")
# symbol vertical offset param
rep("symbol_mat='applique_white', symbol2_mat=None, symbol_scale=1.0,",
    "symbol_mat='applique_white', symbol2_mat=None, symbol_scale=1.0, symbol_yoff=0.0,")
rep("return theta_out + right_sign * lx / r_mid, -ly * symbol_scale",
    "return theta_out + right_sign * lx / r_mid, -(ly + symbol_yoff) * symbol_scale")
# coplanarity: embed applique 0.03 into cloth (no coincident faces)
rep("add_strokes(mp_strokes(), 0.80, symbol_mat, ro_base + 0.08, 'applique_mp')\n    elif symbol == 'cross':",
    "add_strokes(mp_strokes(), 0.80, symbol_mat, ro_base + 0.05, 'applique_mp')\n    elif symbol == 'cross':")
rep("add_strokes([((0, -2.3), (0, 2.3)), ((-2.3, 0), (2.3, 0))], 1.15, symbol_mat, ro_base + 0.08, 'applique_cross')",
    "add_strokes([((0, -3.0), (0, 3.0)), ((-3.0, 0), (3.0, 0))], 1.50, symbol_mat, ro_base + 0.05, 'applique_cross')")
rep("add_strokes(segs_d, 0.45, symbol_mat, ro_base + 0.08, 'applique_diamond')",
    "add_strokes(segs_d, 0.45, symbol_mat, ro_base + 0.05, 'applique_diamond')")
rep("P_dc, U_dc = disc_part(surfP(theta_out, 0.0, ro_base + 0.10), radial(theta_out), u, 0.62 * symbol_scale, 0.18, n=18)",
    "P_dc, U_dc = disc_part(surfP(theta_out, -symbol_yoff * symbol_scale, ro_base + 0.07), radial(theta_out), u, 0.62 * symbol_scale, 0.18, n=18)")
rep("add_strokes([((-1.9, -2.7), (1.9, -2.7))], 0.55, symbol2_mat, ro_base + 0.08, 'applique_bar')",
    "add_strokes([((-1.9, -2.7), (1.9, -2.7))], 0.55, symbol2_mat, ro_base + 0.05, 'applique_bar')")
rep("add_strokes(mp_strokes(), 0.80, symbol_mat, ro_base + 0.24, 'applique_mp')",
    "add_strokes(mp_strokes(), 0.80, symbol_mat, ro_base + 0.20, 'applique_mp')")

p.write_text(src)
print('armband v8b patch OK')

q = pathlib.Path('scripts/study_armbands_v8.py')
t = q.read_text()
def repq(old, new, n=1):
    global t
    assert t.count(old) == n, (t.count(old), old[:90])
    t = t.replace(old, new)
repq("('C_usmc_peak', dict(width_cm=8.6, peak_cm=3.4, band_mat='armband_red', hem_mat='applique_white',\n                        symbol='diamond', symbol_mat='applique_white', symbol2_mat='armband_gold', closure='velcro')),",
     "('C_usmc_peak', dict(width_cm=8.6, peak_cm=4.2, band_mat='armband_red', hem_mat='applique_white',\n                        symbol='diamond', symbol_mat='applique_white', symbol2_mat='armband_gold', symbol_yoff=1.1, closure='velcro')),")
repq("    span = min(0.45, (width + 3.0) / 29.7)\n    prof = body.slice_limb_band(r_ua, r_fa, 0.52, span_frac=span, n_samples=5, max_rad=8.5, n_ang=72)",
     "    span = min(0.48, (width + kw.get('peak_cm', 0.0) + 3.0) / 29.7)\n    prof = G.band_profile_fixed(body, r_ua, r_fa, 0.52, span_frac=span, n_samples=5, max_rad=8.5, n_ang=72)")
q.write_text(t)
print('prototype patch OK')
