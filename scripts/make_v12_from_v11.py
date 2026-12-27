"""One-shot: derive scripts/build_training_gear_v12.py from the v11 builder.
Changes vs v11: version bump; _can_mat grommet rule; cross-body fit now builds the FULL kit
(belt+pouches+canteen+radio+knife+armband) parametrically on male_07/male_09 with per-item QA.
Geomlib v11 function names kept (fix-back after global bump)."""
import pathlib

src = pathlib.Path('scripts/build_training_gear_v11.py').read_text()

# global version bump
src = src.replace('v11', 'v12')
for a, b in [('alice_mag_pouch_v12', 'alice_mag_pouch_v11'),
             ('lc2_canteen_cover_v12', 'lc2_canteen_cover_v11'),
             ('prc148_radio_v12', 'prc148_radio_v11'),
             ('field_knife_in_sheath_v12', 'field_knife_in_sheath_v11')]:
    n = src.count(a)
    assert n >= 1, (a, n)
    src = src.replace(a, b)

# _can_mat: drain grommet -> gunmetal
old = "        if 'snap' in sn_: return 'gunmetal_steel'"
assert src.count(old) == 1
src = src.replace(old, "        if 'snap' in sn_ or 'grommet' in sn_: return 'gunmetal_steel'")

# cross-body fit: replace belt+armband-only block with FULL kit parametric rebuild
i0 = src.index("    # ---------- Cross-body fit male_07/09:")
i1 = src.index("    # ---------- GitHub adapted:")
NEW_BLOCK = '''    # ---------- Cross-body fit male_07/09: FULL kit rebuilt parametrically on each body (v12) ----------
    print("\\n=== Cross-body fit male_07 / male_09 (full kit) ===")
    for tag, b_other in [('male_07_fg_parade', body_m07), ('male_09_fg_parade', body_m09)]:
        bl_o, bhw_o, sl_o = B.build_tactical_belt_v3(b_other, z_center=104.0, gap_cm=0.80, belt_w_cm=4.8, detail=True)
        bo_x = 1.09  # belt centreline offset for cross bodies (gap 0.80 + half-thick 0.29)
        xp_c, xp_hw, xp_st, _xc = build_pouch_v12(b_other, sl_o, ang_deg=-38.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.62, detail=True, belt_ctr_off=bo_x)
        xpr_c, xpr_hw, xpr_st, _xc2 = build_pouch_v12(b_other, sl_o, ang_deg=-136.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.62, detail=True, belt_ctr_off=bo_x)
        _xp_can, _xc3 = _place_canteen(b_other, sl_o, bo_x)
        _xp_rad, _xc4 = _place_by_loop(b_other, sl_o, bo_x, 78.0,
            lambda c_, yw_: G.prc148_radio_v11(c_, yaw_rad=yw_, detail=True), lambda yw_: G.rot_z(yw_), (0, -3.35, 0.4))
        _xp_knf, _xc5 = _place_by_loop(b_other, sl_o, bo_x, -6.0,
            lambda c_, yw_: G.field_knife_in_sheath_v11(c_, yaw_rad=yw_, cant_rad=0.12, detail=True),
            lambda yw_: G.rot_z(yw_) @ G.rot_x(0.12), (0, -2.26, -0.2))
        ab_o = build_armband_variant(b_other, dict(ARM_VARIANTS[0][1], _label='A_mp_regulation_x'))
        x_can_b = _builders_from_named(_xp_can, 'canteen_x', _can_mat)
        x_rad_b = _builders_from_named(_xp_rad, 'radio_x', _rad_mat)
        x_knf_b = _builders_from_named(_xp_knf, 'knife_x', _knf_mat)
        x_builders = [bl_o, bhw_o, xp_c, xp_hw, xp_st, xpr_c, xpr_hw, xpr_st] + x_can_b + x_rad_b + x_knf_b + ab_o
        smd_o = B.combine_with_ref(b_other.smd, x_builders)
        S.write_smd(MODELS / f'adapted_kit_{tag}_v12.smd', smd_o)
        def _xqa(builders_, region_):
            q_ = G.run_strict_qa(B.combine_with_ref(b_other.smd, builders_), body_surface=b_other, check_clearance=True, clearance_region=region_)
            return {'passed': q_['passed'], 'tris': q_['tris'], 'clr_min_cm': q_['clearance_min_cm'], 'nm': q_['non_manifold_edges']}
        xq = {
            'belt': _xqa([bl_o, bhw_o], 'torso'),
            'pouch_L': _xqa([xp_c, xp_hw, xp_st], 'torso'),
            'pouch_R': _xqa([xpr_c, xpr_hw, xpr_st], 'torso'),
            'canteen': _xqa(x_can_b, 'torso'),
            'radio': _xqa(x_rad_b, 'torso'),
            'knife': _xqa(x_knf_b, 'torso'),
            'armband': _xqa(ab_o, 'R_arm'),
        }
        qa_report['cross_body_fit'][tag] = dict(xq, adapted_smd=f'models/adapted_kit_{tag}_v12.smd')
        _allpass = all(v_['passed'] for v_ in xq.values())
        _minclr = min(v_['clr_min_cm'] for v_ in xq.values())
        print(f"  [X] {tag}: full-kit PASS={_allpass} min_clr={_minclr:+.3f} (belt={xq['belt']['clr_min_cm']:+.3f} pouchL={xq['pouch_L']['clr_min_cm']:+.3f} pouchR={xq['pouch_R']['clr_min_cm']:+.3f} can={xq['canteen']['clr_min_cm']:+.3f} rad={xq['radio']['clr_min_cm']:+.3f} knf={xq['knife']['clr_min_cm']:+.3f} arm={xq['armband']['clr_min_cm']:+.3f})")

'''
src = src[:i0] + NEW_BLOCK + src[i1:]
pathlib.Path('scripts/build_training_gear_v12.py').write_text(src)
print('v12 script written')
