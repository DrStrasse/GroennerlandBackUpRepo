"""One-shot: derive scripts/build_training_gear_v9.py from the v8 script.

v9 per user: armbands in EXACT correspondence (materials, sizes, parameters) - v8 was
'crude sketches'. Regulation specs: MP brassard 4in wide, MP letters 2.5in, dark blue wool,
bottom edge 2in above elbow (AR 670-1 21-30); medic WWII white cotton, 3in felt cross,
back seam + 2in safety pins; USMC duty 200D nylon, 9in high at peak, 2x2in emblem, 2 velcro;
tactical ID elastic 2.5in, panel 8.3x4.6cm, MP letters 1-5/16in. Felt applique = swept ribbons.
Pads/watch remain removed (v8 decision unchanged).
"""
import pathlib

src = pathlib.Path('scripts/build_training_gear_v8.py').read_text()
i1 = src.index('"""') + 3
i2 = src.index('"""', i1)
doc = '''Build training_gear_v9/ — armbands rebuilt to EXACT regulation specifications.

User (2026-12-25, on v8): "Повязки - делай в точном соответствии, материалы, размеры,
параметры. Пока у тебя глухие, сухие наброски, огрызки. Слишком топорно."

v9 armbands (geomlib.cloth_armband_parts v9 + make_band_material):
- A MP regulation: dark-blue WOOL band 4in (10.16cm) wide, white felt MP applique
  2.5in (6.35cm) high, bottom edge 2in above elbow (t_center 0.658), 4 buttons (modified
  pattern) at back. In kit.
- B Medic WWII: white cotton twill 10.2cm, one-piece RED FELT cross 3in (7.62cm),
  back vertical seam + two 2in safety pins. Training.
- C USMC duty: crimson 200-DENIER NYLON, 9in (22.9cm) high at peak / 5in sides,
  gold-embroidered 2x2in emblem field + GUIDE billet letters, 2 adjustable velcro. Training.
- D Tactical ID: olive ELASTIC webbing 2.5in (6.35cm), 8.3x4.6cm hook panel,
  reflective MP letters 1-5/16in (3.33cm, subdued spec), velcro closure. Training.
Materials are dedicated band cloths (fine weave at physical pitch + dashed hem stitch
lines in diffuse/normal). Applique is swept felt RIBBON geometry bent onto the arm -
no segmented boxes, no geometry stitch dashes. Pads and watch stay REMOVED (v8).
Prototype study: scripts/study_armbands_v9.py (/tmp/armband9).
'''
src = src[:i1] + doc + src[i2:]
src = src.replace('v8', 'v9')

def rep(old, new, n=1):
    global src
    assert src.count(old) == n, (src.count(old), old[:90])
    src = src.replace(old, new)

# ---- materials block ----
ms = src.index("    for _nm, _rgb, _style, _seed in [")
me = src.index("    tex_imgs = B.load_tex_images(mats_meta)")
new_mats = '''    mats_meta['armband_wool_navy'] = G.make_band_material(TEX, 'armband_wool_navy', (35, 44, 74), stitch_rgb=(196, 190, 174), seed=201)
    mats_meta['armband_cotton_white'] = G.make_band_material(TEX, 'armband_cotton_white', (233, 227, 211), stitch_rgb=(154, 148, 132), seed=211, weave_y=16.0)
    mats_meta['armband_nylon_crimson'] = G.make_band_material(TEX, 'armband_nylon_crimson', (142, 26, 44), stitch_rgb=(112, 42, 54), seed=219, weave_x=3.0, weave_y=11.0)
    mats_meta['armband_elastic_olive'] = G.make_band_material(TEX, 'armband_elastic_olive', (74, 78, 58), stitch_rgb=(58, 61, 44), seed=223, weave_y=9.0)
    mats_meta['applique_white'] = G.make_band_material(TEX, 'applique_white', (238, 234, 222), stitch_strength=0.0, seed=229)
    mats_meta['felt_red'] = G.make_band_material(TEX, 'felt_red', (168, 38, 32), stitch_strength=0.0, seed=227, phong_exp=8)
    mats_meta['embroidery_gold'] = G.make_band_material(TEX, 'embroidery_gold', (201, 162, 39), stitch_strength=0.0, seed=233, phong_exp=34, phong_boost=0.8)
    mats_meta['reflective_grey'] = G.make_material_textures(TEX, 'reflective_grey', (158, 164, 170), style='polymer', size=512, seed=127)
    mats_meta['thread_grey'] = G.make_material_textures(TEX, 'thread_grey', (150, 150, 148), style='cordura', size=512, seed=113)
    # watches removed entirely (user): delete dial texture files, drop from library
    for _f in mats_meta.pop('dial_enamel', {}).values():
        try:
            Path(_f).unlink()
        except OSError:
            pass
'''
src = src[:ms] + new_mats + src[me:]

rep("'base': 'v9: pads+watch removed per user; armband retrained (4 variants, A in kit); belt/pouches/canteen/radio/knife = v7',",
    "'base': 'v9: armbands exact-spec (A MP regulation in kit, B medic / C USMC / D tactical training); pads+watch removed; belt items = v7',")

# ---- armband build section ----
bs = src.index("    # ---------- Armband variants (retrained types) ----------")
be = src.index("    # ---------- Assembled kits ----------")
new_build = '''    # ---------- Armband variants (exact regulation specs, retrained types) ----------
    def build_armband_variant(bod, kw):
        label_ = kw.pop('_label', 'armband')
        t_center_ = kw.pop('_t_center', 0.60)
        n_samp_ = kw.pop('_samples', 5)
        r_ua_, r_fa_ = bod.joint('R_UpperArm'), bod.joint('R_Forearm')
        total_h_ = kw['width_cm'] + kw.get('peak_cm', 0.0)
        span_ = kw.pop('_span', min(0.60, (total_h_ + 3.0) / 29.7))
        prof_ = G.band_profile_fixed(bod, r_ua_, r_fa_, t_center_, span_frac=span_, n_samples=n_samp_, max_rad=9.0, n_ang=72)
        best_ = None
        for gap_ in (0.30, 0.42, 0.55, 0.70, 0.90, 1.10):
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
        ('A_mp_regulation', dict(width_cm=10.16, thick_cm=0.16, band_mat='armband_wool_navy',
                                 symbol='MP', symbol_mat='applique_white', closure='snaps',
                                 _t_center=0.658, _samples=6)),
        ('B_medic_wwii', dict(width_cm=10.2, thick_cm=0.18, band_mat='armband_cotton_white',
                             symbol='cross', symbol_mat='felt_red', closure='pins',
                             seam_back=True, safety_pins=2, _t_center=0.657, _samples=6)),
        ('C_usmc_duty', dict(width_cm=12.7, peak_cm=10.2, thick_cm=0.14, band_mat='armband_nylon_crimson',
                             symbol='diamond', symbol_mat='embroidery_gold', symbol2_mat='embroidery_gold',
                             symbol_yoff=5.5, closure='velcro2', _t_center=0.68, _samples=9, _span=1.10)),
        ('D_tactical_id', dict(width_cm=6.35, thick_cm=0.14, band_mat='armband_elastic_olive',
                               symbol='MP', symbol_mat='reflective_grey',
                               closure='velcro', panel_mat='neoprene_dark', _t_center=0.58, _samples=5)),
    ]
    variant_smds = {}
    for vlabel_, kw_ in ARM_VARIANTS:
        kw2_ = dict(kw_); kw2_['_label'] = vlabel_
        blds_ = build_armband_variant(body_off, kw2_)
        if vlabel_ == 'A_mp_regulation':
            register_v9('armband_v9_R', blds_, 'R_arm')
        else:
            smd_v_ = B.combine_with_ref(ref, blds_)
            variant_smds[vlabel_] = smd_v_
            out_v_ = TRAIN / f'armband_{vlabel_}.smd'
            S.write_smd(out_v_, smd_v_)
            qa_v_ = G.run_strict_qa(smd_v_, body_surface=body_off, check_clearance=True, clearance_region='R_arm')
            qa_v_['file'] = str(out_v_)
            qa_report['armband_training_variants'][f'armband_{vlabel_}'] = qa_v_
            print(f"  [v9] armband_{vlabel_} (training) PASS={qa_v_['passed']} tris={qa_v_['tris']} nm={qa_v_['non_manifold_edges']} clr={qa_v_['clearance_min_cm']:+.3f}")

'''
src = src[:bs] + new_build + src[be:]

# cross-body label (cosmetic, catches renamed variant name below)
rep("dict(ARM_VARIANTS[0][1], _label='A_mp_classic_x')", "dict(ARM_VARIANTS[0][1], _label='A_mp_regulation_x')")

# plate 2 variant keys + captions
rep("""    var_caps = [
        ('A_mp_classic', "A: MP классика — тёмная лента 9.8 см, белые буквы MP аппликацией, кнопки сзади (В КОМПЛЕКТЕ)"),
        ('B_medic', "B: медик — белая лента 9.0 см, красный крест аппликацией, липучка сзади"),
        ('C_usmc_peak', "C: USMC duty — фигурный крой с пиком к плечу, ромб + полоса, липучка сбоку"),
        ('D_tactical_panel', "D: тактическая ID — оливковая лента 7.6 см, чёрная панель + MP светоотражатель"),
    ]
    var_smds = {'A_mp_classic': built['armband_v9_R']['smd']}""",
"""    var_caps = [
        ('A_mp_regulation', "A: MP regulation — сукно 10.16см (4in), фетровые MP 6.35см (2.5in), 4 кнопки (В КОМПЛЕКТЕ)"),
        ('B_medic_wwii', "B: медик WWII — белый хлопок 10.2см, фетровый крест 7.62см, шов + 2 булавки 5см"),
        ('C_usmc_duty', "C: USMC duty — нейлон 200D 22.9см с пиком, эмблема 5.08см + GUIDE, 2 липучки"),
        ('D_tactical_id', "D: tactical ID — эластик 6.35см, панель 8.3x4.6см, MP 3.33см светоотражатель"),
    ]
    var_smds = {'A_mp_regulation': built['armband_v9_R']['smd']}""")
rep('dr2.text((14, 10), "02. НАРУКАВНЫЕ ПОВЯЗКИ v9 — тренировка 4 реальных типов: плоская тканевая лента + пришитый знак", fill=(240, 244, 250), font=f_title)',
    'dr2.text((14, 10), "02. НАРУКАВНЫЕ ПОВЯЗКИ v9 ПО ТОЧНЫМ ТТХ — размеры/материалы/параметры реальных изделий (AR 670-1, 200D, фетр)", fill=(240, 244, 250), font=f_title)')
rep('dr2.text((14, 38), "A в комплекте; B/C/D — тренировочные (armband_training/). Правая рука; знак смотрит наружу (-90°)", fill=(168, 188, 210), font=f_sub)',
    'dr2.text((14, 38), "A в комплекте; B/C/D — тренировочные (armband_training/). Знак наружу; нижний край A/B — в 2in над локтем (AR 670-1)", fill=(168, 188, 210), font=f_sub)')
# plate 5 subtitle
rep('dr6.text((14, 38), "Плоская тканевая лента по истинной окружности плеча (t=0.60), строчка по кромкам, аппликация MP по кривизне", fill=(168, 188, 210), font=f_sub)',
    'dr6.text((14, 38), "Сукно 4in по истинной окружности плеча, фетровая аппликация MP 2.5in по кривизне, строчка в ткани по кромкам", fill=(168, 188, 210), font=f_sub)')
rep("Комплекты: office/field nm=0 (см. qa_and_calculations.json). GitHub-адаптации: см. github_adapted/ (без часов). v9: щитков и часов НЕТ (убраны по заданию); повязка — 4 тренировочных типа (plate 02), в комплекте A MP; микродетали ножа (plate 04).",
    "Комплекты: office/field nm=0 (см. qa_and_calculations.json). GitHub-адаптации: см. github_adapted/ (без часов). v9: повязки по точным ТТХ (plate 02/05); щитков и часов НЕТ; микродетали ножа (plate 04).")

pathlib.Path('scripts/build_training_gear_v9.py').write_text(src)
print('v9 script written')
