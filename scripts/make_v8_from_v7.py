"""One-shot: derive scripts/build_training_gear_v8.py from the v7 script.

v8 per user (2026-12-25): pads (knee+elbow) and armband REJECTED; watches REMOVED entirely.
Arm bands retrained as 4 real-type variants (see study_armbands_v8.py); A_mp_classic worn
in the kit, B/C/D kept as training SMDs in armband_training/. No pad/watch models built.
"""
import pathlib

src = pathlib.Path('scripts/build_training_gear_v7.py').read_text()

# 1) docstring
i1 = src.index('"""') + 3
i2 = src.index('"""', i1)
doc = '''Build training_gear_v8/ — pads+watch REMOVED (user rejected), armbands retrained.

User (2026-12-25): "Я бракую налокотники/наколенники и нарукавную повязку. Тренируйся
делать разных форм и видов нарукавные повязки для начала. И часы не одевай. Они не нужны.
Лучше вообще их убери."

v8 changes vs v7:
- NO knee/elbow pads, NO watch (not built, not in kits, no dial texture). GH vostok skipped.
- Armband retrained from photo study (reference_study/STUDY_ARMBAND_RU.md): flat cloth band
  on the true arm envelope (geomlib.band_profile_fixed + cloth_armband_parts), applique
  symbol bent onto the surface, hem stitch dashes, real closure (snaps/velcro) at inner-back.
  4 variants: A MP classic (in kit), B medic cross, C USMC peaked brassard, D tactical ID panel
  (B/C/D are training SMDs in armband_training/).
- Belt/pouches/canteen/radio/knife unchanged from v5/v7 (accepted items).
'''
src = src[:i1] + doc + src[i2:]
src = src.replace('v7', 'v8')

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

# TRAIN dir
rep("ADAPT = OUT / 'github_adapted'", "ADAPT = OUT / 'github_adapted'\nTRAIN = OUT / 'armband_training'")
rep("for d in (OUT, PREV, TEX, MODELS, LODS, ADAPT):", "for d in (OUT, PREV, TEX, MODELS, LODS, ADAPT, TRAIN):")

# extra armband materials + drop dial texture (watches removed)
rep("""    mats_meta = B.make_special_textures(TEX)
    tex_imgs = B.load_tex_images(mats_meta)""",
"""    mats_meta = B.make_special_textures(TEX)
    for _nm, _rgb, _style, _seed in [
        ('armband_white', (232, 226, 210), 'cordura', 101),
        ('armband_red', (168, 42, 40), 'cordura', 103),
        ('armband_gold', (196, 164, 72), 'cordura', 107),
        ('applique_white', (235, 232, 222), 'cordura', 109),
        ('thread_grey', (150, 150, 148), 'cordura', 113),
        ('reflective_grey', (158, 164, 170), 'polymer', 127),
    ]:
        mats_meta[_nm] = G.make_material_textures(TEX, _nm, _rgb, style=_style, size=512, seed=_seed)
    # watches removed entirely (user): delete dial texture files, drop from library
    for _f in mats_meta.pop('dial_enamel', {}).values():
        try:
            Path(_f).unlink()
        except OSError:
            pass
    tex_imgs = B.load_tex_images(mats_meta)""")

rep("'base': 'v6 unchanged except elbow pads reworked (wide oval wrapped stitched cap, short body, edge ring straps)',",
    "'base': 'v8: pads+watch removed per user; armband retrained (4 variants, A in kit); belt/pouches/canteen/radio/knife = v7',")
rep("'models_v8': {}, 'assembled_kits': {}, 'cross_body_fit': {}, 'github_adapted': {}}",
    "'models_v8': {}, 'assembled_kits': {}, 'cross_body_fit': {}, 'github_adapted': {}, 'armband_training_variants': {}}")

# ---- build section: replace pads+watch+old armband with armband variants block ----
bs = src.index("    pad_centers = {}")
be = src.index("    # ---------- Assembled kits ----------")
new_build = '''    # ---------- Armband variants (retrained types) ----------
    def build_armband_variant(bod, kw):
        label_ = kw.pop('_label', 'armband')
        r_ua_, r_fa_ = bod.joint('R_UpperArm'), bod.joint('R_Forearm')
        span_ = min(0.48, (kw['width_cm'] + kw.get('peak_cm', 0.0) + 3.0) / 29.7)
        prof_ = G.band_profile_fixed(bod, r_ua_, r_fa_, 0.60, span_frac=span_, n_samples=5, max_rad=8.5, n_ang=72)
        best_ = None
        for gap_ in (0.38, 0.50, 0.62, 0.75, 0.90):
            parts_ = G.cloth_armband_parts(prof_, gap_cm=gap_, **kw)
            clr_ = B._parts_clearance(bod, [(s_, P_, U_) for _m, s_, P_, U_ in parts_], 'R_arm')
            best_ = (parts_, clr_, gap_)
            if clr_ >= 0.32:
                break
        parts_, clr_, gap_used_ = best_
        print(f"    armband {label_}: gap={gap_used_:.2f} clr={clr_:+.3f}")
        by_mat_ = {}
        for mat_, sub_, P_, U_ in parts_:
            bb_ = by_mat_.setdefault(mat_, G.MeshBuilder(f"{label_}_{mat_}", mat_))
            bb_.add_solid(P_, U_, bone='ValveBiped.Bip01_R_UpperArm', sub_name=sub_)
        return list(by_mat_.values())

    ARM_VARIANTS = [
        ('A_mp_classic', dict(width_cm=9.8, band_mat='armband_cloth', hem_mat='applique_white',
                              symbol='MP', symbol_mat='applique_white', closure='snaps')),
        ('B_medic', dict(width_cm=9.0, band_mat='armband_white', hem_mat='thread_grey',
                         symbol='cross', symbol_mat='patch_emblem', closure='velcro')),
        ('C_usmc_peak', dict(width_cm=8.6, peak_cm=4.2, band_mat='armband_red', hem_mat='applique_white',
                             symbol='diamond', symbol_mat='applique_white', symbol2_mat='armband_gold',
                             symbol_yoff=1.1, closure='velcro')),
        ('D_tactical_panel', dict(width_cm=7.6, band_mat='cordura_olive', hem_mat='neoprene_dark',
                                  symbol='MP', symbol_mat='reflective_grey', symbol_scale=0.75,
                                  closure='velcro', panel_mat='neoprene_dark')),
    ]
    variant_smds = {}
    for vlabel_, kw_ in ARM_VARIANTS:
        kw2_ = dict(kw_); kw2_['_label'] = vlabel_
        blds_ = build_armband_variant(body_off, kw2_)
        if vlabel_ == 'A_mp_classic':
            register_v8('armband_v8_R', blds_, 'R_arm')
        else:
            smd_v_ = B.combine_with_ref(ref, blds_)
            variant_smds[vlabel_] = smd_v_
            out_v_ = TRAIN / f'armband_{vlabel_}.smd'
            S.write_smd(out_v_, smd_v_)
            qa_v_ = G.run_strict_qa(smd_v_, body_surface=body_off, check_clearance=True, clearance_region='R_arm')
            qa_v_['file'] = str(out_v_)
            qa_report['armband_training_variants'][f'armband_{vlabel_}'] = qa_v_
            print(f"  [v8] armband_{vlabel_} (training) PASS={qa_v_['passed']} tris={qa_v_['tris']} nm={qa_v_['non_manifold_edges']} clr={qa_v_['clearance_min_cm']:+.3f}")

'''
src = src[:bs] + new_build + src[be:]

# field kit: only armband carried over
rep("for k in ['knee_pad_v8_R', 'knee_pad_v8_L', 'elbow_pad_v8_L', 'elbow_pad_v8_R', 'watch_v8', 'armband_v8_R']:",
    "for k in ['armband_v8_R']:")

# ---- cross-body block ----
xs = src.index("    # ---------- Cross-body male_07 / male_09 (fg/parade bodies; identical bodies in v16) ----------")
xe = src.index("    # ---------- GitHub adapted:")
new_cross = '''    # ---------- Cross-body fit male_07/09: belt + chosen armband rebuilt on each body ----------
    print("\\n=== Cross-body fit male_07 / male_09 ===")
    for tag, b_other in [('male_07_fg_parade', body_m07), ('male_09_fg_parade', body_m09)]:
        bl_o, bhw_o, _ = B.build_tactical_belt_v3(b_other, z_center=104.0, gap_cm=0.62, belt_w_cm=4.8, detail=True)
        ab_o = build_armband_variant(b_other, dict(ARM_VARIANTS[0][1], _label='A_mp_classic_x'))
        smd_o = B.combine_with_ref(b_other.smd, [bl_o, bhw_o] + ab_o)
        S.write_smd(MODELS / f'adapted_kit_{tag}_v8.smd', smd_o)
        q_b = G.run_strict_qa(B.combine_with_ref(b_other.smd, [bl_o, bhw_o]), body_surface=b_other, check_clearance=True, clearance_region='torso')
        q_a = G.run_strict_qa(B.combine_with_ref(b_other.smd, ab_o), body_surface=b_other, check_clearance=True, clearance_region='R_arm')
        qa_report['cross_body_fit'][tag] = {
            'belt_qa': {'passed': q_b['passed'], 'tris': q_b['tris'], 'clr_min_cm': q_b['clearance_min_cm']},
            'armband_qa': {'passed': q_a['passed'], 'tris': q_a['tris'], 'clr_min_cm': q_a['clearance_min_cm']},
            'adapted_smd': f'models/adapted_kit_{tag}_v8.smd'}
        print(f"  [X] {tag}: belt={q_b['clearance_min_cm']:+.3f} armband={q_a['clearance_min_cm']:+.3f}")

'''
src = src[:xs] + new_cross + src[xe:]

# GH: skip vostok watch (watches removed entirely)
rep("""        name = src_p.stem
        dst = ADAPT / src_p.name""",
"""        name = src_p.stem
        if name == 'gh_vostok_watch_on_male04':
            print('  [GH] gh_vostok_watch_on_male04 SKIPPED (user: watches removed entirely)')
            continue
        dst = ADAPT / src_p.name""")

# ---- Plate 2: armband variants ----
p2s = src.index("    # --- Plate 2:")
p2e = src.index("    # --- Plate 3:")
new_p2 = '''    # --- Plate 2: ARMBAND TRAINING VARIANTS (4 real types) ---
    cw, ch = 315, 300
    im2 = Image.new('RGB', (cw * 3 + 24, 96 + 4 * (ch + 28)), (22, 26, 33))
    dr2 = ImageDraw.Draw(im2)
    dr2.text((14, 10), "02. НАРУКАВНЫЕ ПОВЯЗКИ v8 — тренировка 4 реальных типов: плоская тканевая лента + пришитый знак", fill=(240, 244, 250), font=f_title)
    dr2.text((14, 38), "A в комплекте; B/C/D — тренировочные (armband_training/). Правая рука; знак смотрит наружу (-90°)", fill=(168, 188, 210), font=f_sub)
    for ci, cap in enumerate(["ИЗОЛЯЦИЯ СНАРУЖИ (знак)", "ИЗОЛЯЦИЯ ИЗНУТРИ (застёжка)", "НА ТЕЛЕ СБОКУ (-90°)"]):
        dr2.text((14 + ci * cw, 64), cap, fill=(208, 222, 240), font=f_lbl)
    var_caps = [
        ('A_mp_classic', "A: MP классика — тёмная лента 9.8 см, белые буквы MP аппликацией, кнопки сзади (В КОМПЛЕКТЕ)"),
        ('B_medic', "B: медик — белая лента 9.0 см, красный крест аппликацией, липучка сзади"),
        ('C_usmc_peak', "C: USMC duty — фигурный крой с пиком к плечу, ромб + полоса, липучка сбоку"),
        ('D_tactical_panel', "D: тактическая ID — оливковая лента 7.6 см, чёрная панель + MP светоотражатель"),
    ]
    var_smds = {'A_mp_classic': built['armband_v8_R']['smd']}
    var_smds.update(variant_smds)
    for ri, (vlab_, vcap_) in enumerate(var_caps):
        y0 = 92 + ri * (ch + 28)
        a_var = B.smd_dict_to_arrays(var_smds[vlab_], tex_imgs)
        P_var = pts_of_smd(var_smds[vlab_])
        t_iso_f = B.render_scene_ortho([a_var], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.90)
        t_iso_b = B.render_scene_ortho([a_var], 90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.90)
        b_s = focus_bounds(P_var, -90, 6, 6.0)
        t_on_s = B.render_scene_ortho([arr_body, a_var], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), bounds_override=b_s)
        im2.paste(t_iso_f, (10, y0)); im2.paste(t_iso_b, (10 + cw, y0)); im2.paste(t_on_s, (10 + 2 * cw, y0))
        dr2.text((12, y0 + ch + 4), vcap_, fill=(190, 206, 224), font=f_sm)
    im2.save(PREV / '02_armband_variants_v8.jpg', quality=94)
    print("  Saved 02")

'''
src = src[:p2s] + new_p2 + src[p2e:]

# ---- Plate 4: knife only ----
p4s = src.index("    # --- Plate 4:")
p4e = src.index("    # --- Plate 5:")
new_p4 = '''    # --- Plate 4: MICRO-DETAIL MACRO — bayonet-knife assembly (watch removed per user) ---
    cw4, ch4 = 330, 420
    im4 = Image.new('RGB', (cw4 * 4 + 24, 92 + ch4 + 30), (22, 26, 33))
    dr4 = ImageDraw.Draw(im4)
    dr4.text((14, 10), "04. МИКРОДЕТАЛИ НОЖА v8 — штык-нож в ножнах крупным планом (часы убраны по заданию пользователя)", fill=(240, 244, 250), font=f_title)
    dr4.text((14, 38), "FRONT / 3-4 / BACK изоляция + на теле у ремня: строчки, заклёпки, оковка устья, штифты рукояти, защёлка", fill=(168, 188, 210), font=f_sub)
    knife_tiles = [("FRONT: строчки по ребру/кромкам, заклёпки, оковка", -42, 10),
                   ("3/4: оковка устья, кольцо гарды, штифты, кнопка", 13, 18),
                   ("BACK: заклёпки подвеса, шлёвки, кольцо гарды", 138, 10)]
    P_kPts = pts_of_smd(built['field_knife_sheath_v8']['smd'])
    for ci_, (cap_, az_, el_) in enumerate(knife_tiles):
        _b = focus_bounds(P_kPts, az_, el_, 2.0)
        _uc = 0.5 * (_b[0] + _b[1]); _vs = _b[3] - _b[2]
        _hu = 0.5 * _vs * ((cw4 - 10) / (ch4 - 24))
        bnd_ = (_uc - _hu, _uc + _hu, _b[2], _b[3])
        tile_ = B.render_scene_ortho([arr['field_knife_sheath_v8']], az_, el_, (cw4 - 10, ch4 - 24), ss=2, bg=(28, 33, 42), pad_frac=0.90, bounds_override=bnd_)
        im4.paste(tile_, (10 + ci_ * cw4, 64))
        dr4.text((12 + ci_ * cw4, 64 + ch4 + 2), cap_, fill=(208, 222, 240), font=f_sm)
    _b4 = focus_bounds(P_kPts, 76, 12, 12.0)
    tile_on = B.render_scene_ortho([arr_body, arr['tactical_belt_v8'], arr['field_knife_sheath_v8']], 76, 12, (cw4 - 10, ch4 - 24), ss=2, bg=(28, 33, 42), bounds_override=_b4)
    im4.paste(tile_on, (10 + 3 * cw4, 64))
    dr4.text((12 + 3 * cw4, 64 + ch4 + 2), "НА ТЕЛЕ: ножна на ремне сбоку-сзади", fill=(208, 222, 240), font=f_sm)
    im4.save(PREV / '04_knife_microdetail_v8.jpg', quality=94)
    print("  Saved 04")

'''
src = src[:p4s] + new_p4 + src[p4e:]

# ---- Plate 5: chosen armband on body, all sides (closure logic) ----
p5s = src.index("    # --- Plate 5:")
p5e = src.index("    # --- Plate 6:")
new_p5 = '''    # --- Plate 5: chosen armband (A) on body from all sides + closure ---
    cw6, ch6 = 330, 380
    im6 = Image.new('RGB', (cw6 * 4 + 24, 92 + ch6 + 30), (22, 26, 33))
    dr6 = ImageDraw.Draw(im6)
    dr6.text((14, 10), "05. ПОВЯЗКА v8 (A MP) НА ТЕЛЕ — знак наружу, застёжка-кнопки сзади-внутри, посадка по руке", fill=(240, 244, 250), font=f_title)
    dr6.text((14, 38), "Плоская тканевая лента по истинной окружности плеча (t=0.60), строчка по кромкам, аппликация MP по кривизне", fill=(168, 188, 210), font=f_sub)
    a_ab = arr['armband_v8_R']
    P_ab = pts_of_smd(built['armband_v8_R']['smd'])
    for ci, (cap5_, az5_, el5_) in enumerate([
            ("СБОКУ СНАРУЖИ (-90°): MP читается", -90, 6),
            ("3/4 СПЕРЕДИ (+38°)", 38, 10),
            ("СЗАДИ (180°): застёжка и кнопки", 180, 6),
            ("СПЕРЕДИ (0°)", 0, 6)]):
        bnd5_ = focus_bounds(P_ab, az5_, el5_, 7.0)
        tile5_ = B.render_scene_ortho([arr_body, a_ab], az5_, el5_, (cw6 - 10, ch6 - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd5_)
        im6.paste(tile5_, (10 + ci * cw6, 64))
        dr6.text((12 + ci * cw6, 64 + ch6 + 2), cap5_, fill=(208, 222, 240), font=f_sm)
    im6.save(PREV / '05_armband_onbody_v8.jpg', quality=94)
    print("  Saved 05")

'''
src = src[:p5s] + new_p5 + src[p5e:]

rep("Комплекты: office/field nm=0 (см. qa_and_calculations.json). GitHub-адаптации: см. github_adapted/. v8: щитки Alta (plate 02/05), микродетали ножа/часов — как в v5 (plate 04).",
    "Комплекты: office/field nm=0 (см. qa_and_calculations.json). GitHub-адаптации: см. github_adapted/ (без часов). v8: щитков и часов НЕТ (убраны по заданию); повязка — 4 тренировочных типа (plate 02), в комплекте A MP; микродетали ножа (plate 04).")

pathlib.Path('scripts/build_training_gear_v8.py').write_text(src)
print('v8 script written')
