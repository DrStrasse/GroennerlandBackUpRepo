"""One-shot: derive scripts/build_training_gear_v19.py (+ showcase_v19.py) from the v18 pair.
v19 geometry changes live in the libraries (working tree):
- scripts/smd_geomlib.py: military_frame_buckle prongs narrowed/offset off the centre-bar face
  (twin prongs read separately); alice_mag_pouch_v11 flap rebuilt as a curved loft following the
  pouch wall (pillowed centre, min 0.07 wall at the lower edge, surface-following stitch rows,
  lower-corner X-bartacks front/back); NEW alice_pack (ALICE medium pack, study §3 anatomy):
  stuffed superellipse sack + lid/handle/drawstring collar, 3 front pockets (curved flaps,
  straps, frame buckles, studs, stitch columns), 2 compression straps over lid+pockets with
  D-rings, aluminium H-frame with hangers, torso-following padded shoulder straps with
  pseudonormal push-out (full-section probes, densified centreline), load lifters, sternum
  strap, kidney pad, waist belt with fastex + ladder adjusters; torso_profile_local/_torso_pt.
- scripts/build_training_gear_v3.py: belt eyelets now round punched discs (was square boxes);
  front-right keeper moved out of the tongue arc (-76 -> -54 deg).
This generator bumps the version stamp, registers alice_pack_v19 (office model + field kit +
male_07/09 cross rebuild), and updates doc/base/plate strings.
Inputs carry no 'v18': build_training_gear_v3 module, compile/v16 corpus, training_gear_v5
github_adapted source, lc2_suspenders_v13, cloth_armband_parts_v10, prc148_radio_v11.
"""
import pathlib, re

p = pathlib.Path('scripts/build_training_gear_v18.py')
src = p.read_text()
assert src.count('lc2_suspenders_v13') >= 3, src.count('lc2_suspenders_v13')
assert "Path('training_gear_v5/github_adapted')" in src
assert 'training_gear_v18' in src
assert src.count('compile/v18/') == 0, 'v18 builder must not read from a v18 compile tree'
src = src.replace('v18', 'v19')
assert 'compile/v19/' not in src

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

m = re.search(r'"""Build training_gear_v19/.*?\n', src, re.S)
assert m, 'docstring not found'
src = src[:m.start()] + ('"""Build training_gear_v19/ — v19 web-belt/pouch detail pass (round punched eyelets, separated twin buckle prongs, tongue-clear keeper; pouch flap lofted on the pouch wall curvature with X-bartacks) + NEW ALICE medium pack (study §3: sack/lid/3 pockets/compression straps/H-frame, torso-following shoulder straps with pseudonormal push-out, kidney pad + waist belt) on top of v18 LC-2 canteen cover + field knife + v17 PRC-148 radio face + v16 letter-precision armbands + v14 small-elements cleanup + belt placement logic.\n') + src[m.end():]

m = re.search(r"'base': 'v19: shipped LC-2 canteen cover rebuilt.*?unchanged',", src, re.S)
assert m, 'base string not found'
src = src[:m.start()] + ("'base': 'v19: belt/pouch detail pass + ALICE pack (new). Belt: eyelets are round punched discs seated proud of the strap face (was square boxes), buckle centre-bar prongs narrowed and offset off the bar face so the twin prongs read separately, front-right keeper moved out of the tongue arc. Pouch: flap rebuilt as a curved loft following the pouch superellipse wall (pillowed centre, minimum 0.07 cm wall at the lower edge), flap stitch rows follow the curved face, lower-corner X-bartacks added front and back. ALICE medium pack (refs_logic/backpack_alice, study §3): stuffed superellipse sack with front pillow and drain grommet; lid + carry handle + drawstring collar/cord/toggle; three front cargo pockets (curved flaps, centre straps, frame buckles, snap studs, side stitch columns); two compression straps over lid and pockets with D-rings; aluminium H-frame (uprights, top/mid/bottom bars) with sack hangers; torso-following padded shoulder straps with load lifters (centreline densified x2 and pushed off the body along closest-point directions until full-section probes reach 0.62 cm); sternum strap + buckle; kidney pad; waist belt with fastex and ladder adjusters. v18 canteen cover / field knife / v17 radio face / v16 armbands retained; placement geometry (loop channels, envelopes) unchanged',") + src[m.end():]

rep("v19: фляга LC-2 — уши и карман по кривизне чехла, кант посажен на поверхность; нож — рукоять 46 колец, заподлицо заклёпки, кольцо гарды внатяг; рация v17 без изменений; пояс — порядок предметов и петля у каждого (plate 03); щитков и часов НЕТ.",
    "v19: фляга и нож v18 без изменений; подсумок — клапан по кривизне корпуса + X-бартаки по углам; пояс — круглые люверсы, разделённые шпеньки пряжки, петля вне дуги языка; НОВОЕ: рюкзак ALICE (мешок, крышка, 3 кармана, стропы, H-рама, лямки по торсу с push-out); щитков и часов НЕТ.")

# --- ALICE pack: helper + office registration after suspenders ---
rep("""    register_v19('lc2_suspenders_v13', _builders_from_named(_parts_sus, 'susp_v19x', _sus_mat), 'all', check_holster=True)""",
"""    register_v19('lc2_suspenders_v13', _builders_from_named(_parts_sus, 'susp_v19x', _sus_mat), 'all', check_holster=True)

    # ---- v19 ALICE medium pack: torso-following, built per body from its own slices ----
    def _alice_mat(sn_):
        s_ = sn_.lower()
        if any(k_ in s_ for k_ in ('buckle', 'dring', 'frame_', 'grommet')):
            return 'gunmetal_steel'
        if 'stitch' in s_ or 'drawstring' in s_ or 'toggle' in s_ or 'stud' in s_:
            return 'stitch_cream'
        return 'cordura_olive'

    def _alice_pack_builders(bod):
        _pel = bod.joints_cm['ValveBiped.Bip01_Pelvis']
        _cen = np.array([_pel[0], _pel[1], _pel[2] + 18.0])
        _tor = G.torso_profile_local(bod, _cen, yaw_rad=0.0, z_lo=float(_pel[2] - 6.0), z_hi=float(_pel[2] + 56.0), step=4.0, n_ang=96)
        _bymat = {}
        for _sn, _P, _U in G.alice_pack(_cen, torso=_tor, detail=True):
            _bymat.setdefault(_alice_mat(_sn), G.MeshBuilder('alice_pack_v19', _alice_mat(_sn))).add_solid(_P, _U, sub_name=_sn)
        return list(_bymat.values())

    register_v19('alice_pack_v19', _alice_pack_builders(body_off), 'torso', check_holster=True)""")

# --- field kit: pack rebuilt on the field body ---
rep("""    fld_builders.extend(_builders_from_named(_fparts_sus, 'susp_fld', _sus_mat))""",
"""    fld_builders.extend(_builders_from_named(_fparts_sus, 'susp_fld', _sus_mat))
    fld_builders.extend(_alice_pack_builders(body_fld))""")

# --- cross-body: pack rebuild + QA entry ---
rep("""        _xp_sus = G.lc2_suspenders_v13(b_other, belt_gap=0.80, detail=True)""",
"""        _xp_sus = G.lc2_suspenders_v13(b_other, belt_gap=0.80, detail=True)
        x_pack_b = _alice_pack_builders(b_other)""")
rep("""        x_builders = [bl_o, bhw_o, xp_c, xp_hw, xp_st, xpr_c, xpr_hw, xpr_st] + x_can_b + x_rad_b + x_knf_b + x_sus_b + ab_o""",
"""        x_builders = [bl_o, bhw_o, xp_c, xp_hw, xp_st, xpr_c, xpr_hw, xpr_st] + x_can_b + x_rad_b + x_knf_b + x_sus_b + x_pack_b + ab_o""")
rep("""            'armband': _xqa(ab_o, 'R_arm'),""",
"""            'alice_pack': _xqa(x_pack_b, 'torso'),
            'armband': _xqa(ab_o, 'R_arm'),""")
rep("""arm={xq['armband']['clr_min_cm']:+.3f})""",
    """arm={xq['armband']['clr_min_cm']:+.3f} pack={xq['alice_pack']['clr_min_cm']:+.3f})""")

pathlib.Path('scripts/build_training_gear_v19.py').write_text(src)
print('v19 builder written')

q = pathlib.Path('scripts/showcase_v18.py')
ssrc = q.read_text()
assert "Path('training_gear_v18')" in ssrc
ssrc = ssrc.replace('v18', 'v19')
assert 'compile/v19/' not in ssrc

def srep(old, new, n=1):
    global ssrc
    assert ssrc.count(old) == n, (ssrc.count(old), old[:90])
    ssrc = ssrc.replace(old, new)

srep("""aA = arr_of_smd(M / 'armband_v19_R.smd')""",
"""aA = arr_of_smd(M / 'armband_v19_R.smd')
pack = arr_of_smd(M / 'alice_pack_v19.smd')""")
srep("""hero = [arr_body, arr_head, belt, pl, pr, can, rad, knf, susp, aA]""",
"""hero = [arr_body, arr_head, belt, pl, pr, can, rad, knf, susp, aA, pack]""")
srep("""# --- Plate 07: macro close-ups of small elements (v19 cleanup proof) ---""",
"""plate([
    ('Рюкзак ALICE (изолированно)', [(pack, 180, 8, 'КАРМАНЫ: 3 шт, стропы, D-кольца'), (pack, 125, 14, '3/4 СЗАДИ'), (pack, 0, 8, 'РАМА H + ЛЯМКИ')]),
    ('Рюкзак ALICE на теле', [([arr_body, arr_head, pack], 180, 8, 'СЗАДИ'), ([arr_body, arr_head, pack], -40, 12, '3/4'), ([arr_body, arr_head, pack], 0, 8, 'СПЕРЕДИ: лямки и пояс')]),
], '08_alice_pack_showcase_v19.jpg', 'SHOWCASE v19 — рюкзак ALICE (мешок, крышка, H-рама, несущая система)')

# --- Plate 07: macro close-ups of small elements (v19 cleanup proof) ---""")

pathlib.Path('scripts/showcase_v19.py').write_text(ssrc)
print('v19 showcase written')
