"""Prototype v11 exact forms: LC-2 pouch / LC-2 canteen cover / PRC-148 radio / knife stone pocket.
Outputs /tmp/study11/{items_iso1,items_iso2,items_onbody}.jpg + clearance prints."""
import sys, math
sys.path.insert(0, 'scripts')
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import smd_geomlib as G
import build_training_gear_v3 as B

OUT = Path('/tmp/study11'); TEX = OUT / 'tex'
OUT.mkdir(parents=True, exist_ok=True); TEX.mkdir(parents=True, exist_ok=True)

mats = B.make_special_textures(TEX)
mats['stitch_cream'] = G.make_material_textures(TEX, 'stitch_cream', (214, 202, 175), style='cordura', size=256, seed=97)
tex_imgs = B.load_tex_images(mats)

def get_font(size=14, bold=False):
    pth = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    try:
        return ImageFont.truetype(pth, size)
    except Exception:
        return ImageFont.load_default()

f_t, f_s = get_font(17, True), get_font(12)

def builders_from(parts, prefix, matfn):
    by = {}
    for sn, P, U in parts:
        m = matfn(sn)
        bb = by.setdefault(m, G.MeshBuilder(f'{prefix}_{m}', m))
        bb.add_solid(P, U, bone='ValveBiped.Bip01_Pelvis', sub_name=sn)
    return list(by.values())

def pouch_mat(sn):
    if 'stitch' in sn: return 'stitch_cream'
    if 'snap' in sn or 'clasp' in sn: return 'gunmetal_steel'
    return 'cordura_olive'

def can_mat(sn):
    if 'stitch' in sn: return 'stitch_cream'
    if 'snap' in sn: return 'gunmetal_steel'
    if 'knurl' in sn or 'cap' in sn or sn == 'canteen_body': return 'polymer_pad'
    return 'cordura_tan'

def rad_mat(sn):
    if 'stitch' in sn or 'indicator' in sn: return 'stitch_cream'
    if 'rivet' in sn or 'snap' in sn or 'screw' in sn or 'screen' in sn or 'nameplate' in sn: return 'gunmetal_steel'
    if 'holster' in sn or 'loop' in sn or 'sleeve' in sn or 'backplate' in sn: return 'cordura_olive'
    return 'polymer_pad'

def knf_mat(sn):
    if 'stitch' in sn: return 'stitch_cream'
    if 'rivet' in sn or 'guard' in sn or 'pommel' in sn or 'snap' in sn: return 'gunmetal_steel'
    if 'handle' in sn or 'retention' in sn or 'loop' in sn or 'hanger' in sn: return 'belt_leather'
    return 'cordura_olive'

REF_SMD = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd').smd

def arr_of(builders):
    smd = {'nodes': {0: ('', -1)}, 'triangles': []}
    for b in builders:
        d = b.to_smd_dict(REF_SMD)
        for mn, tris in d['triangles']:
            smd['triangles'].append((mn, tris))
    return B.smd_dict_to_arrays(smd, tex_imgs)

Z3 = np.zeros(3)
pouch_parts = G.alice_mag_pouch_v11(Z3, (10.2, 5.4, 12.6))
can_parts = G.lc2_canteen_cover_v11(Z3, detail=True)
rad_parts = G.prc148_radio_v11(Z3, detail=True)
knf_parts = G.field_knife_in_sheath_v11(Z3, detail=True)
arrs = {
    'pouch': arr_of(builders_from(pouch_parts, 'pouch', pouch_mat)),
    'canteen': arr_of(builders_from(can_parts, 'canteen', can_mat)),
    'radio': arr_of(builders_from(rad_parts, 'radio', rad_mat)),
    'knife': arr_of(builders_from(knf_parts, 'knife', knf_mat)),
}

def plate(rows, fname, title, cw=430, ch=430):
    W = cw * len(rows[0][1]); H = ch * len(rows) + 64
    img = Image.new('RGB', (W, H), (18, 22, 28))
    dr = ImageDraw.Draw(img)
    dr.text((14, 10), title, font=f_t, fill=(225, 230, 238))
    for ri, (label, tiles) in enumerate(rows):
        dr.text((14, 44 + ri * ch), label, font=f_s, fill=(150, 165, 185))
        for ci, (arr, az, el, sub) in enumerate(tiles):
            t = B.render_scene_ortho([arr], az, el, (cw - 12, ch - 34), ss=2, bg=(28, 33, 42), pad_frac=0.90)
            img.paste(t, (ci * cw + 6, 64 + ri * ch))
            dr.text((ci * cw + 14, 64 + ri * ch + ch - 26), sub, font=f_s, fill=(180, 192, 208))
    p = OUT / fname
    img.save(p, quality=90)
    print('saved', p)

plate([
    ('LC-2 pouch', [(arrs['pouch'], 180, 8, 'FRONT (+Y)'), (arrs['pouch'], 135, 10, '3/4'), (arrs['pouch'], 90, 6, 'side +X'), (arrs['pouch'], 0, 8, 'back')]),
    ('LC-2 canteen cover', [(arrs['canteen'], 180, 8, 'FRONT (+Y)'), (arrs['canteen'], 135, 10, '3/4'), (arrs['canteen'], 0, 8, 'back: loops')]),
], 'items_iso1.jpg', 'v11 exact forms — pouch / canteen cover (isolation)')

plate([
    ('PRC-148 radio', [(arrs['radio'], 180, 8, 'FRONT (+Y)'), (arrs['radio'], 135, 10, '3/4'), (arrs['radio'], 90, 6, 'side +X PTT'), (arrs['radio'], 0, 8, 'back')]),
    ('Knife + stone pocket', [(arrs['knife'], 180, 8, 'FRONT (+Y)'), (arrs['knife'], 90, 6, 'side'), (arrs['knife'], 0, 8, 'BACK: pocket')]),
], 'items_iso2.jpg', 'v11 exact forms — PRC-148 / knife (isolation)')

# ---- on-body check with belt ----
body = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
belt_l, belt_hw, sl = B.build_tactical_belt_v3(body, z_center=104.0, gap_cm=0.88, belt_w_cm=4.8, detail=True)
arr_body = B.smd_dict_to_arrays(body.smd, {}, (92, 102, 118))
arr_belt = arr_of([belt_l, belt_hw])

def belt_pt(ang_deg, off=1.17):
    a = math.radians(ang_deg)
    idx = int(round((a % (2 * math.pi)) / (2 * math.pi) * len(sl['r']))) % len(sl['r'])
    Rb = float(sl['r'][idx]) + off
    return np.array([sl['ctr_xy'][0] + Rb * math.cos(a), sl['ctr_xy'][1] + Rb * math.sin(a), 104.0]), a

def place_loop(ang_deg, fn, loop_local):
    bp, a = belt_pt(ang_deg)
    yaw = a - 0.5 * math.pi
    c = bp - G.rot_z(yaw) @ np.asarray(loop_local, float)
    parts = fn(c, yaw)
    clr = body.signed_clearance_cm(np.concatenate([np.asarray(P).reshape(-1, 3) for _, P, _ in parts]), region='torso').min()
    return parts, float(clr)

# canteen placement mirrors builder _place_canteen (chord yaw, tilt in centre calc, shifts)
def place_canteen_study():
    ang_c = math.radians(126.0)
    idx_c = int(round((ang_c % (2 * math.pi)) / (2 * math.pi) * len(sl['r']))) % len(sl['r'])
    Rb_c = float(sl['r'][idx_c]) + 1.17
    dth = math.atan2(3.51, Rb_c)
    Bp, _a1 = belt_pt(126.0 + math.degrees(dth)); Bm, _a2 = belt_pt(126.0 - math.degrees(dth))
    chord = Bp - Bm
    Xdir = -chord / np.linalg.norm(chord)
    yaw = math.atan2(Xdir[1], Xdir[0])
    Rf = G.rot_z(yaw) @ G.rot_x(0.06)
    c = 0.5 * (Bp + Bm) - Rf @ np.array([0.0, -4.67, 5.5])
    a_c = math.radians(126.0)
    u_r = np.array([math.cos(a_c), math.sin(a_c), 0.0])
    parts = G.lc2_canteen_cover_v11(c, yaw_rad=yaw, tilt_rad=0.06, detail=True)
    clr = body.signed_clearance_cm(np.concatenate([np.asarray(P).reshape(-1, 3) for _, P, _ in parts]), region='torso').min()
    steps = 0
    while clr < 0.30 and steps < 3:
        c = c + u_r * 0.12
        parts = G.lc2_canteen_cover_v11(c, yaw_rad=yaw, tilt_rad=0.06, detail=True)
        clr = body.signed_clearance_cm(np.concatenate([np.asarray(P).reshape(-1, 3) for _, P, _ in parts]), region='torso').min()
        steps += 1
    print(f'canteen study placement: clr={clr:+.3f} shifts={steps}')
    return parts, float(clr)
can_p, can_clr = place_canteen_study()
rad_p, rad_clr = place_loop(78.0, lambda c, yw: G.prc148_radio_v11(c, yaw_rad=yw, detail=True), (0, -3.35, 0.4))
knf_p, knf_clr = place_loop(-6.0, lambda c, yw: G.field_knife_in_sheath_v11(c, yaw_rad=yw, cant_rad=0.12, detail=True), (0, -2.26, -0.2))
print(f'clr canteen={can_clr:+.3f} radio={rad_clr:+.3f} knife={knf_clr:+.3f}')

# pouch via clearance search on the v11 core
ang = math.radians(-38.0); yaw = ang - 0.5 * math.pi
idx = int(round((ang % (2 * math.pi)) / (2 * math.pi) * len(sl['r']))) % len(sl['r'])
r_init = float(sl['r'][idx]) + 3.8
c_init = np.array([sl['ctr_xy'][0] + r_init * math.cos(ang), sl['ctr_xy'][1] + r_init * math.sin(ang), 100.6])
c_pl = body.place_with_clearance(lambda c: [P for _, P, _ in G.alice_mag_pouch_v11(c, (10.2, 5.4, 12.6), yaw_rad=yaw)],
                                 c_init, np.array([math.cos(ang), math.sin(ang), 0.0]), min_clr=1.62, region='torso')
pouch_p = G.alice_mag_pouch_v11(c_pl, (10.2, 5.4, 12.6), yaw_rad=yaw)
pouch_clr = body.signed_clearance_cm(np.concatenate([np.asarray(P).reshape(-1, 3) for _, P, _ in pouch_p]), region='torso').min()
print(f'clr pouch={pouch_clr:+.3f} at {np.round(c_pl, 1)}')

arrs_ob = {
    'pouch': arr_of(builders_from(pouch_p, 'pouch', pouch_mat)),
    'canteen': arr_of(builders_from(can_p, 'canteen', can_mat)),
    'radio': arr_of(builders_from(rad_p, 'radio', rad_mat)),
    'knife': arr_of(builders_from(knf_p, 'knife', knf_mat)),
}
scene = [arr_body, arr_belt, arrs_ob['pouch'], arrs_ob['canteen'], arrs_ob['radio'], arrs_ob['knife']]
cw, ch = 430, 470
img = Image.new('RGB', (cw * 4, ch + 64), (18, 22, 28))
dr = ImageDraw.Draw(img)
dr.text((14, 10), 'v11 items on body + belt v10 (front / 3-4 / right side / back)', font=f_t, fill=(225, 230, 238))
for ci, (az, el, sub) in enumerate([(0, 4, 'FRONT'), (38, 14, '3/4 FRONT'), (-90, 4, 'RIGHT SIDE'), (148, 10, '3/4 BACK')]):
    t = B.render_scene_ortho(scene, az, el, (cw - 12, ch - 30), ss=2, bg=(26, 31, 39), pad_frac=0.92)
    img.paste(t, (ci * cw + 6, 58))
    dr.text((ci * cw + 14, 58 + ch - 24), sub, font=f_s, fill=(180, 192, 208))
img.save(OUT / 'items_onbody.jpg', quality=90)
print('saved', OUT / 'items_onbody.jpg')
