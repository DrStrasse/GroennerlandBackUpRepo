"""Showcase plates for training_gear_v19: large studio renders of every item (isolation +
on-body composed from body/head + item SMDs, like the builder previews).
Input: built SMDs in training_gear_v19/. Output: training_gear_v19/showcase/*.jpg."""
import sys, math
sys.path.insert(0, 'scripts')
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFont
import smd_geomlib as G
import smd_io_v26 as S
import build_training_gear_v3 as B

ROOT = Path('training_gear_v19')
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
belt = arr_of_smd(M / 'tactical_belt_v19.smd')
pl = arr_of_smd(M / 'utility_pouch_v19_L.smd')
pr = arr_of_smd(M / 'utility_pouch_v19_R.smd')
can = arr_of_smd(M / 'canteen_v19.smd')
rad = arr_of_smd(M / 'tactical_radio_v19.smd')
knf = arr_of_smd(M / 'field_knife_sheath_v19.smd')
susp = arr_of_smd(M / 'lc2_suspenders_v13.smd')
aA = arr_of_smd(M / 'armband_v19_R.smd')
pack = arr_of_smd(M / 'alice_pack_v19.smd')
aB = arr_of_smd(ROOT / 'armband_training' / 'armband_B_medic_wwii.smd')
aC = arr_of_smd(ROOT / 'armband_training' / 'armband_C_usmc_duty.smd')
aD = arr_of_smd(ROOT / 'armband_training' / 'armband_D_tactical_id.smd')

hero = [arr_body, arr_head, belt, pl, pr, can, rad, knf, susp, aA, pack]
plate([
    ('Комплект v19 на male_04 / office', [
        (hero, 0, 6, 'СПЕРЕДИ'), (hero, 38, 12, '3/4 СПЕРЕДИ'), (hero, 180, 6, 'СЗАДИ: лямки крест-накрест'), (hero, -90, 6, 'СБОКУ')]),
], '01_hero_showcase_v19.jpg', 'SHOWCASE v19 — полный комплект с лямками LC-2')

plate([
    ('Лямки LC-2 (надетая форма)', [
        (susp, 0, 6, 'СПЕРЕДИ'), (susp, 38, 12, '3/4'), (susp, 180, 6, 'СЗАДИ: X-перекрест'), (susp, 90, 8, 'СБОКУ: плечо')]),
], '02_suspenders_showcase_v19.jpg', 'SHOWCASE v19 — лямки LC-2 изолированно')

plate([
    ('Подсумок LC-2 (левый)', [(pl, -35, 8, 'БОК'), (pl, -85, 14, 'ТЫЛ: петли ремня'), (pl, 90, 6, 'ФРОНТ: клапан и застёжка')]),
    ('Чехол фляги LC-2', [(can, 121, 8, 'БОК'), (can, 170, 14, 'ФРОНТ'), (can, -59, 8, 'ТЫЛ: петли на ремне')]),
], '03_pouch_canteen_showcase_v19.jpg', 'SHOWCASE v19 — подсумок и чехол фляги')

plate([
    ('Рация AN/PRC-148', [(rad, 79, 8, 'БОК'), (rad, 125, 14, 'ФРОНТ 3/4'), (rad, 15, 6, 'ТЫЛ')]),
    ('Нож в ножнах', [(knf, -3, 8, 'ФРОНТ'), (knf, 45, 14, '3/4'), (knf, 177, 8, 'ТЫЛ: карман бруска')]),
], '04_radio_knife_showcase_v19.jpg', 'SHOWCASE v19 — рация и нож')

plate([
    ('Ремень тактический', [(belt, 0, 10, 'ФРОНТ: пряжка'), (belt, 180, 10, 'ТЫЛ'), (aA, -90, 10, 'Повязка A — MP, сбоку')]),
    ('Тренировочные варианты повязок', [(aB, -90, 10, 'B — медик'), (aC, -140, 12, 'C — USMC duty'), (aD, -140, 12, 'D — tactical ID')]),
], '05_belt_armbands_showcase_v19.jpg', 'SHOWCASE v19 — ремень и повязки')

crop = [crop_one(arr_body, zmax=160.0)] + [crop_one(a) for a in [belt, pl, pr, can, rad, knf, susp, aA]]
plate([
    ('Лямки на теле (верх торса)', [(crop, 0, 8, 'СПЕРЕДИ'), (crop, 38, 12, '3/4'), (crop, 180, 8, 'СЗАДИ')]),
], '06_suspenders_onbody_showcase_v19.jpg', 'SHOWCASE v19 — лямки на теле, крупно')

plate([
    ('Рюкзак ALICE (изолированно)', [(pack, 180, 8, 'КАРМАНЫ: 3 шт, стропы, D-кольца'), (pack, 125, 14, '3/4 СЗАДИ'), (pack, 0, 8, 'РАМА H + ЛЯМКИ')]),
    ('Рюкзак ALICE на теле', [([arr_body, arr_head, pack], 180, 8, 'СЗАДИ'), ([arr_body, arr_head, pack], -40, 12, '3/4'), ([arr_body, arr_head, pack], 0, 8, 'СПЕРЕДИ: лямки и пояс')]),
], '08_alice_pack_showcase_v19.jpg', 'SHOWCASE v19 — рюкзак ALICE (мешок, крышка, H-рама, несущая система)')

# --- Plate 07: macro close-ups of small elements (v19 cleanup proof) ---
def _macro_tile(arr, az, el, size, crop_frac=None):
    t = B.render_scene_ortho([arr], az, el, size, ss=2, bg=(26, 31, 40), pad_frac=0.92)
    if crop_frac:
        x0, y0, x1, y1 = crop_frac
        t = t.crop((int(t.width * x0), int(t.height * y0), int(t.width * x1), int(t.height * y1)))
    return t.resize((640, 640), Image.Resampling.LANCZOS)

_tw = 640
_mimg = Image.new('RGB', (_tw * 2 + 24, 84 + _tw * 2 + 56), (16, 20, 26))
_mdr = ImageDraw.Draw(_mimg)
_mdr.text((16, 12), 'SHOWCASE v19 — макросъёмка мелких элементов', font=f_t, fill=(232, 238, 245))
_mdr.text((16, 48), 'Надписи повязок единым мешем · рация: клавиши/экран/винты посажены на панель · пряжка без ролика, люверсы на языке ремня', font=f_s, fill=(150, 165, 185))
_tiles07 = [
    ('Рация: LCD утоплен в безель, клавиши и винты на панели', _macro_tile(rad, 125, 10, (1100, 1100), (0.24, 0.16, 0.76, 0.84))),
    ('Пряжка: двойной прион, люверсы лежат на языке, строчка частая', _macro_tile(belt, 0, 14, (1500, 640), (0.35, 0.10, 0.65, 0.90))),
    ('Повязка A: буквы MP единым мешем, строчка по периметру', _macro_tile(aA, -90, 10, (900, 900))),
    ('Подсумок: застёжка-клапан и строчка без наложений в углах', _macro_tile(pl, 90, 10, (1000, 1000))),
]
for _ti, (_cap, _tile) in enumerate(_tiles07):
    _cx = 8 + (_ti % 2) * (_tw + 8)
    _cy = 84 + (_ti // 2) * (_tw + 8)
    _mimg.paste(_tile, (_cx, _cy))
    _mdr.text((_cx + 10, _cy + _tw - 30), _cap, font=f_s, fill=(208, 222, 240))
_mimg.save(OUT / '07_macro_smalls_v19.jpg', quality=92)
print('saved', OUT / '07_macro_smalls_v19.jpg')

print('SHOWCASE DONE')
