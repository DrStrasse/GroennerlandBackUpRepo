"""Build training_gear_v7/ — elbow pads REWORKED from scratch (user rejected v7 elbows).

User QA (2026-12-25, on v7 plate 02): "Налокотники я всё таки бракую. Перерабатывай,
тренируйся, делай по новой. Ужасно." Knee pads v7 accepted (unchanged in v7 except
triangle tabs seated 0.12cm deeper into straps).

Elbow study (reference_study/STUDY_ELBOW_RU.md): real elbow pads differ from knee pads.
Cap is a WIDE OVAL (wider around arm than along it), moulded curved around the arm,
pocket-STITCHED to the body (Alta360 / US issue) — no steel grommet dots. Body is
SHORT (~11cm total) with narrow margins above/below cap. Straps are wide elastic
rings at the body edges (hook&loop), not knee AltaLok triangles, not 6cm away.

v7 elbow (alta_style + elbow params in sculpted_limb_pad):
- oval cap 11.4 x 8.8cm, depth 1.5, WRAPPED around arm (alta_cup_wrap_cm=6.5),
  rim bead + pocket stitch dashes on cap face (alta_grommet_spec='none').
- shorter body: sections dist 3.1 / width 4.6, sleeve width 3.6 gap 0.48,
  sector arc +-106deg, NO side gussets (they spiked out on the small arm).
- straps: full elastic rings at body edges (alta_strap_full_ring), 3.4/2.8cm,
  slices t=0.87/0.13 close to the joint; front segment tucks under foam sections.
Bug found+fixed en route: wrapped backing layers clamped to one plane gave 18
non-manifold edges (per-layer epsilon in clamp). Knee alta unchanged (10048 tris).
"""
import math, json, hashlib, shutil
from pathlib import Path
import sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

sys.path.insert(0, str(Path(__file__).parent))
import smd_io_v26 as S
import smd_geomlib as G
import build_training_gear_v3 as B

ROOT = Path('.')
OUT = Path('training_gear_v7')
PREV = OUT / 'previews'
TEX = OUT / 'materials'
MODELS = OUT / 'models'
LODS = OUT / 'models' / 'lods'
ADAPT = OUT / 'github_adapted'
for d in (OUT, PREV, TEX, MODELS, LODS, ADAPT):
    d.mkdir(parents=True, exist_ok=True)

SU_CM = 2.54
USER_HOLSTER_PATH = Path('source_assets/user_holster/holster.smd')


def focus_bounds(pts_cm, az_deg, el_deg, pad_cm):
    """Orthographic bounds (u_min,u_max,v_min,v_max) around pts for given camera (v3 convention)."""
    a, e = math.radians(az_deg), math.radians(el_deg)
    cam = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    fwd = -cam
    right = np.cross(fwd, [0.0, 0.0, 1.0])
    n = np.linalg.norm(right)
    right = right / n if n > 1e-9 else np.array([1.0, 0.0, 0.0])
    up = np.cross(right, fwd); up /= max(np.linalg.norm(up), 1e-9)
    P = np.asarray(pts_cm, dtype=np.float64).reshape(-1, 3)
    u, v = P @ right, P @ up
    return (float(u.min()) - pad_cm, float(u.max()) + pad_cm, float(v.min()) - pad_cm, float(v.max()) + pad_cm)


def pts_of_smd(smd_d):
    return np.array([[[float(v[1]), float(v[2]), float(v[3])] for v in t[1]] for t in smd_d['triangles']], dtype=np.float64) * SU_CM


def get_font(size=14, bold=False):
    paths = ['/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',
             '/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf']
    for p in paths:
        try:
            return ImageFont.truetype(p, size)
        except Exception:
            pass
    return ImageFont.load_default()


def main():
    print("=== Building training_gear_v7/ (connection-logic refinement, 1 SU = 2.54 cm) ===")
    mats_meta = B.make_special_textures(TEX)
    tex_imgs = B.load_tex_images(mats_meta)
    print(f"Materials: {len(mats_meta)} PBR sets.")

    body_off = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
    body_fld = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/field/body.smd')
    body_m07 = G.BodySurface('compile/v16/modelsrc/humans/male_07/fg/parade/body.smd')
    body_m09 = G.BodySurface('compile/v16/modelsrc/humans/male_09/fg/parade/body.smd')
    holster_smd = S.read_smd(USER_HOLSTER_PATH)
    holster_cm = pts_of_smd(holster_smd)
    print("Bodies loaded. USER HOLSTER read-only for collision distance.")

    qa_report = {'scale': '1 SU = 2.54 cm',
                 'base': 'v6 unchanged except elbow pads reworked (wide oval wrapped stitched cap, short body, edge ring straps)',
                 'protected_user_holster': {'sha256': hashlib.sha256(USER_HOLSTER_PATH.read_bytes()).hexdigest(),
                                            'tris': len(holster_smd['triangles']), 'policy': 'READ-ONLY canonical'},
                 'models_v7': {}, 'assembled_kits': {}, 'cross_body_fit': {}, 'github_adapted': {}}
    ref = body_off.smd
    built = {}

    def register_v7(name, builders, region, check_holster=False, ref_smd=None, body=None):
        ref_s = ref_smd or ref
        bod = body or body_off
        smd_d = B.combine_with_ref(ref_s, builders)
        out_smd = MODELS / f'{name}.smd'
        S.write_smd(out_smd, smd_d)
        qa = G.run_strict_qa(smd_d, body_surface=bod, check_clearance=True,
                             ref_tris_cm=(holster_cm if check_holster else None), clearance_region=region)
        qa['file'] = str(out_smd)
        lod_info = {}
        for lod_k, frac in [('lod1', 0.45), ('lod2', 0.20)]:
            if len(builders) == 1:
                ld = builders[0].make_lod(max(120, int(qa['tris'] * frac)), ref_s)
            else:
                ld_tris = []
                for b in builders:
                    ld_b = b.make_lod(max(60, int(len(b.array_p()) * frac)), ref_s)
                    ld_tris.extend(ld_b['triangles'])
                ld = {'nodes': dict(ref_s['nodes']), 'frames': dict(ref_s['frames']), 'triangles': ld_tris}
            lp = LODS / f'{name}_{lod_k}.smd'
            S.write_smd(lp, ld)
            lod_info[lod_k] = {'file': str(lp), 'tris': len(ld['triangles'])}
        qa['lods'] = lod_info
        qa_report['models_v7'][name] = qa
        built[name] = {'smd': smd_d, 'builders': builders, 'qa': qa}
        h = f" d_hol={qa['min_dist_to_user_holster_cm']:.2f}" if qa['min_dist_to_user_holster_cm'] is not None else ""
        print(f"  [v7] {name:24s} PASS={str(qa['passed']):5s} tris={qa['tris']:4d} nm={qa['non_manifold_edges']} bnd={qa['boundary_edges']} deg={qa['degenerate_tris']} vol={qa['volume_cm3']:+7.1f} clr={qa['clearance_min_cm']:+.3f}{h}")
        return smd_d, qa

    # ---------- Build all models on male_04/army/office (v7: knee v6, elbow reworked, rest = v5) ----------
    belt_l, belt_hw, sl_belt = B.build_tactical_belt_v3(body_off, z_center=104.0, gap_cm=0.70, belt_w_cm=4.8, detail=True)
    register_v7('tactical_belt_v7', [belt_l, belt_hw], 'torso', check_holster=True)

    pl_c, pl_hw, c_pl = B.build_utility_pouch_v3(body_off, sl_belt, ang_deg=-40.0, z_cm=101.2, size_wdh=(10.2, 5.4, 12.6), min_clr=1.40, detail=True)
    register_v7('utility_pouch_v7_L', [pl_c, pl_hw], 'torso', check_holster=True)
    pr_c, pr_hw, c_pr = B.build_utility_pouch_v3(body_off, sl_belt, ang_deg=58.0, z_cm=101.2, size_wdh=(10.2, 5.4, 12.6), min_clr=1.40, detail=True)
    register_v7('utility_pouch_v7_R', [pr_c, pr_hw], 'torso', check_holster=True)

    can_f, can_h, c_can = B.build_canteen_v3(body_off, sl_belt, ang_deg=128.0, z_cm=100.5, min_clr=0.55, detail=True)
    register_v7('canteen_v7', [can_f, can_h], 'torso', check_holster=True)

    rad_b, rad_h, rad_s, c_rad = B.build_tactical_radio_v3(body_off, sl_belt, ang_deg=14.0, z_cm=103.8, min_clr=0.55, detail=True)
    register_v7('tactical_radio_v7', [rad_b, rad_h, rad_s], 'torso', check_holster=True)

    kn_sh, kn_gr, kn_st, c_knf = B.build_field_knife_sheath_v3(body_off, sl_belt, ang_deg=-132.0, z_cm=99.8, cant_rad=0.22, min_clr=0.55, detail=True)
    register_v7('field_knife_sheath_v7', [kn_sh, kn_gr, kn_st], 'torso', check_holster=True)

    pad_centers = {}
    for side in ('R', 'L'):
        kc, knn, ks, slk, kr = B.build_knee_pad_v3(body_off, side=side, detail=True, alta_style=True)
        register_v7(f'knee_pad_v7_{side}', [kc, knn, ks, kr], f'{side}_leg')
        pad_centers[f'knee_{side}'] = np.asarray(slk['ctr'])
    for side in ('L', 'R'):
        ec, enn, es, elp, er = B.build_elbow_pad_v3(body_off, side=side, detail=True, alta_style=True)
        register_v7(f'elbow_pad_v7_{side}', [ec, enn, es, er], f'{side}_arm')
        pad_centers[f'elbow_{side}'] = body_off.joint(f'{side}_Forearm')

    w_l, w_c, w_d, _ = B.build_watch_v3(body_off, detail=True)
    register_v7('watch_v7', [w_l, w_c, w_d], 'L_arm')

    ab_c, ab_p, _ = B.build_armband_v3(body_off)
    register_v7('armband_v7_R', [ab_c, ab_p], 'R_arm')

    # ---------- Assembled kits ----------
    print("\n=== Assembled kits (office / field-parametric) ===")
    all_b = []
    for v in built.values():
        all_b.extend(v['builders'])
    smd_off_kit = B.combine_with_ref(ref, all_b)
    S.write_smd(MODELS / 'assembled_male04_office_full_kit_v7.smd', smd_off_kit)
    qa_ok = G.run_strict_qa(smd_off_kit, body_surface=body_off, check_clearance=False, ref_tris_cm=holster_cm)
    qa_report['assembled_kits']['male04_office_full_kit_v7'] = qa_ok
    print(f"  [KIT-office] tris={qa_ok['tris']} nm={qa_ok['non_manifold_edges']} deg={qa_ok['degenerate_tris']} d_hol={qa_ok['min_dist_to_user_holster_cm']:.2f}")

    # Field kit: rebuild belt-gear parametrically on the field body (fuller tunic), pads/watch/armband same skeleton
    bf_l, bf_hw, sl_belt_f = B.build_tactical_belt_v3(body_fld, z_center=104.0, gap_cm=0.85, belt_w_cm=4.8, detail=True)
    fp_c, fp_hw, _ = B.build_utility_pouch_v3(body_fld, sl_belt_f, ang_deg=-40.0, z_cm=101.2, size_wdh=(10.2, 5.4, 12.6), min_clr=1.55, detail=True)
    fpr_c, fpr_hw, _ = B.build_utility_pouch_v3(body_fld, sl_belt_f, ang_deg=58.0, z_cm=101.2, size_wdh=(10.2, 5.4, 12.6), min_clr=1.55, detail=True)
    fc_f, fc_h, _ = B.build_canteen_v3(body_fld, sl_belt_f, ang_deg=128.0, z_cm=100.5, min_clr=0.70, detail=True)
    fr_b, fr_h, fr_s, _ = B.build_tactical_radio_v3(body_fld, sl_belt_f, ang_deg=14.0, z_cm=103.8, min_clr=0.70, detail=True)
    fk_sh, fk_gr, fk_st, _ = B.build_field_knife_sheath_v3(body_fld, sl_belt_f, ang_deg=-132.0, z_cm=99.8, cant_rad=0.22, min_clr=0.70, detail=True)
    fld_builders = [bf_l, bf_hw, fp_c, fp_hw, fpr_c, fpr_hw, fc_f, fc_h, fr_b, fr_h, fr_s, fk_sh, fk_gr, fk_st]
    for k in ['knee_pad_v7_R', 'knee_pad_v7_L', 'elbow_pad_v7_L', 'elbow_pad_v7_R', 'watch_v7', 'armband_v7_R']:
        fld_builders.extend(built[k]['builders'])
    smd_fld_kit = B.combine_with_ref(body_fld.smd, fld_builders)
    S.write_smd(MODELS / 'assembled_male04_field_full_kit_v7.smd', smd_fld_kit)
    qa_fk = G.run_strict_qa(smd_fld_kit, body_surface=body_fld, check_clearance=False, ref_tris_cm=holster_cm)
    qa_report['assembled_kits']['male04_field_full_kit_v7'] = qa_fk
    print(f"  [KIT-field ] tris={qa_fk['tris']} nm={qa_fk['non_manifold_edges']} deg={qa_fk['degenerate_tris']} d_hol={qa_fk['min_dist_to_user_holster_cm']:.2f}")

    # ---------- Cross-body male_07 / male_09 (fg/parade bodies; identical bodies in v16) ----------
    print("\n=== Cross-body fit male_07 / male_09 ===")
    for tag, b_other in [('male_07_fg_parade', body_m07), ('male_09_fg_parade', body_m09)]:
        bl_o, bhw_o, _ = B.build_tactical_belt_v3(b_other, z_center=104.0, gap_cm=0.62, belt_w_cm=4.8, detail=True)
        kc_o, kn_o, ks_o, _, kr_o = B.build_knee_pad_v3(b_other, side='R', detail=True, alta_style=True)
        wl_o, wc_o, wd_o, _ = B.build_watch_v3(b_other, detail=True)
        smd_o = B.combine_with_ref(b_other.smd, [bl_o, bhw_o, kc_o, kn_o, ks_o, kr_o, wl_o, wc_o, wd_o])
        S.write_smd(MODELS / f'adapted_kit_{tag}_v7.smd', smd_o)
        q_b = G.run_strict_qa(B.combine_with_ref(b_other.smd, [bl_o, bhw_o]), body_surface=b_other, check_clearance=True, clearance_region='torso')
        q_k = G.run_strict_qa(B.combine_with_ref(b_other.smd, [kc_o, kn_o, ks_o, kr_o]), body_surface=b_other, check_clearance=True, clearance_region='R_leg')
        q_w = G.run_strict_qa(B.combine_with_ref(b_other.smd, [wl_o, wc_o, wd_o]), body_surface=b_other, check_clearance=True, clearance_region='L_arm')
        qa_report['cross_body_fit'][tag] = {
            'belt_qa': {'passed': q_b['passed'], 'tris': q_b['tris'], 'clr_min_cm': q_b['clearance_min_cm']},
            'knee_R_qa': {'passed': q_k['passed'], 'tris': q_k['tris'], 'clr_min_cm': q_k['clearance_min_cm']},
            'watch_qa': {'passed': q_w['passed'], 'tris': q_w['tris'], 'clr_min_cm': q_w['clearance_min_cm']},
            'adapted_smd': f'models/adapted_kit_{tag}_v7.smd'}
        print(f"  [X] {tag}: belt={q_b['clearance_min_cm']:+.3f} knee={q_k['clearance_min_cm']:+.3f} watch={q_w['clearance_min_cm']:+.3f}")

    # ---------- GitHub adapted: carry over v3 transfers (geometry unchanged), re-QA ----------
    print("\n=== GitHub adapted (carried from v4, re-QA) ===")
    gh_regions = {'gh_officer_gear_on_male04': 'torso', 'gh_mp_armband_on_male04': 'R_arm',
                  'gh_vostok_watch_on_male04': 'L_arm', 'gh_eq_radio_6b5_on_male04': 'torso',
                  'gh_uss_magazines_on_male04': 'torso', 'gh_ammo_pouch_on_male04': 'torso',
                  'gh_bms_gasmask_on_male04': 'all', 'gh_cap_black_on_male04': 'all'}
    gh_render = []
    for src_p in sorted(Path('training_gear_v5/github_adapted').glob('*.smd')):
        name = src_p.stem
        dst = ADAPT / src_p.name
        shutil.copyfile(src_p, dst)
        d = S.read_smd(dst)
        q = G.run_strict_qa(d, body_surface=body_off, check_clearance=True, clearance_region=gh_regions.get(name, 'all'))
        if name in ('gh_bms_gasmask_on_male04', 'gh_cap_black_on_male04'):
            P = pts_of_smd(d).reshape(-1, 3)
            ud = G.point_to_mesh_unsigned_dist(np.unique(np.round(P, 3), axis=0), body_off.tris_all)
            q['clearance_signed_cm'] = q['clearance_min_cm']
            q['clearance_min_cm'] = round(float(ud.min()), 3)
            q['clearance_metric'] = 'unsigned surface distance (signed unreliable near head)'
        q['file'] = str(dst)
        qa_report['github_adapted'][name] = q
        gh_render.append((name, d, q))
        print(f"  [GH] {name:28s} tris={q['tris']:5d} nm={q['non_manifold_edges']:4d} clr={q['clearance_min_cm']:+.3f}")

    (OUT / 'qa_and_calculations.json').write_text(json.dumps(qa_report, indent=2, ensure_ascii=False))
    print("\nSaved training_gear_v7/qa_and_calculations.json")

    # ================= RENDER PLATES =================
    print("\n=== Rendering v7 plates ===")
    f_title, f_sub, f_lbl, f_sm = get_font(18, True), get_font(13), get_font(12, True), get_font(11)
    body_col = {'_default': (92, 102, 118), 'tex_00': (92, 102, 118), 'tex_01': (176, 146, 124)}
    body_col_f = {'_default': (104, 116, 92), 'tex_00': (104, 116, 92), 'tex_01': (176, 146, 124)}
    arr_body = B.smd_dict_to_arrays(body_off.smd, {}, body_col)
    arr_head = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_04/army/office/head.smd'), {}, (172, 144, 122))
    arr_hol = B.smd_dict_to_arrays(holster_smd, {}, (62, 52, 44))
    arr_kit = B.smd_dict_to_arrays(smd_off_kit, tex_imgs)
    arr = {k: B.smd_dict_to_arrays(v['smd'], tex_imgs) for k, v in built.items()}

    # --- Plate 1: hero turnaround office ---
    pw, ph = 380, 560
    im1 = Image.new('RGB', (pw * 4 + 30, ph + 84), (22, 26, 33))
    dr1 = ImageDraw.Draw(im1)
    dr1.text((16, 12), "01. HERO TURNAROUND v7 — male_04/army/office + training_gear_v7 + каноническая USER HOLSTER", fill=(238, 242, 248), font=f_title)
    for vi, (cap, az, el) in enumerate([("FRONT (az=0°, el=4°)", 0, 4), ("3/4 FRONT (az=+38°, el=14°)", 38, 14),
                                        ("RIGHT SIDE (az=-90°, USER HOLSTER)", -90, 4), ("3/4 BACK (az=+148°, el=10°)", 148, 10)]):
        tile = B.render_scene_ortho([arr_body, arr_head, arr_hol, arr_kit], az, el, (pw - 10, ph - 30), ss=2, bg=(26, 31, 39), pad_frac=0.92)
        im1.paste(tile, (10 + vi * pw, 48))
        dr1.text((14 + vi * pw, ph + 26), cap, fill=(198, 208, 222), font=f_sub)
    im1.save(PREV / '01_hero_turnaround_male04_office_v7.jpg', quality=94)
    print("  Saved 01")

    # --- Plate 2: PAD CONNECTION ANATOMY (isolated front/back + on-body closeups) ---
    cw, ch = 315, 300
    im2 = Image.new('RGB', (cw * 4 + 24, 96 + 2 * (ch + 28)), (22, 26, 33))
    dr2 = ImageDraw.Draw(im2)
    dr2.text((14, 10), "02. ЩИТКИ v7 ПО РЕАЛЬНОЙ КОНСТРУКЦИИ AltaCONTOUR — плоская чашка с валиком и люверсами, 3 секции корпуса, стропы ЗА ногой", fill=(240, 244, 250), font=f_title)
    dr2.text((14, 38), "Колено: плоская чашка+люверсы, стропы сзади с треугольными проушинами. Локоть: овальная чашка строчкой в карман, стропы-кольца по краям корпуса", fill=(168, 188, 210), font=f_sub)
    for ci, cap in enumerate(["ИЗОЛЯЦИЯ FRONT", "ИЗОЛЯЦИЯ BACK (стропы-дуги сзади)", "НА ТЕЛЕ FRONT-3/4", "НА ТЕЛЕ SIDE"]):
        dr2.text((14 + ci * cw, 64), cap, fill=(208, 222, 240), font=f_lbl)
    rows2 = [
        ('knee_pad_v7_R', pad_centers['knee_R'], -68, 10, -90, 6, "Верх: правый наколенник v7 (как в v6)"),
        ('elbow_pad_v7_L', pad_centers['elbow_L'], 128, 10, 90, 6, "Низ: левый налокотник v7 (новая конструкция)"),
    ]
    for ri, (key, ctr_c, az_f, el_f, az_s, el_s, rowcap) in enumerate(rows2):
        y0 = 92 + ri * (ch + 28)
        a_pad = arr[key]
        P_pad = pts_of_smd(built[key]['smd'])
        t_iso_f = B.render_scene_ortho([a_pad], 0 if ri == 0 else 180, 10, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.88)
        t_iso_b = B.render_scene_ortho([a_pad], 180 if ri == 0 else 0, 10, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.88)
        im2.paste(t_iso_f, (10, y0)); im2.paste(t_iso_b, (10 + cw, y0))
        b_f = focus_bounds(P_pad, az_f, el_f, 10.0)
        t_on_f = B.render_scene_ortho([arr_body, a_pad], az_f, el_f, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), bounds_override=b_f)
        im2.paste(t_on_f, (10 + 2 * cw, y0))
        b_s = focus_bounds(P_pad, az_s, el_s, 10.0)
        t_on_s = B.render_scene_ortho([arr_body, a_pad], az_s, el_s, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), bounds_override=b_s)
        im2.paste(t_on_s, (10 + 3 * cw, y0))
        dr2.text((12, y0 + ch + 4), rowcap, fill=(190, 206, 224), font=f_sm)
    im2.save(PREV / '02_pad_connection_anatomy_v7.jpg', quality=94)
    print("  Saved 02")

    # --- Plate 3: POUCH/CANTEEN BACK CONNECTION on torso (belt through loops!) ---
    cw3, ch3 = 340, 380
    im3 = Image.new('RGB', (cw3 * 4 + 24, 100 + ch3 + 30), (22, 26, 33))
    dr3 = ImageDraw.Draw(im3)
    dr3.text((14, 10), "03. СОЕДИНЕНИЕ С РЕМНЁМ v7 — шлёвки + мостики + задние планки: пояс проходит сквозь петли на теле", fill=(240, 244, 250), font=f_title)
    dr3.text((14, 38), "Подсумок L | Фляга | Рация | Нож в ножнах — задний ракурс на торсе (пояс в петлях)", fill=(168, 188, 210), font=f_sub)
    # Per-item rear-oblique azimuth (az = item_theta + 90 + 118): camera behind-side of the item
    # so the back straps/bridges and the belt threading through the loops are actually visible!
    items3 = [('utility_pouch_v7_L', c_pl, "utility_pouch_v7_L (сзади-сбоку)", 168),
              ('canteen_v7', c_can, "canteen_v7 (сзади-сбоку)", -24),
              ('tactical_radio_v7', c_rad, "tactical_radio_v7 (сзади-сбоку)", -138),
              ('field_knife_sheath_v7', c_knf, "field_knife_sheath_v7 (сзади-сбоку)", 76)]
    arr_belt = B.smd_dict_to_arrays(built['tactical_belt_v7']['smd'], tex_imgs)
    for ci, (key, c_placed, cap, az_i) in enumerate(items3):
        P_i = pts_of_smd(built[key]['smd'])
        bnd = focus_bounds(P_i, az_i, 12, 13.0)
        tile = B.render_scene_ortho([arr_body, arr_belt, arr[key]], az_i, 12, (cw3 - 10, ch3 - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd)
        im3.paste(tile, (10 + ci * cw3, 66))
        dr3.text((12 + ci * cw3, 66 + ch3 + 2), cap, fill=(208, 222, 240), font=f_lbl)
    im3.save(PREV / '03_belt_connection_back_v7.jpg', quality=94)
    print("  Saved 03")

    # --- Plate 4: MICRO-DETAIL MACRO — bayonet-knife assembly + watch fittings ---
    cw4, ch4 = 430, 405
    im4 = Image.new('RGB', (cw4 * 3 + 24, 92 + 2 * (ch4 + 30)), (22, 26, 33))
    dr4 = ImageDraw.Draw(im4)
    dr4.text((14, 10), "04. МИКРОДЕТАЛИ v7 — штык-нож в ножнах + часы: мелкие детали и стыки крупным планом", fill=(240, 244, 250), font=f_title)
    dr4.text((14, 38), "Верх: field_knife_sheath_v7 (FRONT / 3-4 / BACK)  |  Низ: watch_v7 (3/4 / сверху / снизу — пряжка и люверсы)", fill=(168, 188, 210), font=f_sub)
    knife_tiles = [("FRONT: строчки по ребру/кромкам, заклёпки, оковка", -42, 10),
                   ("3/4: оковка устья, кольцо гарды, штифты, кнопка", 13, 18),
                   ("BACK: заклёпки подвеса, шлёвки, кольцо гарды", 138, 10)]
    watch_tiles = [("ЧАСЫ 3/4: винты ободка по углам, накатка короны, винты лагов", 35, 32),
                   ("СВЕРХУ: циферблат в рамке, корона с зубцами, винты лагов", 35, 72),
                   ("СНИЗУ: пряжка ремешка с язычком, стальные люверсы, шов крышки", 215, 25)]
    P_kPts = pts_of_smd(built['field_knife_sheath_v7']['smd'])
    for ri_, (key_, tiles_) in enumerate([('field_knife_sheath_v7', knife_tiles), ('watch_v7', watch_tiles)]):
        y0_ = 64 + ri_ * (ch4 + 30)
        for ci_, (cap_, az_, el_) in enumerate(tiles_):
            bnd_ = None
            if key_ == 'field_knife_sheath_v7':
                # Tall narrow subject: tight aspect-matched bounds so the sheath fills the tile height!
                _b = focus_bounds(P_kPts, az_, el_, 2.0)
                _uc = 0.5 * (_b[0] + _b[1]); _vs = _b[3] - _b[2]
                _hu = 0.5 * _vs * ((cw4 - 10) / (ch4 - 24))
                bnd_ = (_uc - _hu, _uc + _hu, _b[2], _b[3])
            tile_ = B.render_scene_ortho([arr[key_]], az_, el_, (cw4 - 10, ch4 - 24), ss=2, bg=(28, 33, 42), pad_frac=0.90, bounds_override=bnd_)
            im4.paste(tile_, (10 + ci_ * cw4, y0_))
            dr4.text((12 + ci_ * cw4, y0_ + ch4 + 2), cap_, fill=(208, 222, 240), font=f_sm)
    im4.save(PREV / '04_knife_watch_microdetail_v7.jpg', quality=94)
    print("  Saved 04")

    # --- Plate 5: articulation 0/45/90 (hinge straps survive?) ---
    cw6, ch6 = 340, 360
    im6 = Image.new('RGB', (cw6 * 3 + 24, 92 + 2 * (ch6 + 28)), (22, 26, 33))
    dr6 = ImageDraw.Draw(im6)
    dr6.text((14, 10), "05. АРТИКУЛЯЦИЯ ЩИТКОВ v7 0°/45°/90° — секции корпуса по костям, тканая перемычка у оси, стропы сзади", fill=(240, 244, 250), font=f_title)
    dr6.text((14, 38), "R Knee: чашка+верхняя секция+тканая перемычка = R_Thigh; нижняя секция = R_Calf (как секции Alta)", fill=(168, 188, 210), font=f_sub)
    r_ca_j = body_off.joint('R_Calf')
    l_fa_j = body_off.joint('L_Forearm')
    for ci, deg in enumerate([0, 45, 90]):
        dr6.text((14 + ci * cw6, 62), f"СГИБ {deg}°", fill=(208, 222, 240), font=f_lbl)
        fn_k = B.build_bend_fn(body_off.nodes, body_off.frame0, 'ValveBiped.Bip01_R_Calf', deg, np.array([1.0, 0.0, 0.0]), r_ca_j)
        ab_k = B.smd_dict_to_arrays(body_off.smd, {}, body_col, bone_pos_fn=fn_k)
        ak_k = B.smd_dict_to_arrays(built['knee_pad_v7_R']['smd'], tex_imgs, bone_pos_fn=fn_k)
        bnd_k = focus_bounds(pts_of_smd(built['knee_pad_v7_R']['smd']), -68, 10, 16.0)
        im6.paste(B.render_scene_ortho([ab_k, ak_k], -68, 10, (cw6 - 10, ch6 - 8), ss=2, bg=(26, 32, 40), bounds_override=bnd_k), (10 + ci * cw6, 88))
        fn_e = B.build_bend_fn(body_off.nodes, body_off.frame0, 'ValveBiped.Bip01_L_Forearm', deg, np.array([1.0, 0.0, 0.0]), l_fa_j)
        ab_e = B.smd_dict_to_arrays(body_off.smd, {}, body_col, bone_pos_fn=fn_e)
        ae_e = B.smd_dict_to_arrays(built['elbow_pad_v7_L']['smd'], tex_imgs, bone_pos_fn=fn_e)
        bnd_e = focus_bounds(pts_of_smd(built['elbow_pad_v7_L']['smd']), 128, 10, 15.0)
        im6.paste(B.render_scene_ortho([ab_e, ae_e], 128, 10, (cw6 - 10, ch6 - 8), ss=2, bg=(26, 32, 40), bounds_override=bnd_e), (10 + ci * cw6, 96 + ch6))
    dr6.text((14, 88 + ch6 - 22), "Верхний ряд: правый наколенник v7 (0° / 45° / 90°)", fill=(190, 206, 224), font=f_sm)
    dr6.text((14, 96 + 2 * ch6 - 6), "Нижний ряд: левый налокотник v7 новый (0° / 45° / 90°)", fill=(190, 206, 224), font=f_sm)
    im6.save(PREV / '05_articulation_pads_0_45_90_v7.jpg', quality=94)
    print("  Saved 05")

    # --- Plate 6: field kit + cross-body + QA table ---
    tw, th6 = 340, 460
    im5 = Image.new('RGB', (tw * 4 + 30, th6 + 120 + 330), (22, 26, 33))
    dr5 = ImageDraw.Draw(im5)
    dr5.text((14, 10), "06. ПОЛЕВОЙ КОМПЛЕКТ v7 (male_04/army/field) + КРОСС-ПОСАДКА male_07/09 + СВОДКА QA", fill=(240, 244, 250), font=f_title)
    arr_body_f = B.smd_dict_to_arrays(body_fld.smd, {}, body_col_f)
    arr_head_f = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_04/army/field/head.smd'), {}, (172, 144, 122))
    arr_fld_kit = B.smd_dict_to_arrays(smd_fld_kit, tex_imgs)
    arr_b7 = B.smd_dict_to_arrays(body_m07.smd, {}, body_col)
    arr_h7 = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_07/fg/parade/head.smd'), {}, (172, 144, 122))
    arr_k7 = B.smd_dict_to_arrays(S.read_smd(MODELS / 'adapted_kit_male_07_fg_parade_v7.smd'), tex_imgs)
    arr_b9 = B.smd_dict_to_arrays(body_m09.smd, {}, body_col)
    arr_h9 = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_09/fg/parade/head.smd'), {}, (172, 144, 122))
    arr_k9 = B.smd_dict_to_arrays(S.read_smd(MODELS / 'adapted_kit_male_09_fg_parade_v7.smd'), tex_imgs)
    for vi, (cap, mlist, az, el) in enumerate([
        ("male_04 FIELD 3/4 (+38°)", [arr_body_f, arr_head_f, arr_hol, arr_fld_kit], 38, 12),
        ("male_04 FIELD RIGHT (-90°)", [arr_body_f, arr_head_f, arr_hol, arr_fld_kit], -90, 4),
        ("male_07 FG PARADE 3/4 (+38°)", [arr_b7, arr_h7, arr_k7], 38, 12),
        ("male_09 FG PARADE 3/4 (+38°)", [arr_b9, arr_h9, arr_k9], 38, 12)]):
        tile = B.render_scene_ortho(mlist, az, el, (tw - 10, th6 - 26), ss=2, bg=(26, 31, 39), pad_frac=0.92)
        im5.paste(tile, (10 + vi * tw, 46))
        dr5.text((12 + vi * tw, th6 + 24), cap, fill=(208, 218, 232), font=f_lbl)
    ty = th6 + 56
    dr5.text((16, ty), "СТРОГИЙ QA v7 (15 пунктов, male_04/army/office, 1 SU = 2.54 см):", fill=(182, 214, 248), font=f_lbl)
    ty += 24
    dr5.text((16, ty), f"{'Модель v7':24s} | {'PASS':5s} | {'Tris':5s} | {'NM':2s} | {'Bnd':3s} | {'Deg':3s} | {'UV0-1':5s} | {'Vol(см³)':9s} | {'ClrMin':7s} | {'LOD1/2'}", fill=(228, 234, 242), font=f_sm)
    ty += 18
    dr5.line([16, ty, 1240, ty], fill=(80, 96, 118), width=1); ty += 6
    for mname, q in qa_report['models_v7'].items():
        l_s = f"{q['lods']['lod1']['tris']}/{q['lods']['lod2']['tris']}"
        row_s = f"{mname:24s} | {'PASS' if q['passed'] else 'FAIL':5s} | {q['tris']:5d} | {q['non_manifold_edges']:2d} | {q['boundary_edges']:3d} | {q['degenerate_tris']:3d} | {str(q['uv_in_0_1']):5s} | {q['volume_cm3']:+9.1f} | {q['clearance_min_cm']:+6.2f} | {l_s}"
        dr5.text((16, ty), row_s, fill=(158, 228, 168) if q['passed'] else (240, 160, 140), font=f_sm)
        ty += 19
    dr5.text((16, ty + 6), "Комплекты: office/field nm=0 (см. qa_and_calculations.json). GitHub-адаптации: см. github_adapted/. v7: щитки Alta (plate 02/05), микродетали ножа/часов — как в v5 (plate 04).", fill=(176, 196, 218), font=f_sm)
    im5.save(PREV / '06_field_crossfit_and_qa_v7.jpg', quality=94)
    print("  Saved 06")
    print("\nALL DONE! Output in training_gear_v7/")


if __name__ == '__main__':
    main()
