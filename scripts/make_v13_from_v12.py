"""One-shot: derive scripts/build_training_gear_v13.py from the v12 builder.
Changes vs v12: version bump; NEW lc2_suspenders_v13 registered (region 'all' — exact signed
distance, shoulder radial-envelope artifact avoided); field kit + cross kits gain suspenders
(cross QA gains 'suspenders'). Geomlib v11 function names kept (fix-back after bump)."""
import pathlib

src = pathlib.Path('scripts/build_training_gear_v12.py').read_text()
src = src.replace('v12', 'v13')
def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:80])
    src = src.replace(old, new)

# 1) register suspenders after the knife register line
rep("    register_v13('field_knife_sheath_v13', _builders_from_named(_parts_knf, 'knife_v13x', _knf_mat), 'torso', check_holster=True)",
"""    register_v13('field_knife_sheath_v13', _builders_from_named(_parts_knf, 'knife_v13x', _knf_mat), 'torso', check_holster=True)

    def _sus_mat(sn_):
        if 'stitch' in sn_: return 'stitch_cream'
        if 'buckle' in sn_: return 'polymer_pad'
        if 'hook' in sn_ or 'pin' in sn_: return 'gunmetal_steel'
        return 'cordura_olive'

    _parts_sus = G.lc2_suspenders_v13(body_off, belt_gap=0.88, detail=True)
    register_v13('lc2_suspenders_v13', _builders_from_named(_parts_sus, 'susp_v13x', _sus_mat), 'all', check_holster=True)""")

# 2) field kit gains suspenders (belt_gap 1.03 on field body)
rep("""                    + _builders_from_named(_fparts_knf, 'knife_fld', _knf_mat))
    for k in ['armband_v13_R']:""",
"""                    + _builders_from_named(_fparts_knf, 'knife_fld', _knf_mat))
    _fparts_sus = G.lc2_suspenders_v13(body_fld, belt_gap=1.03, detail=True)
    fld_builders.extend(_builders_from_named(_fparts_sus, 'susp_fld', _sus_mat))
    for k in ['armband_v13_R']:""")

# 3) cross-kit gains suspenders (build / builders / kit list / QA / print)
rep("""            lambda yw_: G.rot_z(yw_) @ G.rot_x(0.12), (0, -2.26, -0.2))
        ab_o = build_armband_variant""",
"""            lambda yw_: G.rot_z(yw_) @ G.rot_x(0.12), (0, -2.26, -0.2))
        _xp_sus = G.lc2_suspenders_v13(b_other, belt_gap=0.80, detail=True)
        ab_o = build_armband_variant""")
rep("        x_knf_b = _builders_from_named(_xp_knf, 'knife_x', _knf_mat)",
"""        x_knf_b = _builders_from_named(_xp_knf, 'knife_x', _knf_mat)
        x_sus_b = _builders_from_named(_xp_sus, 'susp_x', _sus_mat)""")
rep("+ x_can_b + x_rad_b + x_knf_b + ab_o", "+ x_can_b + x_rad_b + x_knf_b + x_sus_b + ab_o")
rep("            'knife': _xqa(x_knf_b, 'torso'),",
"""            'knife': _xqa(x_knf_b, 'torso'),
            'suspenders': _xqa(x_sus_b, 'all'),""")
rep("knf={xq['knife']['clr_min_cm']:+.3f} arm=", "knf={xq['knife']['clr_min_cm']:+.3f} susp={xq['suspenders']['clr_min_cm']:+.3f} arm=")

pathlib.Path('scripts/build_training_gear_v13.py').write_text(src)
print('v13 script written')
