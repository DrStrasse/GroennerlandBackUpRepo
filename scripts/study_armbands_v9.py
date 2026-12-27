"""Prototype study v9: exact-spec brassards (regulation sizes/materials).
A MP 4in wool, letters 2.5in / B medic cotton+felt cross+pins / C USMC 9in peak 200D /
D tactical elastic+panel. Gap search, strict QA, plate render to /tmp/armband9/."""
import sys, math, json
sys.path.insert(0, 'scripts')
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import smd_geomlib as G
import smd_io_v26 as S
import build_training_gear_v3 as B

OUT = Path('/tmp/armband9'); TEX = OUT / 'tex'
OUT.mkdir(parents=True, exist_ok=True); TEX.mkdir(parents=True, exist_ok=True)
SU = 2.54

mats = B.make_special_textures(TEX)
mats['armband_wool_navy'] = G.make_band_material(TEX, 'armband_wool_navy', (35, 44, 74), stitch_rgb=(196, 190, 174), seed=201)
mats['armband_cotton_white'] = G.make_band_material(TEX, 'armband_cotton_white', (233, 227, 211), stitch_rgb=(154, 148, 132), seed=211, weave_y=16.0)
mats['armband_nylon_crimson'] = G.make_band_material(TEX, 'armband_nylon_crimson', (142, 26, 44), stitch_rgb=(112, 42, 54), seed=219, weave_x=3.0, weave_y=11.0)
mats['armband_elastic_olive'] = G.make_band_material(TEX, 'armband_elastic_olive', (74, 78, 58), stitch_rgb=(58, 61, 44), seed=223, weave_y=9.0)
mats['applique_white'] = G.make_band_material(TEX, 'applique_white', (238, 234, 222), stitch_strength=0.0, seed=229)
mats['felt_red'] = G.make_band_material(TEX, 'felt_red', (168, 38, 32), stitch_strength=0.0, seed=227, phong_exp=8)
mats['embroidery_gold'] = G.make_band_material(TEX, 'embroidery_gold', (201, 162, 39), stitch_strength=0.0, seed=233, phong_exp=34, phong_boost=0.8)
mats['reflective_grey'] = G.make_material_textures(TEX, 'reflective_grey', (158, 164, 170), style='polymer', size=512, seed=127)
mats['thread_grey'] = G.make_material_textures(TEX, 'thread_grey', (150, 150, 148), style='cordura', size=512, seed=113)
tex_imgs = B.load_tex_images(mats)

body = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
r_ua, r_fa = body.joint('R_UpperArm'), body.joint('R_Forearm')

VARIANTS = [
    ('A_mp_regulation', dict(width_cm=10.16, thick_cm=0.16, band_mat='armband_wool_navy',
                             symbol='MP', symbol_mat='applique_white', closure='snaps'),
     dict(t_center=0.658, samples=6)),
    ('B_medic_wwii', dict(width_cm=10.2, thick_cm=0.18, band_mat='armband_cotton_white',
                         symbol='cross', symbol_mat='felt_red', closure='pins',
                         seam_back=True, safety_pins=2),
     dict(t_center=0.657, samples=6)),
    ('C_usmc_duty', dict(width_cm=12.7, peak_cm=10.2, thick_cm=0.14, band_mat='armband_nylon_crimson',
                        symbol='diamond', symbol_mat='embroidery_gold', symbol2_mat='embroidery_gold',
                        symbol_yoff=5.5, closure='velcro2'),
     dict(t_center=0.68, samples=9, span=1.10)),
    ('D_tactical_id', dict(width_cm=6.35, thick_cm=0.14, band_mat='armband_elastic_olive',
                          symbol='MP', symbol_mat='reflective_grey',
                          closure='velcro', panel_mat='neoprene_dark'),
     dict(t_center=0.58, samples=5)),
]

def builders_from_parts(parts, prefix):
    by_mat = {}
    for mat, sub, P, U in parts:
        b = by_mat.setdefault(mat, G.MeshBuilder(f'{prefix}_{mat}', mat))
        b.add_solid(P, U, bone='ValveBiped.Bip01_R_UpperArm', sub_name=sub)
    return list(by_mat.values())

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
for vname, kw, meta in VARIANTS:
    total_h = kw['width_cm'] + kw.get('peak_cm', 0.0)
    span = meta.get('span', min(0.60, (total_h + 3.0) / 29.7))
    prof = G.band_profile_fixed(body, r_ua, r_fa, meta['t_center'], span_frac=span,
                                n_samples=meta['samples'], max_rad=9.0, n_ang=72)
    best = None
    for gap in (0.30, 0.42, 0.55, 0.70, 0.90, 1.10):
        parts = G.cloth_armband_parts(prof, gap_cm=gap, **kw)
        clr = B._parts_clearance(body, [(s_, P_, U_) for _m, s_, P_, U_ in parts], 'R_arm')
        best = (parts, clr, gap)
        if clr >= 0.32:
            break
    parts, clr, gap = best
    blds = builders_from_parts(parts, vname)
    smd = B.combine_with_ref(body.smd, blds)
    qa = G.run_strict_qa(smd, body_surface=body, check_clearance=True, clearance_region='R_arm')
    S.write_smd(OUT / f'{vname}.smd', smd)
    print(f"{vname}: gap={gap} PASS={qa['passed']} tris={qa['tris']} nm={qa['non_manifold_edges']} bnd={qa['boundary_edges']} deg={qa['degenerate_tris']} uvdeg={qa['uv_degenerate_tris']} vol={qa['volume_cm3']:+.1f} clr={qa['clearance_min_cm']:+.3f}")
    results[vname] = {'gap': gap, 'passed': bool(qa['passed']), 'tris': qa['tris'], 'nm': qa['non_manifold_edges'],
                      'uvdeg': qa['uv_degenerate_tris'], 'vol': qa['volume_cm3'], 'clr': qa['clearance_min_cm']}
    arrs[vname] = B.smd_dict_to_arrays(smd, tex_imgs)

def get_font(size=14, bold=False):
    pth = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    try:
        return ImageFont.truetype(pth, size)
    except Exception:
        return ImageFont.load_default()

f_t, f_s, f_l = get_font(17, True), get_font(12), get_font(12, True)
cw, ch = 340, 350
im = Image.new('RGB', (cw * 3 + 24, 92 + 4 * (ch + 26)), (22, 26, 33))
dr = ImageDraw.Draw(im)
dr.text((14, 10), "ПОВЯЗКИ v9 ТОЧНЫЕ ТТХ: A MP 4in сукно буквы 2.5in / B медик хлопок+фетровый крест+булавки / C USMC пик 9in 200D / D ID эластик+панель", fill=(240, 244, 250), font=f_t)
dr.text((14, 38), "плоская лента по руке, аппликация-лента по кривизне, строчка в текстуре ткани, застёжка сзади-внутри", fill=(168, 188, 210), font=f_s)
for ci, cap in enumerate(["ИЗОЛЯЦИЯ СНАРУЖИ (знак)", "ИЗОЛЯЦИЯ ИЗНУТРИ (застёжка)", "НА ТЕЛЕ СБОКУ (-90°)"]):
    dr.text((14 + ci * cw, 64), cap, fill=(208, 222, 240), font=f_l)
caps = {
    'A_mp_regulation': "A: MP regulation — тёмное сукно 10.16см, белые фетровые MP 6.35см, 4 кнопки сзади",
    'B_medic_wwii': "B: медик WWII — белый хлопок 10.2см, фетровый крест 7.6см, шов+2 булавки сзади",
    'C_usmc_duty': "C: USMC duty — нейлон 200D малиновый, пик до 22.9см, эмблема 5.1см + GUIDE, 2 липучки",
    'D_tactical_id': "D: tactical ID — эластик 6.35см, панель 8.3x4.6см, MP 3.33см светоотражатель",
}
for ri, (vname, kw, meta) in enumerate(VARIANTS):
    y0 = 92 + ri * (ch + 26)
    a = arrs[vname]
    P = pts_of(S.read_smd(OUT / f'{vname}.smd'))
    t1 = B.render_scene_ortho([a], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.92)
    t2 = B.render_scene_ortho([a], 90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.92)
    bnd = focus_bounds(P, -90, 6, 6.0)
    t3 = B.render_scene_ortho([arr_body, a], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd)
    im.paste(t1, (10, y0)); im.paste(t2, (10 + cw, y0)); im.paste(t3, (10 + 2 * cw, y0))
    dr.text((12, y0 + ch + 3), caps[vname], fill=(190, 206, 224), font=f_s)
im.save(OUT / 'armband9_plate.jpg', quality=94)
(OUT / 'qa.json').write_text(json.dumps(results, indent=2))
print('plate saved')
print(json.dumps(results, indent=1))
