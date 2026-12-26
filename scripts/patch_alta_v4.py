"""Alta v4: narrower mid band + side fabric gussets connecting sections at the joint axis."""
import pathlib

p = pathlib.Path('scripts/smd_geomlib.py')
src = p.read_text()

def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f'count {c} != {n} for: {old[:90]!r}'
    src = src.replace(old, new)

rep("_sector(sleeve_upper_profile, 0.8, 2.4, bone_upper, 'pad_sector_mid', r_off=0.10, binding=False)",
    "_sector(sleeve_upper_profile, 0.55, 1.7, bone_upper, 'pad_sector_mid', r_off=0.10, binding=False)")

# side gussets after mid band call
rep("""        if sleeve_upper_profile is not None:
            _sector(sleeve_upper_profile, 0.55, 1.7, bone_upper, 'pad_sector_mid', r_off=0.10, binding=False)""",
    """        if sleeve_upper_profile is not None:
            _sector(sleeve_upper_profile, 0.55, 1.7, bone_upper, 'pad_sector_mid', r_off=0.10, binding=False)
        # Side fabric GUSSETS connecting sections across the axis (split at axis, like v4.1 hinge,
        # but woven strap): upper half on bone_cup, lower half on bone_lower. Front interval opens
        # at bend while sides stay connected - real Alta gusset logic.
        if sleeve_upper_profile is not None and sleeve_lower_profile is not None:
            def _gusset_arc(pt_a, pt_b, ctr_ref, u_ref, r_ref, b_tgt, nm):
                def _rad(pt):
                    rel = pt - ctr_ref
                    rel = rel - float(np.dot(rel, u_ref)) * u_ref
                    return rel / max(np.linalg.norm(rel), 1e-9)
                d_a, d_b = _rad(pt_a), _rad(pt_b)
                d_mid = d_a + d_b; d_mid = d_mid - float(np.dot(d_mid, u_ref)) * u_ref
                d_mid /= max(np.linalg.norm(d_mid), 1e-9)
                ang_mid = math.atan2(float(np.dot(d_mid, f)), float(np.dot(d_mid, s))) % (2 * math.pi)
                idx_m = int(round(ang_mid / (2 * math.pi) * len(r_ref))) % len(r_ref)
                r_mid = float(r_ref[idx_m]) + sleeve_gap_cm + sleeve_thick_cm + 0.55
                u_mid_v = 0.5 * (float(np.dot(pt_a - ctr_ref, u_ref)) + float(np.dot(pt_b - ctr_ref, u_ref)))
                pt_mid = ctr_ref + r_mid * d_mid + u_mid_v * u_ref
                ext_a = pt_a + (pt_a - pt_mid) / max(np.linalg.norm(pt_a - pt_mid), 1e-9) * 0.5
                ext_b = pt_b + (pt_b - pt_mid) / max(np.linalg.norm(pt_b - pt_mid), 1e-9) * 0.5
                path = np.array([ext_a, pt_a, pt_mid, pt_b, ext_b])
                rads = np.array([_rad(q) for q in path])
                ups = np.tile(u_ref, (len(path), 1))
                P_g2, U_g2 = swept_closed_strap(path, ups, rads, width_cm=2.6, thick_cm=0.30, n_sec=8)
                parts.append((nm, P_g2, U_g2, b_tgt))
            prof_lo_g = sleeve_lower_profile
            c_lo_g = np.asarray(prof_lo_g['ctr'], dtype=np.float64)
            u_lo_g = np.asarray(prof_lo_g['u_axis'], dtype=np.float64); u_lo_g /= np.linalg.norm(u_lo_g)
            r_lo_g = np.asarray(prof_lo_g['r'], dtype=np.float64)
            for sgn, nm_side in [(1.0, 'p'), (-1.0, 'm')]:
                rim_pt_g = eval_cup_pt(sgn * 0.97, -0.30, 0.5 * cup_thick_cm)
                idx_sk = 0 if sgn > 0 else int(round(0.5 * len(r_arr))) % len(r_arr)
                pt_axis_g = c_limb + sgn * (float(r_arr[idx_sk]) + sleeve_gap_cm + sleeve_thick_cm + 0.42) * s
                _gusset_arc(rim_pt_g, pt_axis_g, c_limb, u, r_arr, bone_cup, f'pad_gusset_upper_{nm_side}')
                rel_rim_g = rim_pt_g - c_lo_g
                rel_perp_g = rel_rim_g - float(np.dot(rel_rim_g, u_lo_g)) * u_lo_g
                rel_perp_g = rel_perp_g / max(np.linalg.norm(rel_perp_g), 1e-9)
                idx_sl_g = 0 if sgn > 0 else int(round(0.5 * len(r_lo_g))) % len(r_lo_g)
                pt_sleeve_g = c_lo_g + (float(r_lo_g[idx_sl_g]) + sleeve_gap_cm + sleeve_thick_cm + 0.55) * rel_perp_g
                pt_axis_lo_g = c_lo_g + (float(r_lo_g[idx_sl_g]) + sleeve_gap_cm + sleeve_thick_cm + 0.42) * rel_perp_g + u_lo_g * float(np.dot(pt_axis_g - c_lo_g, u_lo_g))
                _gusset_arc(pt_axis_lo_g, pt_sleeve_g, c_lo_g, u_lo_g, r_lo_g, bone_lower, f'pad_gusset_lower_{nm_side}')""")

p.write_text(src)
print('alta v4 gusset patch OK')
