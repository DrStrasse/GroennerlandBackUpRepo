"""One-shot: derive scripts/build_training_gear_v10.py from the v9 script.

v10 per user (on v9): "Повязки всё ещё не соответствуют реальности. Плохо. Очень плохо.
Некоторые предметы на поясе по высоте и прилеганию к ремню не соответствуют логике
размещения."
Armbands (geomlib.cloth_armband_parts_v10): per-station tapered cloth (v9 was a rigid
cylinder), flattened front panel, side folds, bottom flare, symbols sized TOTAL incl.
stroke, perimeter stitch dashes, smooth USMC hill peak, armpit scallop, medic cross
63% of band. Belt: NEW waist order (pouches front L/R -38/-142, knife left hip -6,
radio back-left 78, canteen back-right 126) and belt-loop interface placement
(loop centres on the belt centreline; canteen two-loop chord placement).
Pads/watch remain removed; canonical holster untouched.
"""
import pathlib

src = pathlib.Path('scripts/build_training_gear_v9.py').read_text()
src = src.replace('v9', 'v10')

i1 = src.index('"""') + 3
i2 = src.index('"""', i1)
doc = '''Build training_gear_v10/ — armbands retrained (tapered cloth) + belt placement logic rebuilt.

User (2026-12-25, on v9): "Повязки всё ещё не соответствуют реальности. Плохо. Очень плохо.
Некоторые предметы на поясе по высоте и прилеганию к ремню не соответствуют логике размещения."

ARMbands v10 (geomlib.cloth_armband_parts_v10 + band_profile_stations):
- per-station contours along the arm: the band TAPERS with the arm (v9 = rigid cylinder
  of the max envelope, standing off the arm); flattened front panel, side fold dents,
  bottom-edge flare + edge waviness, armpit scallop of the top edge;
- symbol sizes are TOTAL incl. stroke (v9 centreline+stroke overshot every spec):
  MP letters 6.35cm total, medic cross 6.4cm (~63% band, worn photos), GUIDE 2.9cm;
- felt applique with rounded corners + dashed perimeter stitch tubes;
- USMC peak = smooth hill profile (photos), not a triangle;
- placements: A/B bottom edge 5.08cm above elbow (AR 670-1), C 4.8cm, D 8.0cm.

BELT v10 placement logic (audit: scripts/audit_belt_placement.py):
- NEW waist order: pouches FRONT L(-38)/R(-142), knife LEFT hip(-6, opposite the
  holster side), radio back-left(78), canteen back-right(126). v9 had pouch_R on the
  back-left and the knife on the holster side — illogical.
- every item hangs BY ITS LOOP on the belt band: loop centres placed exactly on the
  belt centreline (channel = belt section 4.8x0.58 + clearance); canteen two-loop
  chord placement on the curved belt; pouch loop channel centred (lift removed).
- geomlib loops rebuilt: canteen (2 closed ellipses at pouch top-back), radio (closed
  ellipse + backplate), knife (ONE ellipse loop; twin arcs could never both engage).
Audit v9 -> v10 minDist item-to-belt: pouch_L 0.06->0.08, pouch_R 0.02->0.04,
canteen 0.50(float)->0.07, radio 0.27->0.17, knife 0.69->0.05. Pads/watch removed.
Prototype: scripts/study_v10.py (/tmp/study10).
'''
src = src[:i1] + doc + src[i2:]

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

def slice_rep(start_marker, end_marker, new_block, end_inclusive=True):
    global src
    i1 = src.index(start_marker)
    i2 = src.index(end_marker, i1) + (len(end_marker) if end_inclusive else 0)
    src = src[:i1] + new_block + src[i2:]

# ---- materials tweaks ----
rep("(238, 234, 222)", "(230, 222, 202)")
rep("(168, 38, 32), stitch_strength=0.0, seed=227, phong_exp=8", "(152, 34, 29), stitch_strength=0.0, seed=227, phong_exp=7")
src = src.replace("    # watches removed entirely (user): delete dial texture files, drop from library",
"""    mats_meta['stitch_cream'] = G.make_material_textures(TEX, 'stitch_cream', (214, 202, 175), style='cordura', size=256, seed=97)
    mats_meta['stitch_darkred'] = G.make_material_textures(TEX, 'stitch_darkred', (118, 26, 22), style='cordura', size=256, seed=101)
    # watches removed entirely (user): delete dial texture files, drop from library""")
rep("'base': 'v10: armbands exact-spec (A MP regulation in kit, B medic / C USMC / D tactical training); pads+watch removed; belt items = v7',",
    "'base': 'v10: armbands retrained tapered cloth (A in kit); belt waist order + loop placement rebuilt; pads/watch removed',")

# ---- office belt placements + helpers ----
OFFICE_BLOCK = '''    # ---- v10 belt-interface placement helpers (loop centres ON belt centreline) ----
    def _belt_pt(sl_, ang_deg_, belt_off_):
        ang_ = math.radians(ang_deg_)
        idx_ = int(round((ang_ % (2 * math.pi)) / (2 * math.pi) * len(sl_['r']))) % len(sl_['r'])
        Rb_ = float(sl_['r'][idx_]) + belt_off_
        return np.array([sl_['ctr_xy'][0] + Rb_ * math.cos(ang_), sl_['ctr_xy'][1] + Rb_ * math.sin(ang_), 104.0])

    def _place_by_loop(body_, sl_, belt_off_, ang_deg_, make_parts_, Rfull_fn_, loop_local_, guard_clr_=0.35, max_steps_=4):
        yaw_ = math.radians(ang_deg_) - 0.5 * math.pi
        bp_ = _belt_pt(sl_, ang_deg_, belt_off_)
        centre_ = bp_ - Rfull_fn_(yaw_) @ np.asarray(loop_local_, float)
        ang_ = math.radians(ang_deg_)
        u_r_ = np.array([math.cos(ang_), math.sin(ang_), 0.0])
        parts_ = make_parts_(centre_, yaw_)
        clr_ = B._parts_clearance(body_, [(s__, P_, U_) for s__, P_, U_ in parts_], 'torso')
        steps_ = 0
        while clr_ < guard_clr_ and steps_ < max_steps_:
            centre_ = centre_ + u_r_ * 0.12
            parts_ = make_parts_(centre_, yaw_)
            clr_ = B._parts_clearance(body_, [(s__, P_, U_) for s__, P_, U_ in parts_], 'torso')
            steps_ += 1
        print(f"    beltloop placement ang={ang_deg_}: clr={clr_:+.3f} shifts={steps_}")
        return parts_, centre_

    def _place_canteen(body_, sl_, belt_off_, ang_deg_=126.0, tilt_=0.06):
        # two loops at local x=+-3.51 sit on the belt centreline at THEIR OWN azimuths;
        # yaw from the chord between those belt points (rigid pouch on a curved belt)
        ang_c_ = math.radians(ang_deg_)
        idx_c_ = int(round((ang_c_ % (2 * math.pi)) / (2 * math.pi) * len(sl_['r']))) % len(sl_['r'])
        Rb_c_ = float(sl_['r'][idx_c_]) + belt_off_
        dth_ = math.atan2(3.51, Rb_c_)
        Bp_ = _belt_pt(sl_, ang_deg_ + math.degrees(dth_), belt_off_)
        Bm_ = _belt_pt(sl_, ang_deg_ - math.degrees(dth_), belt_off_)
        chord_ = Bp_ - Bm_
        Xdir_ = -chord_ / np.linalg.norm(chord_)
        yaw_ = math.atan2(Xdir_[1], Xdir_[0])
        Rfull_ = G.rot_z(yaw_) @ G.rot_x(tilt_)
        centre_ = 0.5 * (Bp_ + Bm_) - Rfull_ @ np.array([0.0, -4.67, 5.5])
        parts_ = G.tactical_canteen(centre_, yaw_rad=yaw_, tilt_rad=tilt_, detail=True)
        clr_ = B._parts_clearance(body_, [(s__, P_, U_) for s__, P_, U_ in parts_], 'torso')
        u_r_ = np.array([math.cos(ang_c_), math.sin(ang_c_), 0.0])
        steps_ = 0
        while clr_ < 0.30 and steps_ < 3:
            centre_ = centre_ + u_r_ * 0.12
            parts_ = G.tactical_canteen(centre_, yaw_rad=yaw_, tilt_rad=tilt_, detail=True)
            clr_ = B._parts_clearance(body_, [(s__, P_, U_) for s__, P_, U_ in parts_], 'torso')
            steps_ += 1
        print(f"    canteen belted placement: clr={clr_:+.3f} shifts={steps_}")
        return parts_, centre_

    def _builders_from_named(parts_, prefix_, mat_fn_):
        by_ = {}
        for sn_, P_, U_ in parts_:
            mat_ = mat_fn_(sn_)
            bb_ = by_.setdefault(mat_, G.MeshBuilder(f'{prefix_}_{mat_}', mat_))
            bb_.add_solid(P_, U_, bone='ValveBiped.Bip01_Pelvis', sub_name=sn_)
        return list(by_.values())

    def _can_mat(sn_):
        return 'polymer_pad' if (sn_ in ('canteen_body', 'canteen_cap') or 'snap' in sn_ or 'knurl' in sn_) else 'cordura_tan'

    def _rad_mat(sn_):
        if 'rivet' in sn_:
            return 'gunmetal_steel'
        if 'holster' in sn_ or 'loop' in sn_:
            return 'cordura_olive'
        if 'antenna' in sn_ or 'knob' in sn_:
            return 'gunmetal_steel'
        return 'polymer_pad'

    def _knf_mat(sn_):
        if 'rivet' in sn_:
            return 'gunmetal_steel'
        if 'handle' in sn_ or 'retention' in sn_ or 'loop' in sn_:
            return 'belt_leather'
        if 'guard' in sn_ or 'pommel' in sn_ or 'snap' in sn_:
            return 'gunmetal_steel'
        return 'polymer_pad'

    # v10 waist ORDER (logic): pouches front L/R, knife left hip, radio back-left, canteen back-right
    pl_c, pl_hw, c_pl = B.build_utility_pouch_v3(body_off, sl_belt, ang_deg=-38.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.62, detail=True, belt_ctr_off=1.17)
    register_v10('utility_pouch_v10_L', [pl_c, pl_hw], 'torso', check_holster=True)
    pr_c, pr_hw, c_pr = B.build_utility_pouch_v3(body_off, sl_belt, ang_deg=-136.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.62, detail=True, belt_ctr_off=1.17)
    register_v10('utility_pouch_v10_R', [pr_c, pr_hw], 'torso', check_holster=True)
    _parts_can, c_can = _place_canteen(body_off, sl_belt, 1.17)
    register_v10('canteen_v10', _builders_from_named(_parts_can, 'canteen_v10x', _can_mat), 'torso', check_holster=True)
    _parts_rad, c_rad = _place_by_loop(body_off, sl_belt, 1.17, 78.0,
        lambda c_, yw_: G.tactical_radio(c_, yaw_rad=yw_, detail=True), lambda yw_: G.rot_z(yw_), (0, -3.35, 0.4))
    register_v10('tactical_radio_v10', _builders_from_named(_parts_rad, 'radio_v10x', _rad_mat), 'torso', check_holster=True)
    _parts_knf, c_knf = _place_by_loop(body_off, sl_belt, 1.17, -6.0,
        lambda c_, yw_: G.field_knife_in_sheath(c_, yaw_rad=yw_, cant_rad=0.12, detail=True),
        lambda yw_: G.rot_z(yw_) @ G.rot_x(0.12), (0, -2.26, -0.2))
    register_v10('field_knife_sheath_v10', _builders_from_named(_parts_knf, 'knife_v10x', _knf_mat), 'torso', check_holster=True)'''
slice_rep("    pl_c, pl_hw, c_pl = B.build_utility_pouch_v3(body_off, sl_belt, ang_deg=-40.0",
          "register_v10('field_knife_sheath_v10', [kn_sh, kn_gr, kn_st], 'torso', check_holster=True)",
          OFFICE_BLOCK)

# ---- field belt placements ----
FIELD_BLOCK = '''    fp_c, fp_hw, _ = B.build_utility_pouch_v3(body_fld, sl_belt_f, ang_deg=-38.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.77, detail=True, belt_ctr_off=1.32)
    fpr_c, fpr_hw, _ = B.build_utility_pouch_v3(body_fld, sl_belt_f, ang_deg=-136.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.77, detail=True, belt_ctr_off=1.32)
    _fparts_can, _fc = _place_canteen(body_fld, sl_belt_f, 1.32)
    _fparts_rad, _fr = _place_by_loop(body_fld, sl_belt_f, 1.32, 78.0,
        lambda c_, yw_: G.tactical_radio(c_, yaw_rad=yw_, detail=True), lambda yw_: G.rot_z(yw_), (0, -3.35, 0.4))
    _fparts_knf, _fk = _place_by_loop(body_fld, sl_belt_f, 1.32, -6.0,
        lambda c_, yw_: G.field_knife_in_sheath(c_, yaw_rad=yw_, cant_rad=0.12, detail=True),
        lambda yw_: G.rot_z(yw_) @ G.rot_x(0.12), (0, -2.26, -0.2))
    fld_builders = ([bf_l, bf_hw, fp_c, fp_hw, fpr_c, fpr_hw]
                    + _builders_from_named(_fparts_can, 'canteen_fld', _can_mat)
                    + _builders_from_named(_fparts_rad, 'radio_fld', _rad_mat)
                    + _builders_from_named(_fparts_knf, 'knife_fld', _knf_mat))'''
slice_rep("    fp_c, fp_hw, _ = B.build_utility_pouch_v3(body_fld, sl_belt_f, ang_deg=-40.0",
          "fld_builders = [bf_l, bf_hw, fp_c, fp_hw, fpr_c, fpr_hw, fc_f, fc_h, fr_b, fr_h, fr_s, fk_sh, fk_gr, fk_st]",
          FIELD_BLOCK)

# ---- armband build section ----
ARM_BLOCK = '''    # ---------- Armband variants v10 (tapered cloth, exact TOTAL sizes, perimeter stitch) ----------
    def build_armband_variant(bod, kw):
        label_ = kw.pop('_label', 'armband')
        bottom_ = kw.pop('_bottom', 5.08)
        r_ua_, r_fa_ = bod.joint('R_UpperArm'), bod.joint('R_Forearm')
        tc_ = G.armband_t_center(r_ua_, r_fa_, bottom_, kw['width_cm'])
        best_ = None
        for gap_ in (0.65, 0.80, 0.95, 1.10):
            parts_ = G.cloth_armband_parts_v10(bod, r_ua_, r_fa_, tc_, gap_cm=gap_, **kw)
            clr_ = B._parts_clearance(bod, [(s_, P_, U_) for _m, s_, P_, U_ in parts_], 'R_arm')
            best_ = (parts_, clr_, gap_)
            if clr_ >= 0.32:
                break
        parts_, clr_, gap_used_ = best_
        print(f"    armband {label_}: t={tc_:.3f} gap={gap_used_:.2f} clr={clr_:+.3f}")
        by_mat_ = {}
        for mat_, sub_, P_, U_ in parts_:
            bb_ = by_mat_.setdefault(mat_, G.MeshBuilder(f"{label_}_{mat_}", mat_))
            bb_.add_solid(P_, U_, bone='ValveBiped.Bip01_R_UpperArm', sub_name=sub_)
        return list(by_mat_.values())

    ARM_VARIANTS = [
        ('A_mp_regulation', dict(width_cm=10.16, thick_cm=0.16, band_mat='armband_wool_navy',
                                 symbol='MP', symbol_mat='applique_white', stitch_mat='stitch_cream', closure='snaps',
                                 _bottom=5.08)),
        ('B_medic_wwii', dict(width_cm=10.2, thick_cm=0.18, band_mat='armband_cotton_white',
                             symbol='cross', symbol_mat='felt_red', stitch_mat='stitch_darkred',
                             closure='pins', seam_back=True, safety_pins=2, _bottom=5.08)),
        ('C_usmc_duty', dict(width_cm=12.7, peak_cm=10.2, thick_cm=0.14, band_mat='armband_nylon_crimson',
                             symbol='diamond', symbol_mat='embroidery_gold', symbol2_mat='embroidery_gold',
                             closure='velcro2', _bottom=4.8)),
        ('D_tactical_id', dict(width_cm=6.35, thick_cm=0.14, band_mat='armband_elastic_olive',
                               symbol='MP', symbol_mat='reflective_grey',
                               closure='velcro', panel_mat='neoprene_dark', _bottom=8.0)),
    ]
    variant_smds = {}
    for vlabel_, kw_ in ARM_VARIANTS:
        kw2_ = dict(kw_); kw2_['_label'] = vlabel_
        blds_ = build_armband_variant(body_off, kw2_)
        if vlabel_ == 'A_mp_regulation':
            register_v10('armband_v10_R', blds_, 'R_arm')
        else:
            smd_v_ = B.combine_with_ref(ref, blds_)
            variant_smds[vlabel_] = smd_v_
            out_v_ = TRAIN / f'armband_{vlabel_}.smd'
            S.write_smd(out_v_, smd_v_)
            qa_v_ = G.run_strict_qa(smd_v_, body_surface=body_off, check_clearance=True, clearance_region='R_arm')
            qa_v_['file'] = str(out_v_)
            qa_report['armband_training_variants'][f'armband_{vlabel_}'] = qa_v_
            print(f"  [v10] armband_{vlabel_} (training) PASS={qa_v_['passed']} tris={qa_v_['tris']} nm={qa_v_['non_manifold_edges']} clr={qa_v_['clearance_min_cm']:+.3f}")

'''
slice_rep("    # ---------- Armband variants (exact regulation specs, retrained types) ----------",
          "    # ---------- Assembled kits ----------", ARM_BLOCK, end_inclusive=False)

# ---- plate captions / azimuths ----
rep("t_iso_b = B.render_scene_ortho([a_var], 90, 6,", "t_iso_b = B.render_scene_ortho([a_var], 135, 6,")
rep('"A в комплекте; B/C/D — тренировочные (armband_training/). Знак наружу; нижний край A/B — в 2in над локтем (AR 670-1)"',
    '"A в комплекте; B/C/D — тренировочные. Конусная лента по руке; A/B нижний край — в 2in над локтем (AR 670-1)"')
slice_rep("    var_caps = [", "    var_smds = {", '''    var_caps = [
        ('A_mp_regulation', "A: MP regulation — сукно 10.16см (4in), фетр MP итого 6.35см со строчкой по периметру, кнопки (В КОМПЛЕКТЕ)"),
        ('B_medic_wwii', "B: медик WWII — хлопок 10.2см, фетровый крест 6.4см со строчкой, шов + 2 булавки 5см"),
        ('C_usmc_duty', "C: USMC duty — нейлон 200D, гладкий пик до 22.9см, эмблема 5.08см + GUIDE, 2 липучки"),
        ('D_tactical_id', "D: tactical ID — эластик 6.35см, панель 8.2x4.8см, MP 3.33см светоотражатель"),
    ]
''', end_inclusive=False)
rep('"03. СОЕДИНЕНИЕ С РЕМНЁМ v10 — шлёвки + мостики + задние планки: пояс проходит сквозь петли на теле"',
    '"03. ПОЯС v10 — ЛОГИКА РАЗМЕЩЕНИЯ: порядок вокруг пояса + петля каждого предмета на полосе ремня"')
rep('"Подсумок L | Фляга | Рация | Нож в ножнах — задний ракурс на торсе (пояс в петлях)"',
    '"Подсумки спереди L/R · нож слева · рация сзади-слева · фляга сзади-справа — сзади-сбоку на торсе"')
slice_rep("    items3 = [", "    arr_belt = B.smd_dict_to_arrays", '''    items3 = [('utility_pouch_v10_L', c_pl, "utility_pouch_v10_L (спереди-сбоку)", 55),
              ('canteen_v10', c_can, "canteen_v10 (сзади-сбоку)", -149),
              ('tactical_radio_v10', c_rad, "tactical_radio_v10 (сзади)", 168),
              ('field_knife_sheath_v10', c_knf, "field_knife_sheath_v10 (сбоку слева)", 87)]
''', end_inclusive=False)
rep('"Сукно 4in по истинной окружности плеча, фетровая аппликация MP 2.5in по кривизне, строчка в ткани по кромкам"',
    '"Конусная суконная лента по руке (нижний край в 2in над локтем), фетр MP 2.5in со строчкой по периметру"')
rep("Комплекты: office/field nm=0 (см. qa_and_calculations.json). GitHub-адаптации: см. github_adapted/ (без часов). v10: повязки по точным ТТХ (plate 02/05); щитков и часов НЕТ; микродетали ножа (plate 04).",
    "Комплекты: office/field nm=0 (см. qa_and_calculations.json). GitHub-адаптации: см. github_adapted/ (без часов). v10: повязки — конусная лента и строчка по периметру букв; пояс — новый порядок предметов, петля на ремне у каждого (plate 03); щитков и часов НЕТ.")

# ---- belt gap +0.18: loop inner-strap clearance vs hip bulge below belt line (was +0.145 FAIL) ----
rep("build_tactical_belt_v3(body_off, z_center=104.0, gap_cm=0.70, belt_w_cm=4.8, detail=True)",
    "build_tactical_belt_v3(body_off, z_center=104.0, gap_cm=0.88, belt_w_cm=4.8, detail=True)  # v10: gap+0.18 (loop hip clearance)")
rep("build_tactical_belt_v3(body_fld, z_center=104.0, gap_cm=0.85, belt_w_cm=4.8, detail=True)",
    "build_tactical_belt_v3(body_fld, z_center=104.0, gap_cm=1.03, belt_w_cm=4.8, detail=True)")
rep("build_tactical_belt_v3(b_other, z_center=104.0, gap_cm=0.62, belt_w_cm=4.8, detail=True)",
    "build_tactical_belt_v3(b_other, z_center=104.0, gap_cm=0.80, belt_w_cm=4.8, detail=True)")

pathlib.Path('scripts/build_training_gear_v10.py').write_text(src)
print('v10 script written')
