"""Showcase plates for training_gear_v13: large studio renders of every item (isolation +
on-body composed from body/head + item SMDs, like the builder previews).
Input: built SMDs in training_gear_v13/. Output: training_gear_v13/showcase/*.jpg."""
import sys, math
sys.path.insert(0, 'scripts')
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import smd_geomlib as G
import smd_io_v26 as S
import build_training_gear_v3 as B

ROOT = Path('training_gear_v13')
OUT = ROOT / 'showcase'; OUT.mkdir(parents=True, exist_ok=True)
TEX = Path('/tmp/showtex'); TEX.mkdir(parents=True, exist_ok=True)
mats = B.make_special_textures(TEX)
mats['stitch_cream'] = G.make_material_textures(TEX, 'stitch_cream', (214, 202, 175), style='cordura', size=256, seed=97)
tex_imgs = B.load_tex_images(mats)
for _png in sorted((ROOT / 'materials').glob('*.png')):
    if _png.name.endswith('_normal.png'):
        continue
    tex_imgs[_png.stem] = np.array(Image.open(_png).convert('RGB').resize((256, 256), Image.Resampling.LANCZOS), dtype=np.float64)

def get_font(size=14, bold=False):
    pth = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf' if bold else '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
    try:
        return ImageFont.truetype(pth, size)
    except Exception:
        return ImageFont.load_default()

f_t, f_s = get_font(24, True), get_font(17)

def arr_of_smd(path):
    return B.smd_dict_to_arrays(S.read_smd(path), tex_imgs, (92, 102, 118))

def crop_one(a, zmin=92.0, xmax=34.0, zmax=None):
    P = a['P']; C = P.mean(axis=1)
    keep = (C[:, 2] > zmin) & (np.abs(C[:, 0]) < xmax)
    if zmax is not None:
        keep &= C[:, 2] < zmax
    out = dict(a)
    for kk, vv in a.items():
        if isinstance(vv, np.ndarray) and vv.ndim >= 1 and len(vv) == len(P):
            out[kk] = vv[keep]
    return out

def plate(rows, fname, title, cw=620, ch=620):
    W = cw * len(rows[0][1]); H = ch * len(rows) + 74
    img = Image.new('RGB', (W, H), (16, 20, 26))
    dr = ImageDraw.Draw(img)
    dr.text((16, 12), title, font=f_t, fill=(232, 238, 245))
    for ri, (label, tiles) in enumerate(rows):
        dr.text((16, 52 + ri * ch), label, font=f_s, fill=(150, 165, 185))
        for ci, (arr, az, el, sub) in enumerate(tiles):
            arrs = arr if isinstance(arr, list) else [arr]
            t = B.render_scene_ortho(arrs, az, el, (cw - 14, ch - 40), ss=2, bg=(26, 31, 40), pad_frac=0.90)
            img.paste(t, (ci * cw + 7, 74 + ri * ch))
            dr.text((ci * cw + 16, 74 + ri * ch + ch - 32), sub, font=f_s, fill=(190, 202, 216))
    p = OUT / fname
    img.save(p, quality=92)
    print('saved', p)

M = ROOT / 'models'
arr_body = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_04/army/office/body.smd'), {}, (92, 102, 118))
arr_head = B.smd_dict_to_arrays(S.read_smd('compile/v16/modelsrc/humans/male_04/army/office/head.smd'), {}, (172, 144, 122))
belt = arr_of_smd(M / 'tactical_belt_v13.smd')
pl = arr_of_smd(M / 'utility_pouch_v13_L.smd')
pr = arr_of_smd(M / 'utility_pouch_v13_R.smd')
can = arr_of_smd(M / 'canteen_v13.smd')
rad = arr_of_smd(M / 'tactical_radio_v13.smd')
knf = arr_of_smd(M / 'field_knife_sheath_v13.smd')
susp = arr_of_smd(M / 'lc2_suspenders_v13.smd')
aA = arr_of_smd(M / 'armband_v13_R.smd')
aB = arr_of_smd(ROOT / 'armband_training' / 'armband_B_medic_wwii.smd')
aC = arr_of_smd(ROOT / 'armband_training' / 'armband_C_usmc_duty.smd')
aD = arr_of_smd(ROOT / 'armband_training' / 'armband_D_tactical_id.smd')

hero = [arr_body, arr_head, belt, pl, pr, can, rad, knf, susp, aA]
plate([
    ('Комплект v13 на male_04 / office', [
        (hero, 0, 6, 'СПЕРЕДИ'), (hero, 38, 12, '3/4 СПЕРЕДИ'), (hero, 180, 6, 'СЗАДИ: лямки крест-накрест'), (hero, -90, 6, 'СБОКУ')]),
], '01_hero_showcase_v13.jpg', 'SHOWCASE v13 — полный комплект с лямками LC-2')

plate([
    ('Лямки LC-2 (надетая форма)', [
        (susp, 0, 6, 'СПЕРЕДИ'), (susp, 38, 12, '3/4'), (susp, 180, 6, 'СЗАДИ: X-перекрест'), (susp, 90, 8, 'СБОКУ: плечо')]),
], '02_suspenders_showcase_v13.jpg', 'SHOWCASE v13 — лямки LC-2 изолированно')

plate([
    ('Подсумок LC-2 (левый)', [(pl, -35, 8, 'БОК'), (pl, -85, 14, 'ТЫЛ: петли ремня'), (pl, 90, 6, 'ФРОНТ: клапан и застёжка')]),
    ('Чехол фляги LC-2', [(can, 121, 8, 'БОК'), (can, 170, 14, 'ФРОНТ'), (can, -59, 8, 'ТЫЛ: петли на ремне')]),
], '03_pouch_canteen_showcase_v13.jpg', 'SHOWCASE v13 — подсумок и чехол фляги')

plate([
    ('Рация AN/PRC-148', [(rad, 79, 8, 'БОК'), (rad, 125, 14, 'ФРОНТ 3/4'), (rad, 15, 6, 'ТЫЛ')]),
    ('Нож в ножнах', [(knf, -3, 8, 'ФРОНТ'), (knf, 45, 14, '3/4'), (knf, 177, 8, 'ТЫЛ: карман бруска')]),
], '04_radio_knife_showcase_v13.jpg', 'SHOWCASE v13 — рация и нож')

plate([
    ('Ремень тактический', [(belt, 0, 10, 'ФРОНТ: пряжка'), (belt, 180, 10, 'ТЫЛ'), (aA, -90, 10, 'Повязка A — MP, сбоку')]),
    ('Тренировочные варианты повязок', [(aB, -90, 10, 'B — медик'), (aC, -140, 12, 'C — USMC duty'), (aD, -140, 12, 'D — tactical ID')]),
], '05_belt_armbands_showcase_v13.jpg', 'SHOWCASE v13 — ремень и повязки')

crop = [crop_one(arr_body, zmax=160.0)] + [crop_one(a) for a in [belt, pl, pr, can, rad, knf, susp, aA]]
plate([
    ('Лямки на теле (верх торса)', [(crop, 0, 8, 'СПЕРЕДИ'), (crop, 38, 12, '3/4'), (crop, 180, 8, 'СЗАДИ')]),
], '06_suspenders_onbody_showcase_v13.jpg', 'SHOWCASE v13 — лямки на теле, крупно')
print('SHOWCASE DONE')
