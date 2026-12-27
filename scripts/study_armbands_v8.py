"""Prototype study: 4 real-type sleeve brassards (MP classic / medic / USMC peak / tactical panel).
Builds with gap search, strict QA, renders isolation+on-body plate to /tmp/armband_study/."""
import sys, math, json
sys.path.insert(0, 'scripts')
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
import smd_geomlib as G
import smd_io_v26 as S
import build_training_gear_v3 as B

OUT = Path('/tmp/armband_study'); TEX = OUT / 'tex'
OUT.mkdir(parents=True, exist_ok=True); TEX.mkdir(parents=True, exist_ok=True)
SU = 2.54

mats = B.make_special_textures(TEX)
for nm, rgb, style, seed in [
    ('armband_white', (232, 226, 210), 'cordura', 101),
    ('armband_red', (168, 42, 40), 'cordura', 103),
    ('armband_gold', (196, 164, 72), 'cordura', 107),
    ('applique_white', (235, 232, 222), 'cordura', 109),
    ('thread_grey', (150, 150, 148), 'cordura', 113),
    ('reflective_grey', (158, 164, 170), 'polymer', 127),
]:
    mats[nm] = G.make_material_textures(TEX, nm, rgb, style=style, size=512, seed=seed)
tex_imgs = B.load_tex_images(mats)

body = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
r_ua, r_fa = body.joint('R_UpperArm'), body.joint('R_Forearm')

VARIANTS = [
    ('A_mp_classic', dict(width_cm=9.8, band_mat='armband_cloth', hem_mat='applique_white',
                         symbol='MP', symbol_mat='applique_white', closure='snaps')),
    ('B_medic', dict(width_cm=9.0, band_mat='armband_white', hem_mat='thread_grey',
                    symbol='cross', symbol_mat='patch_emblem', closure='velcro')),
    ('C_usmc_peak', dict(width_cm=8.6, peak_cm=4.2, band_mat='armband_red', hem_mat='applique_white',
                        symbol='diamond', symbol_mat='applique_white', symbol2_mat='armband_gold', symbol_yoff=1.1, closure='velcro')),
    ('D_tactical_panel', dict(width_cm=7.6, band_mat='cordura_olive', hem_mat='neoprene_dark',
                             symbol='MP', symbol_mat='reflective_grey', symbol_scale=0.75,
                             closure='velcro', panel_mat='neoprene_dark')),
]

def builders_from_parts(parts, prefix):
    by_mat = {}
    for mat, sub, P, U in parts:
        b = by_mat.setdefault(mat, G.MeshBuilder(f'{prefix}_{mat}', mat))
        b.add_solid(P, U, bone='ValveBiped.Bip01_R_UpperArm', sub_name=sub)
    return list(by_mat.values()), by_mat

def pts_of(smd):
    return np.array([[[float(v[1]), float(v[2]), float(v[3])] for v in t[1]] for t in smd['triangles']]) * SU

def focus_bounds(pts, az, el, pad):
    a, e = math.radians(az), math.radians(el)
    cam = np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    fwd = -cam
    right = np.cross(fwd, [0, 0, 1.0]); n = np.linalg.norm(right)
    right = right / n if n > 1e-9 else np.array([1.0, 0, 0])
    up = np.cross(right, fwd); up /= max(np.linalg.norm(up), 1e-9)
    P = np.asarray(pts).reshape(-1, 3)
    uu, vv = P @ right, P @ up
    return (uu.min() - pad, uu.max() + pad, vv.min() - pad, vv.max() + pad)

results = {}
arr_body = B.smd_dict_to_arrays(body.smd, {}, {'_default': (92, 102, 118), 'tex_00': (92, 102, 118), 'tex_01': (176, 146, 124)})
arrs = {}
for vname, kw in VARIANTS:
    width = kw['width_cm']
    span = min(0.48, (width + kw.get('peak_cm', 0.0) + 3.0) / 29.7)
    prof = G.band_profile_fixed(body, r_ua, r_fa, 0.60, span_frac=span, n_samples=5, max_rad=8.5, n_ang=72)
    best = None
    for gap in (0.38, 0.50, 0.62, 0.75, 0.90):
        parts = G.cloth_armband_parts(prof, gap_cm=gap, **kw)
        tris_parts = [(sub, P, U) for _m, sub, P, U in parts]
        clr = B._parts_clearance(body, tris_parts, 'R_arm')
        best = (parts, clr, gap)
        if clr >= 0.32:
            break
    parts, clr, gap = best
    blds, _ = builders_from_parts(parts, vname)
    smd = B.combine_with_ref(body.smd, blds)
    qa = G.run_strict_qa(smd, body_surface=body, check_clearance=True, clearance_region='R_arm')
    S.write_smd(OUT / f'{vname}.smd', smd)
    print(f"{vname}: gap={gap} PASS={qa['passed']} tris={qa['tris']} nm={qa['non_manifold_edges']} bnd={qa['boundary_edges']} deg={qa['degenerate_tris']} vol={qa['volume_cm3']:+.1f} clr={qa['clearance_min_cm']:+.3f}")
    results[vname] = {'gap': gap, 'passed': bool(qa['passed']), 'tris': qa['tris'], 'nm': qa['non_manifold_edges'],
                      'vol': qa['volume_cm3'], 'clr': qa['clearance_min_cm']}
    arrs[vname] = B.smd_dict_to_arrays(smd, tex_imgs)

# plate: 4 rows (variants) x 3 cols (iso outer az-90, iso inner az+90, on-body az-90 closeup)
try:
    f_t = ImageFont = B.get_font(17, True); f_s = B.get_font(12); f_l = B.get_font(12, True)
except Exception:
    from PIL import ImageFont
    f_t = ImageFont.load_default(); f_s = f_t; f_l = f_t
cw, ch = 340, 360
im = Image.new('RGB', (cw * 3 + 24, 92 + 4 * (ch + 26)), (22, 26, 33))
dr = ImageDraw.Draw(im)
dr.text((14, 10), "АРМБАНДЫ-СТУДИЯ v8: 4 РЕАЛЬНЫХ ТИПА — A MP классика / B медик / C USMC пик / D тактическая панель", fill=(240, 244, 250), font=f_t)
dr.text((14, 38), "плоская тканевая лента по руке + пришитый знак по кривизне; правая рука; изоляция снаружи/изнутри, тело сбоку (-90°)", fill=(168, 188, 210), font=f_s)
for ci, cap in enumerate(["ИЗОЛЯЦИЯ СНАРУЖИ (знак)", "ИЗОЛЯЦИЯ ИЗНУТРИ (застёжка)", "НА ТЕЛЕ СБОКУ"]):
    dr.text((14 + ci * cw, 64), cap, fill=(208, 222, 240), font=f_l)
caps = {
    'A_mp_classic': "A: MP классика — тёмная лента 9.8см, белые буквы строчкой, кнопки сзади",
    'B_medic': "B: медик — белая лента 9.0см, красный крест аппликацией, липучка",
    'C_usmc_peak': "C: USMC duty — фигурный крой с пиком 3.4см, ромб+полоса, липучка сбоку",
    'D_tactical_panel': "D: тактическая ID — оливковая эластичная 7.6см, чёрная панель + MP светоотражатель",
}
for ri, (vname, kw) in enumerate(VARIANTS):
    y0 = 92 + ri * (ch + 26)
    a = arrs[vname]
    P = pts_of(S.read_smd(OUT / f'{vname}.smd'))
    t1 = B.render_scene_ortho([a], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.90)
    t2 = B.render_scene_ortho([a], 90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.90)
    bnd = focus_bounds(P, -90, 6, 6.0)
    t3 = B.render_scene_ortho([arr_body, a], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd)
    im.paste(t1, (10, y0)); im.paste(t2, (10 + cw, y0)); im.paste(t3, (10 + 2 * cw, y0))
    dr.text((12, y0 + ch + 3), caps[vname], fill=(190, 206, 224), font=f_s)
im.save(OUT / 'armband_variants_plate.jpg', quality=94)
(OUT / 'qa.json').write_text(json.dumps(results, indent=2))
print('plate saved', OUT / 'armband_variants_plate.jpg')
print(json.dumps(results, indent=1))
