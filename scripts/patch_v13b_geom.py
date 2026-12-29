"""v13b fixes for LC-2 suspenders:
1) Ribbon UV normalised to [0,1] along length (QA uv range) — was arc/12 > 1.
2) Belt-zone stations + hooks ride the belt-band ENVELOPE radius (slice_torso_z_band) so the
   strap/hooks never dip into the wider pelvis flare below the belt on any body (male_07/09
   parade bodies exposed this: hooks -2.65 cm). Envelope measured from shared band centre.
3) Shorter hook plate shifted up along the strap."""
import pathlib

P = pathlib.Path('scripts/smd_geomlib.py'); s = P.read_text()
def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80])
    s = s.replace(old, new)

# --- 1) UV normalisation in _susp_ribbon_var ---
rep("    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(centers, axis=0), axis=1))])",
"""    arc = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(centers, axis=0), axis=1))])
    arcn = arc / max(float(arc[-1]), 1e-9)""")
rep("ua, ub, uc, ud = (j / M, arc[i] / 12), ((j + 1) % M / M, arc[i] / 12), ((j + 1) % M / M, arc[i + 1] / 12), (j / M, arc[i + 1] / 12)",
    "ua, ub, uc, ud = (j / M, arcn[i]), ((j + 1) % M / M, arcn[i]), ((j + 1) % M / M, arcn[i + 1]), (j / M, arcn[i + 1])")
rep("cen = rings[ri].mean(axis=0); v = arc[ri] / 12", "cen = rings[ri].mean(axis=0); v = arcn[ri]")

# --- 2) envelope in _susp_strap_parts (function head) ---
rep("""def _susp_strap_parts(bod, side, side_name, belt_gap, over):
    pts, cts = [], []""",
"""def _susp_strap_parts(bod, side, side_name, belt_gap, over):
    _env = bod.slice_torso_z_band(100.5, 108.5, n_z=5, n_ang=160)
    _env_ctr = _env['ctr_xy']; _env_r = _env['r']
    def _env_at(th):
        u = (th % (2.0 * math.pi)) / (2.0 * math.pi) * len(_env_r)
        i0 = int(u) % len(_env_r); f = u - int(u)
        return float(_env_r[i0] * (1 - f) + _env_r[(i0 + 1) % len(_env_r)] * f)
    def _extra_at(p3):
        dxy = p3[:2] - _env_ctr
        return max(_env_at(math.atan2(dxy[1], dxy[0])) - float(np.linalg.norm(dxy)), 0.0)
    pts, cts = [], []""")

# belt-zone offset rides envelope
rep("    off = (1 - u_belt) * belt_off + u_belt * (0.34 + thicks * 0.5 + bump) + 0.62 * _smoothstep01((S[:, 2] - 136.0) / 8.0)",
"""    off = (1 - u_belt) * belt_off + u_belt * (0.34 + thicks * 0.5 + bump) + 0.62 * _smoothstep01((S[:, 2] - 136.0) / 8.0)
    off = off + np.array([_extra_at(S[i]) for i in range(len(S))]) * (1 - u_belt)""")

# hooks: tip rides envelope; plate shorter + shifted up
rep("        P_h, U_h = micro_box(C[i] + N[i] * 0.30, [3.0, 1.9, 0.30], [T[i], W[i], N[i]])",
    "        P_h, U_h = micro_box(C[i] + N[i] * 0.30 + T[i] * 0.4, [2.2, 1.9, 0.30], [T[i], W[i], N[i]])")
rep("""        belt_out = belt_gap + 0.58
        Ct_tip = S[i] + rad * (belt_out - 0.15); Ct_tip[2] = 107.05""",
"""        belt_out = belt_gap + 0.58
        Ct_tip = S[i] + rad * (belt_out - 0.15 + _extra_at(S[i])); Ct_tip[2] = 107.05""")

P.write_text(s)
print('v13b geom fixes OK')
