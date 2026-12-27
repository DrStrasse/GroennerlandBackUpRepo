"""One-shot: derive scripts/build_training_gear_v11.py from the v10 builder.
- pouch: extracted v3 builder -> build_pouch_v11 with alice_mag_pouch_v11 core + stitch builder
- canteen/radio/knife: swap to v11 exact-form geomlib functions (same frames/loops)
- material routing updated (stitch_cream for geometry stitches, black polymer radio, LC-2 tan)
- armband stays cloth_armband_parts_v10 (v10 worn-look design, unchanged)
"""
import pathlib

src = pathlib.Path('scripts/build_training_gear_v10.py').read_text()
v3 = pathlib.Path('scripts/build_training_gear_v3.py').read_text()

def rep(old, new, n=1, S=None):
    global src
    tgt = src if S is None else S
    assert tgt.count(old) == n, (tgt.count(old), old[:80])
    return tgt.replace(old, new)

# ---- extract pouch builder (attachment helper + builder) from v3 ----
i0 = v3.index('def build_pouch_attachment_pts')
i1 = v3.index('\ndef build_canteen_v3')
pouch_fn = v3[i0:i1]
assert 'def build_utility_pouch_v3(' in pouch_fn and 'G.curved_flapped_pouch(' in pouch_fn
pouch_fn = pouch_fn.replace('def build_utility_pouch_v3(', 'def build_pouch_v11(')
pouch_fn = pouch_fn.replace('G.curved_flapped_pouch(', 'G.alice_mag_pouch_v11(')
pouch_fn = pouch_fn.replace("'utility_pouch_v3_hw'", "'utility_pouch_v11_hw'").replace("'utility_pouch_v3'", "'utility_pouch_v11'")
assert pouch_fn.count("b_hw = G.MeshBuilder('utility_pouch_v11_hw', 'gunmetal_steel')") == 1
pouch_fn = pouch_fn.replace("b_hw = G.MeshBuilder('utility_pouch_v11_hw', 'gunmetal_steel')",
                            "b_hw = G.MeshBuilder('utility_pouch_v11_hw', 'gunmetal_steel')\n    b_st = G.MeshBuilder('utility_pouch_v11_st', 'stitch_cream')")
old_route = """    for sn, P, U in parts:
        if sn == 'snap_button':
            b_hw.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        else:
            b_cord.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)"""
new_route = """    for sn, P, U in parts:
        if sn == 'snap_button' or 'snap' in sn or 'clasp' in sn:
            b_hw.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        elif 'stitch' in sn:
            b_st.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
        else:
            b_cord.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)"""
assert pouch_fn.count(old_route) == 1, pouch_fn.count(old_route)
pouch_fn = pouch_fn.replace(old_route, new_route)
for nm in ("f'pouch_bridge_stitch_{bi_}_{sj_}'", "f'pouch_strip_stitch_{si_}_{zi_}'"):
    old = f"b_cord.add_solid(P_ba, U_ba, bone='ValveBiped.Bip01_Pelvis', sub_name={nm})"
    assert pouch_fn.count(old) == 1, (pouch_fn.count(old), nm)
    pouch_fn = pouch_fn.replace(old, f"b_st.add_solid(P_ba, U_ba, bone='ValveBiped.Bip01_Pelvis', sub_name={nm})")
assert pouch_fn.count('return b_cord, b_hw, c_placed') == 1
pouch_fn = pouch_fn.replace('return b_cord, b_hw, c_placed', 'return b_cord, b_hw, b_st, c_placed')

# ---- v10 builder replacements ----
src = rep('B.build_utility_pouch_v3(body_off', 'build_pouch_v11(body_off', 2, src)
src = rep('B.build_utility_pouch_v3(body_fld', 'build_pouch_v11(body_fld', 2, src)
src = rep('pl_c, pl_hw, c_pl =', 'pl_c, pl_hw, pl_st, c_pl =', 1, src)
src = rep('pr_c, pr_hw, c_pr =', 'pr_c, pr_hw, pr_st, c_pr =', 1, src)
src = rep('fp_c, fp_hw, _ =', 'fp_c, fp_hw, fp_st, _ =', 1, src)
src = rep('fpr_c, fpr_hw, _ =', 'fpr_c, fpr_hw, fpr_st, _ =', 1, src)
src = rep('[pl_c, pl_hw]', '[pl_c, pl_hw, pl_st]', 1, src)
src = rep('[pr_c, pr_hw]', '[pr_c, pr_hw, pr_st]', 1, src)
src = rep('fp_c, fp_hw, fpr_c, fpr_hw', 'fp_c, fp_hw, fp_st, fpr_c, fpr_hw, fpr_st', 1, src)
src = rep('G.tactical_canteen(', 'G.lc2_canteen_cover_v11(', 2, src)
src = rep('G.tactical_radio(', 'G.prc148_radio_v11(', 2, src)
src = rep('G.field_knife_in_sheath(', 'G.field_knife_in_sheath_v11(', 2, src)

src = rep("""    def _can_mat(sn_):
        return 'polymer_pad' if (sn_ in ('canteen_body', 'canteen_cap') or 'snap' in sn_ or 'knurl' in sn_) else 'cordura_tan'""",
"""    def _can_mat(sn_):
        if 'stitch' in sn_: return 'stitch_cream'
        if 'snap' in sn_: return 'gunmetal_steel'
        if 'knurl' in sn_ or 'cap' in sn_ or sn_ == 'canteen_body': return 'polymer_pad'
        return 'cordura_tan'""", 1, src)
src = rep("""    def _rad_mat(sn_):
        if 'rivet' in sn_:
            return 'gunmetal_steel'
        if 'holster' in sn_ or 'loop' in sn_:
            return 'cordura_olive'
        if 'antenna' in sn_ or 'knob' in sn_:
            return 'gunmetal_steel'
        return 'polymer_pad'""",
"""    def _rad_mat(sn_):
        if 'stitch' in sn_ or 'indicator' in sn_:
            return 'stitch_cream'
        if 'rivet' in sn_ or 'snap' in sn_ or 'screw' in sn_ or 'screen' in sn_ or 'nameplate' in sn_:
            return 'gunmetal_steel'
        if 'holster' in sn_ or 'loop' in sn_ or 'sleeve' in sn_ or 'backplate' in sn_:
            return 'cordura_olive'
        return 'polymer_pad'""", 1, src)
src = rep("""    def _knf_mat(sn_):
        if 'rivet' in sn_:
            return 'gunmetal_steel'
        if 'handle' in sn_ or 'retention' in sn_ or 'loop' in sn_:
            return 'belt_leather'
        if 'guard' in sn_ or 'pommel' in sn_ or 'snap' in sn_:
            return 'gunmetal_steel'
        return 'polymer_pad'""",
"""    def _knf_mat(sn_):
        if 'stitch' in sn_:
            return 'stitch_cream'
        if 'rivet' in sn_ or 'guard' in sn_ or 'pommel' in sn_ or 'snap' in sn_:
            return 'gunmetal_steel'
        if 'handle' in sn_ or 'retention' in sn_ or 'loop' in sn_ or 'hanger' in sn_:
            return 'belt_leather'
        if 'sheath' in sn_ or 'pocket' in sn_:
            return 'cordura_olive'
        return 'polymer_pad'""", 1, src)

# ---- global version bump, then fix back the geomlib armband function name ----
src = src.replace('v10', 'v11')
assert src.count('cloth_armband_parts_v11') == 2
src = src.replace('cloth_armband_parts_v11', 'cloth_armband_parts_v10')
# prototype reference in docstring points to the v10 study (kept) + new v11 study
src = src.replace('study_v11.py', 'study_v10.py')

# ---- insert extracted pouch builder before main ----
anchor = '\ndef main():'
assert src.count(anchor) == 1
header = ('# ---------- v11 pouch builder (LC-2 exact core; extracted from v3 builder, stitch routing) ----------\n')
src = src.replace(anchor, '\n\n' + header + pouch_fn.rstrip() + '\n' + anchor, 1)

pathlib.Path('scripts/build_training_gear_v11.py').write_text(src)
print('v11 script written, pouch builder chars:', len(pouch_fn))
