"""One-shot patch: alta_style pass-through in build_knee_pad_v3/build_elbow_pad_v3."""
import pathlib

p = pathlib.Path('scripts/build_training_gear_v3.py')
src = p.read_text()

def rep(old, new, n=1):
    global src
    c = src.count(old)
    assert c == n, f'count {c} != {n} for: {old[:90]!r}'
    src = src.replace(old, new)

rep("def build_knee_pad_v3(body: G.BodySurface, side='R', detail=False):",
    "def build_knee_pad_v3(body: G.BodySurface, side='R', detail=False, alta_style=False):")
rep("def build_elbow_pad_v3(body: G.BodySurface, side='L', detail=False):",
    "def build_elbow_pad_v3(body: G.BodySurface, side='L', detail=False, alta_style=False):")

# knee params branch
rep("""        parts = G.sculpted_limb_pad(
            sl_kn, cup_w_cm=11.4, cup_h_cm=13.0, cup_depth_cm=1.8, cup_thick_cm=0.55,
            gap_cm=gap_cm, strap_offsets_cm=(4.4, -4.4), strap_w_cm=3.0,
            add_ribs=True, bone_upper=bn_u, bone_lower=bn_l,
            upper_limb_profile=sl_th_u, lower_limb_profile=sl_ca_u,
            sleeve_upper_profile=sl_slv_up, sleeve_lower_profile=sl_slv_lo,
            sleeve_gap_cm=0.62, sleeve_thick_cm=0.40, sleeve_width_cm=4.6, detail=detail,
        )""",
    """        parts = G.sculpted_limb_pad(
            sl_kn, cup_w_cm=(13.8 if alta_style else 11.4), cup_h_cm=(14.8 if alta_style else 13.0),
            cup_depth_cm=(1.25 if alta_style else 1.8), cup_thick_cm=0.55,
            gap_cm=gap_cm, strap_offsets_cm=((6.8, -6.8) if alta_style else (4.4, -4.4)),
            strap_w_cm=(3.6 if alta_style else 3.0),
            add_ribs=True, bone_upper=bn_u, bone_lower=bn_l,
            upper_limb_profile=sl_th_u, lower_limb_profile=sl_ca_u,
            sleeve_upper_profile=sl_slv_up, sleeve_lower_profile=sl_slv_lo,
            sleeve_gap_cm=0.62, sleeve_thick_cm=0.40, sleeve_width_cm=4.6, detail=detail,
            alta_style=alta_style,
        )""")

# elbow params branch
rep("""        parts_try = G.sculpted_limb_pad(
            el_prof, cup_w_cm=9.0, cup_h_cm=10.4, cup_depth_cm=1.7, cup_thick_cm=0.48,
            gap_cm=gap_cm, strap_offsets_cm=(3.4, -3.4), strap_w_cm=2.6,
            add_ribs=True, bone_upper=bn_u, bone_lower=bn_l,
            upper_limb_profile=sl_ua_l, lower_limb_profile=sl_fa_u,
            sleeve_upper_profile=sl_slv_up_e, sleeve_lower_profile=sl_slv_lo_e,
            sleeve_gap_cm=0.58, sleeve_thick_cm=0.38, sleeve_width_cm=4.0, detail=detail,
        )""",
    """        parts_try = G.sculpted_limb_pad(
            el_prof, cup_w_cm=(10.8 if alta_style else 9.0), cup_h_cm=(11.8 if alta_style else 10.4),
            cup_depth_cm=(1.1 if alta_style else 1.7), cup_thick_cm=0.48,
            gap_cm=gap_cm, strap_offsets_cm=((5.4, -5.4) if alta_style else (3.4, -3.4)),
            strap_w_cm=(3.0 if alta_style else 2.6),
            add_ribs=True, bone_upper=bn_u, bone_lower=bn_l,
            upper_limb_profile=sl_ua_l, lower_limb_profile=sl_fa_u,
            sleeve_upper_profile=sl_slv_up_e, sleeve_lower_profile=sl_slv_lo_e,
            sleeve_gap_cm=0.58, sleeve_thick_cm=0.38, sleeve_width_cm=4.0, detail=detail,
            alta_style=alta_style,
        )""")

# routing: cap bead goes to polymer builder too (pad_cupbead)
rep("        if sn == 'pad_cup':\n            b_cup.add_solid(P, U, bone=bn, sub_name=sn)\n        elif sn == 'pad_backing' or ('sleeve' in sn and 'binding' not in sn):\n            b_neo.add_solid(P, U, bone=bn, sub_name=sn)\n        elif 'rivet' in sn or 'buckle' in sn:\n            b_rv.add_solid(P, U, bone=bn, sub_name=sn)\n        else:\n            b_st.add_solid(P, U, bone=bn, sub_name=sn)\n    return b_cup, b_neo, b_st, sl_kn, b_rv",
    "        if sn.startswith('pad_cup'):\n            b_cup.add_solid(P, U, bone=bn, sub_name=sn)\n        elif sn == 'pad_backing' or ('sleeve' in sn and 'binding' not in sn):\n            b_neo.add_solid(P, U, bone=bn, sub_name=sn)\n        elif 'rivet' in sn or 'buckle' in sn:\n            b_rv.add_solid(P, U, bone=bn, sub_name=sn)\n        else:\n            b_st.add_solid(P, U, bone=bn, sub_name=sn)\n    return b_cup, b_neo, b_st, sl_kn, b_rv")
rep("        if sn == 'pad_cup':\n            b_cup.add_solid(P, U, bone=bn, sub_name=sn)\n        elif sn == 'pad_backing' or ('sleeve' in sn and 'binding' not in sn):\n            b_neo.add_solid(P, U, bone=bn, sub_name=sn)\n        elif 'rivet' in sn or 'buckle' in sn:\n            b_rv.add_solid(P, U, bone=bn, sub_name=sn)\n        else:\n            b_st.add_solid(P, U, bone=bn, sub_name=sn)\n    return b_cup, b_neo, b_st, el_prof, b_rv",
    "        if sn.startswith('pad_cup'):\n            b_cup.add_solid(P, U, bone=bn, sub_name=sn)\n        elif sn == 'pad_backing' or ('sleeve' in sn and 'binding' not in sn):\n            b_neo.add_solid(P, U, bone=bn, sub_name=sn)\n        elif 'rivet' in sn or 'buckle' in sn:\n            b_rv.add_solid(P, U, bone=bn, sub_name=sn)\n        else:\n            b_st.add_solid(P, U, bone=bn, sub_name=sn)\n    return b_cup, b_neo, b_st, el_prof, b_rv")

p.write_text(src)
print('alta builder patch OK')
