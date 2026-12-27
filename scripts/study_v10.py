"""Prototype v10: (1) armbands exact-spec tapered cloth; (2) belt system placement logic
new order around waist + belt-loop interface placement for canteen/radio/knife.
Outputs /tmp/study10/{armband10_plate.jpg, belt10_plate.jpg} + QA prints."""
import sys, math, json
sys.path.insert(0, 'scripts')
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
from scipy.spatial import cKDTree
import smd_geomlib as G
import smd_io_v26 as S
import build_training_gear_v3 as B

OUT = Path('/tmp/study10'); TEX = OUT / 'tex'
OUT.mkdir(parents=True, exist_ok=True); TEX.mkdir(parents=True, exist_ok=True)
SU = 2.54

mats = B.make_special_textures(TEX)
mats['armband_wool_navy'] = G.make_band_material(TEX, 'armband_wool_navy', (35, 44, 74), stitch_rgb=(196, 190, 174), seed=201)
mats['armband_cotton_white'] = G.make_band_material(TEX, 'armband_cotton_white', (233, 227, 211), stitch_rgb=(154, 148, 132), seed=211, weave_y=16.0)
mats['armband_nylon_crimson'] = G.make_band_material(TEX, 'armband_nylon_crimson', (142, 26, 44), stitch_rgb=(112, 42, 54), seed=219, weave_x=3.0, weave_y=11.0)
mats['armband_elastic_olive'] = G.make_band_material(TEX, 'armband_elastic_olive', (74, 78, 58), stitch_rgb=(58, 61, 44), seed=223, weave_y=9.0)
mats['applique_white'] = G.make_band_material(TEX, 'applique_white', (230, 222, 202), stitch_strength=0.0, seed=229)
mats['felt_red'] = G.make_band_material(TEX, 'felt_red', (152, 34, 29), stitch_strength=0.0, seed=227, phong_exp=7)
mats['embroidery_gold'] = G.make_band_material(TEX, 'embroidery_gold', (201, 162, 39), stitch_strength=0.0, seed=233, phong_exp=34, phong_boost=0.8)
mats['reflective_grey'] = G.make_material_textures(TEX, 'reflective_grey', (158, 164, 170), style='polymer', size=512, seed=127)
mats['thread_grey'] = G.make_material_textures(TEX, 'thread_grey', (150, 150, 148), style='cordura', size=512, seed=113)
mats['stitch_cream'] = G.make_material_textures(TEX, 'stitch_cream', (214, 202, 175), style='cordura', size=256, seed=97)
mats['stitch_darkred'] = G.make_material_textures(TEX, 'stitch_darkred', (118, 26, 22), style='cordura', size=256, seed=101)
tex_imgs = B.load_tex_images(mats)

body = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
ref = body.smd
r_ua, r_fa = body.joint('R_UpperArm'), body.joint('R_Forearm')
arr_body = B.smd_dict_to_arrays(body.smd, {}, {'_default': (92, 102, 118), 'tex_00': (92, 102, 118), 'tex_01': (176, 146, 124)})

def get_font(size=14, bold=False):
    pth = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    try:
        return ImageFont.truetype(pth, size)
    except Exception:
        return ImageFont.load_default()

f_t, f_s, f_l = get_font(17, True), get_font(12), get_font(12, True)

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

# ===================== 1. ARMBANDS v10 =====================
print('--- armbands v10 ---')
ARM = [
    ('A_mp_regulation', dict(width_cm=10.16, thick_cm=0.16, band_mat='armband_wool_navy',
                            symbol='MP', symbol_mat='applique_white', stitch_mat='stitch_cream', closure='snaps'),
     dict(bottom=5.08)),
    ('B_medic_wwii', dict(width_cm=10.2, thick_cm=0.18, band_mat='armband_cotton_white',
                         symbol='cross', symbol_mat='felt_red', stitch_mat='stitch_darkred',
                         closure='pins', seam_back=True, safety_pins=2),
     dict(bottom=5.08)),
    ('C_usmc_duty', dict(width_cm=12.7, peak_cm=10.2, thick_cm=0.14, band_mat='armband_nylon_crimson',
                        symbol='diamond', symbol_mat='embroidery_gold', symbol2_mat='embroidery_gold',
                        closure='velcro2'),
     dict(bottom=4.8)),
    ('D_tactical_id', dict(width_cm=6.35, thick_cm=0.14, band_mat='armband_elastic_olive',
                          symbol='MP', symbol_mat='reflective_grey', closure='velcro', panel_mat='neoprene_dark'),
     dict(bottom=8.0)),
]
arm_arrs, arm_results = {}, {}
for vname, kw, meta in ARM:
    tc = G.armband_t_center(r_ua, r_fa, meta['bottom'], kw['width_cm'])
    best = None
    for gap in (0.65, 0.80, 0.95, 1.10):
        parts = G.cloth_armband_parts_v10(body, r_ua, r_fa, tc, gap_cm=gap, **kw)
        clr = B._parts_clearance(body, [(s_, P_, U_) for _m, s_, P_, U_ in parts], 'R_arm')
        best = (parts, clr, gap)
        if clr >= 0.32:
            break
    parts, clr, gap = best
    by_mat = {}
    for mat, sub, P, U in parts:
        b = by_mat.setdefault(mat, G.MeshBuilder(f'{vname}_{mat}', mat))
        b.add_solid(P, U, bone='ValveBiped.Bip01_R_UpperArm', sub_name=sub)
    smd = B.combine_with_ref(ref, list(by_mat.values()))
    qa = G.run_strict_qa(smd, body_surface=body, check_clearance=True, clearance_region='R_arm')
    S.write_smd(OUT / f'{vname}.smd', smd)
    print(f"{vname}: t={tc:.3f} gap={gap} PASS={qa['passed']} tris={qa['tris']} nm={qa['non_manifold_edges']} bnd={qa['boundary_edges']} uvdeg={qa['uv_degenerate_tris']} vol={qa['volume_cm3']:+.1f} clr={qa['clearance_min_cm']:+.3f}")
    arm_results[vname] = {'gap': gap, 'passed': bool(qa['passed']), 'tris': qa['tris'], 'nm': qa['non_manifold_edges'],
                          'vol': qa['volume_cm3'], 'clr': qa['clearance_min_cm']}
    arm_arrs[vname] = B.smd_dict_to_arrays(smd, tex_imgs)

cw, ch = 340, 350
im = Image.new('RGB', (cw * 3 + 24, 92 + 4 * (ch + 26)), (22, 26, 33))
dr = ImageDraw.Draw(im)
dr.text((14, 10), "ПОВЯЗКИ v10: конус по руке, плоская панель, складки, буквы по ТТХ со строчкой, пик-холм USMC", fill=(240, 244, 250), font=f_t)
dr.text((14, 38), "A/B нижний край в 5.08см над локтем (AR 670-1) · C пик гладкий · D панель", fill=(168, 188, 210), font=f_s)
for ci, cap in enumerate(["ИЗОЛЯЦИЯ СНАРУЖИ (знак)", "ИЗОЛЯЦИЯ ИЗНУТРИ (застёжка)", "НА ТЕЛЕ СБОКУ (-90°)"]):
    dr.text((14 + ci * cw, 64), cap, fill=(208, 222, 240), font=f_l)
caps = {
    'A_mp_regulation': "A: MP сукно 10.16см, фетр MP итого 6.35см со строчкой по периметру, 4 кнопки",
    'B_medic_wwii': "B: медик хлопок, фетровый крест 6.4см со строчкой, шов+2 булавки сзади",
    'C_usmc_duty': "C: USMC 200D, гладкий пик-холм до 22.9см, эмблема+GUIDE, 2 липучки",
    'D_tactical_id': "D: ID эластик 6.35см, панель 8.2x4.8см, MP 3.33см светоотражатель",
}
for ri, (vname, kw, meta) in enumerate(ARM):
    y0 = 92 + ri * (ch + 26)
    a = arm_arrs[vname]
    P = pts_of(S.read_smd(OUT / f'{vname}.smd'))
    t1 = B.render_scene_ortho([a], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.92)
    t2 = B.render_scene_ortho([a], 90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), pad_frac=0.92)
    bnd = focus_bounds(P, -90, 6, 6.0)
    t3 = B.render_scene_ortho([arr_body, a], -90, 6, (cw - 10, ch - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd)
    im.paste(t1, (10, y0)); im.paste(t2, (10 + cw, y0)); im.paste(t3, (10 + 2 * cw, y0))
    dr.text((12, y0 + ch + 3), caps[vname], fill=(190, 206, 224), font=f_s)
im.save(OUT / 'armband10_plate.jpg', quality=94)
print('armband plate saved')

# ===================== 2. BELT SYSTEM v10 =====================
print('--- belt system v10 ---')
BELT_ZC, BELT_OFF = 104.0, 0.99  # gap 0.70 + half-thick 0.29

def belt_pt(sl, ang_deg):
    ang = math.radians(ang_deg)
    idx = int(round((ang % (2 * math.pi)) / (2 * math.pi) * len(sl['r']))) % len(sl['r'])
    Rb = float(sl['r'][idx]) + BELT_OFF
    return np.array([sl['ctr_xy'][0] + Rb * math.cos(ang), sl['ctr_xy'][1] + Rb * math.sin(ang), BELT_ZC])

belt_l, belt_hw, sl_belt = B.build_tactical_belt_v3(body, z_center=104.0, gap_cm=0.70, belt_w_cm=4.8, detail=True)
belt_smd = B.combine_with_ref(ref, [belt_l, belt_hw])
belt_verts = np.unique(np.round(pts_of(belt_smd).reshape(-1, 3), 3), axis=0)
belt_tree = cKDTree(belt_verts)
print(f'belt z: {belt_verts[:,2].min():.2f}..{belt_verts[:,2].max():.2f}')

def audit_item(name, smd):
    P = np.unique(np.round(pts_of(smd).reshape(-1, 3), 3), axis=0)
    dmin, _ = belt_tree.query(P)
    print(f'  AUDIT {name}: minDistToBelt={dmin.min():.3f}cm  z {P[:,2].min():.1f}..{P[:,2].max():.1f}')
    return P

def builders_from_named(parts, prefix, mat_map):
    by = {}
    for sn, P, U in parts:
        mat = mat_map(sn)
        b = by.setdefault(mat, G.MeshBuilder(f'{prefix}_{mat}', mat))
        b.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
    return list(by.values())

def place_by_loop(make_parts, Rfull, loop_local, ang_deg, label, guard_clr=0.35, max_steps=4):
    """Place item so its belt-loop centre (loop_local) sits exactly on the belt centreline."""
    yaw = math.radians(ang_deg) - 0.5 * math.pi
    bp = belt_pt(sl_belt, ang_deg)
    centre = bp - Rfull(yaw) @ np.asarray(loop_local, float)
    # clearance guard: shift radially out in 0.12 steps if needed (loop channel tolerates ~0.3)
    ang = math.radians(ang_deg)
    u_r = np.array([math.cos(ang), math.sin(ang), 0.0])
    parts = make_parts(centre, yaw)
    clr = B._parts_clearance(body, [(s_, P_, U_) for s_, P_, U_ in parts], 'torso')
    steps = 0
    while clr < guard_clr and steps < max_steps:
        centre = centre + u_r * 0.12
        parts = make_parts(centre, yaw)
        clr = B._parts_clearance(body, [(s_, P_, U_) for s_, P_, U_ in parts], 'torso')
        steps += 1
    print(f'  {label}: centre={np.round(centre,1)} clr={clr:+.3f} (shifts={steps})')
    return parts, centre

items_smd = {}
items_centre = {}

# pouches: existing builder (loops on belt centreline), new logical azimuths
pl_c, pl_hw, c_pl = B.build_utility_pouch_v3(body, sl_belt, ang_deg=-38.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.40, detail=True)
items_smd['pouch_L'] = B.combine_with_ref(ref, [pl_c, pl_hw]); items_centre['pouch_L'] = (c_pl, -38.0)
pr_c, pr_hw, c_pr = B.build_utility_pouch_v3(body, sl_belt, ang_deg=-142.0, z_cm=100.6, size_wdh=(10.2, 5.4, 12.6), min_clr=1.40, detail=True)
items_smd['pouch_R'] = B.combine_with_ref(ref, [pr_c, pr_hw]); items_centre['pouch_R'] = (c_pr, -142.0)

# canteen by loop interface (loops at local (0,-4.60,5.5), tilt 0.04)
def place_canteen_belted(ang_deg, tilt=0.06):
    # two loops at local x=+-3.51 sit on the belt centreline at THEIR OWN azimuths;
    # yaw from the chord between those belt points (rigid pouch on curved belt)
    ang_c = math.radians(ang_deg)
    idx_c = int(round((ang_c % (2 * math.pi)) / (2 * math.pi) * len(sl_belt['r']))) % len(sl_belt['r'])
    Rb_c = float(sl_belt['r'][idx_c]) + BELT_OFF
    dth = math.atan2(3.51, Rb_c)
    Bp = belt_pt(sl_belt, ang_deg + math.degrees(dth))
    Bm = belt_pt(sl_belt, ang_deg - math.degrees(dth))
    chord = Bp - Bm
    Xdir = -chord / np.linalg.norm(chord)
    yaw = math.atan2(Xdir[1], Xdir[0])
    Rfull = G.rot_z(yaw) @ G.rot_x(tilt)
    centre = 0.5 * (Bp + Bm) - Rfull @ np.array([0.0, -4.67, 5.5])
    parts = G.tactical_canteen(centre, yaw_rad=yaw, tilt_rad=tilt, detail=True)
    clr = B._parts_clearance(body, [(s_, P_, U_) for s_, P_, U_ in parts], 'torso')
    u_r = np.array([math.cos(ang_c), math.sin(ang_c), 0.0])
    steps = 0
    while clr < 0.30 and steps < 3:
        centre = centre + u_r * 0.12
        parts = G.tactical_canteen(centre, yaw_rad=yaw, tilt_rad=tilt, detail=True)
        clr = B._parts_clearance(body, [(s_, P_, U_) for s_, P_, U_ in parts], 'torso')
        steps += 1
    print(f'  canteen: centre={np.round(centre,1)} clr={clr:+.3f} (shifts={steps})')
    return parts, centre
parts_can, c_can = place_canteen_belted(126.0)
b_can = builders_from_named(parts_can, 'canteen_v10', lambda sn: 'polymer_pad' if (sn in ('canteen_body', 'canteen_cap') or 'snap' in sn or 'knurl' in sn) else 'cordura_tan')
items_smd['canteen'] = B.combine_with_ref(ref, b_can); items_centre['canteen'] = (c_can, 126.0)

# radio by loop interface (loop centre local (0,-3.35,0.4))
def make_radio(c, yaw):
    return G.tactical_radio(c, yaw_rad=yaw, detail=True)
parts_rad, c_rad = place_by_loop(make_radio, lambda yw: G.rot_z(yw), (0, -3.35, 0.4), 78.0, 'radio')
def rad_mat(sn):
    if 'rivet' in sn: return 'gunmetal_steel'
    if 'holster' in sn or 'loop' in sn or 'backplate' in sn: return 'cordura_olive'
    if 'antenna' in sn or 'knob' in sn: return 'gunmetal_steel'
    return 'polymer_pad'
b_rad = builders_from_named(parts_rad, 'radio_v10', rad_mat)
items_smd['radio'] = B.combine_with_ref(ref, b_rad); items_centre['radio'] = (c_rad, 78.0)

# knife by loop interface, left hip (loop centre local (0,-2.26,-0.2), cant 0.12)
def make_knife(c, yaw):
    return G.field_knife_in_sheath(c, yaw_rad=yaw, cant_rad=0.12, detail=True)
parts_knf, c_knf = place_by_loop(make_knife, lambda yw: G.rot_z(yw) @ G.rot_x(0.12), (0, -2.26, -0.2), -6.0, 'knife')
def knf_mat(sn):
    if 'rivet' in sn: return 'gunmetal_steel'
    if 'handle' in sn or 'retention' in sn or 'loop' in sn: return 'belt_leather'
    if 'guard' in sn or 'pommel' in sn or 'snap' in sn or 'throat_band' in sn or 'tip_guard' in sn or 'muzzle' in sn or 'latch' in sn: return 'gunmetal_steel'
    return 'polymer_pad'
b_knf = builders_from_named(parts_knf, 'knife_v10', knf_mat)
items_smd['knife'] = B.combine_with_ref(ref, b_knf); items_centre['knife'] = (c_knf, -6.0)

for nm, smd in items_smd.items():
    audit_item(nm, smd)

arr_belt = B.smd_dict_to_arrays(belt_smd, tex_imgs)
arr_items = {nm: B.smd_dict_to_arrays(smd, tex_imgs) for nm, smd in items_smd.items()}
all_arr = [arr_belt] + list(arr_items.values())

cw2, ch2 = 400, 340
rows = []
# waist wide views
wide = []
allpts = pts_of(belt_smd).reshape(-1, 3)
for nm, smd in items_smd.items():
    allpts = np.vstack([allpts, pts_of(smd).reshape(-1, 3)])
for az_, el_, lab in [(180, 8, 'СЗАДИ (180°)'), (90, 8, 'СЛЕВА (90°)'), (-90, 8, 'СПРАВА (-90°)'), (38, 12, '3/4 СПЕРЕДИ (38°)')]:
    bnd = focus_bounds(allpts, az_, el_, 5.0)
    wide.append((B.render_scene_ortho([arr_body] + all_arr, az_, el_, (cw2 - 10, ch2 - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd), lab))
rows.append(('ПОЯС v10 — новый порядок: подсумки спереди L/R, нож слева, рация сзади-слева, фляга сзади-справа', wide))
for nm in ('pouch_L', 'pouch_R', 'knife', 'radio', 'canteen'):
    c_, ang_ = items_centre[nm]
    az_c = ang_ + 90.0
    P = pts_of(items_smd[nm]).reshape(-1, 3)
    bnd = focus_bounds(np.vstack([P, belt_verts]), az_c, 8, 4.0)
    t_iso = B.render_scene_ortho([arr_belt, arr_items[nm]], az_c, 8, (cw2 - 10, ch2 - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd)
    t_on = B.render_scene_ortho([arr_body, arr_belt, arr_items[nm]], az_c, 8, (cw2 - 10, ch2 - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd)
    bnd_s = focus_bounds(np.vstack([P, belt_verts]), az_c + 90, 8, 4.0)
    t_side = B.render_scene_ortho([arr_body, arr_belt, arr_items[nm]], az_c + 90, 8, (cw2 - 10, ch2 - 8), ss=2, bg=(28, 33, 42), bounds_override=bnd_s)
    rows.append((f'{nm}: снаружи+пояс / на теле / сбоку (петля на ремне)', [(t_iso, 'ИЗОЛЯЦИЯ'), (t_on, 'НА ТЕЛЕ'), (t_side, 'СБОКУ: стык с ремнём')]))
H = 92 + len(rows) * (ch2 + 26)
im3 = Image.new('RGB', (cw2 * 3 + 24, H), (22, 26, 33))
dr3 = ImageDraw.Draw(im3)
dr3.text((14, 10), "ПОЯС v10 — ЛОГИКА РАЗМЕЩЕНИЯ: порядок вокруг пояса + петля каждого предмета на полосе ремня", fill=(240, 244, 250), font=f_t)
dr3.text((14, 38), "подсумки спереди (L -38° / R -142°) · нож слева (-6°) · рация сзади-слева (78°) · фляга сзади-справа (126°)", fill=(168, 188, 210), font=f_s)
for ri, (title, tiles) in enumerate(rows):
    y0 = 92 + ri * (ch2 + 26)
    for ci, (tile, lab) in enumerate(tiles):
        im3.paste(tile, (10 + ci * cw2, y0))
        dr3.text((14 + ci * cw2, y0 + ch2 + 3), lab, fill=(190, 206, 224), font=f_s)
    dr3.text((14, y0 - 20), title, fill=(208, 222, 240), font=f_l)
im3.save(OUT / 'belt10_plate.jpg', quality=94)
print('belt plate saved')
(OUT / 'qa.json').write_text(json.dumps({'armbands': arm_results}, indent=2))
print('DONE')
