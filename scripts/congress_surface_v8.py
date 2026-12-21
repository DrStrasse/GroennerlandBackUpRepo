#!/usr/bin/env python3
"""Материалы пропов съезда v8: ткань, шёлк, эмаль, металл, кожа + логотип.

Отдельный слой от `dm_surface.py` (тот писал реакторные материалы в
`models/gr/props/darkmatter/`). Здесь всё пишется в `models/gr/props/congress/`
и закрывает три группы:

* **ткань** — красное полотнище, тёмно-красный, чёрный, шёлк наградной ленты:
  в VMT `$nocull 1` (полотнище — один лист, обратную сторону тоже видно),
  `$bumpmap` с плетением, приглушённый `$phong` (ткань не блестит как металл);
* **металл** — золото, серебро, бронза, никель, сталь, латунь: `$phong` +
  `$envmap`, нормал-мапа с прокатом, в альфе нормали — маска отражений;
* **эмаль и кожа** — заливка герба и наградных знаков: гладкая эмаль с
  сильным френелем, кожа с зерном.

Текстуры полотнищ и щитов режутся из вашего логотипа (тот же файл, что в
`sources/props_2026-12-19/art_src/groennerland_reich.jpg`).

    python3 scripts/congress_surface_v8.py --out /tmp/cgv8 --size 512 --proof /tmp/cg_proof.png
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


# переиспользуем шум/нормал-мапы/запись VTF из реакторного слоя материалов
_dms = _load("dm_surface", HERE / "dm_surface.py")
value_noise, fbm = _dms.value_noise, _dms.fbm
height_to_normal, _grad, _with_alpha = _dms.height_to_normal, _dms._grad, _dms._with_alpha
write_vtf = _dms.write_vtf

LIBDIR = "congress"
CDMAT = f"models/gr/props/{LIBDIR}/"
LOGO = HERE / ".." / "props" / "congress" / "art_src" / "groennerland_reich.jpg"
LOGO_ALT = HERE / ".." / "sources" / "props_2026-12-19" / "art_src" / "groennerland_reich.jpg"
EMBLEM_BOX = (23, 297, 679, 1179)
MONOGRAM_BOX = (150, 1320, 550, 1520)


# --------------------------------------------------------------------------- #
# текстуры
# --------------------------------------------------------------------------- #

def tex_cloth(size=512, base=(178, 22, 22), seed=31, weave=(6, 0.55), fold=0.35):
    """Ткань: плетение в бампе, мягкие замины, лёгкая разнотонность."""
    w = h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    period, strength = weave
    warp = 0.5 + 0.5 * np.cos(2 * np.pi * xx / period)
    weft = 0.5 + 0.5 * np.cos(2 * np.pi * yy / period)
    thread = np.maximum(warp, weft) * strength + 0.5 * (warp + weft) * (1.0 - strength)
    crease = fbm(w, h, base=3, octaves=4, seed=seed) * fold
    dirt = fbm(w, h, base=12, octaves=3, seed=seed + 7) * 0.25
    height = np.clip(thread * 0.55 + crease * 0.6, 0.0, 1.0)
    shade = 0.84 + 0.26 * height - dirt * 0.10
    rgb = np.stack([np.clip(base[i] * shade, 0, 255) for i in range(3)], axis=-1)
    return rgb, height


def tex_silk(size=512, stripes=((150, 16, 18), (16, 16, 18), (176, 26, 26)), seed=41):
    """Шёлк наградной ленты: полосы по ширине + мягкий блеск по основе."""
    w = h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    band = (yy / h * len(stripes)).astype(int) % len(stripes)
    rgb = np.zeros((h, w, 3), dtype=np.float64)
    for i, col in enumerate(stripes):
        rgb[band == i] = col
    sheen = 0.86 + 0.22 * (0.5 + 0.5 * np.cos(2 * np.pi * xx / 9.0))
    shade = fbm(w, h, base=5, octaves=3, seed=seed) * 0.10 + sheen
    rgb = np.stack([np.clip(rgb[..., i] * shade, 0, 255) for i in range(3)], axis=-1)
    height = 0.35 + 0.4 * (0.5 + 0.5 * np.cos(2 * np.pi * xx / 9.0)) * 0.5
    return rgb, height


def tex_enamel(size=256, base=(150, 18, 20), seed=51):
    """Эмаль: глубокая заливка, мелкие крапинки, почти без бампа."""
    w = h = size
    n = fbm(w, h, base=6, octaves=3, seed=seed)
    speck = (value_noise(w, h, 120, seed + 3) > 0.985).astype(np.float64)
    shade = 0.94 + 0.14 * n - speck * 0.10
    rgb = np.stack([np.clip(base[i] * shade, 0, 255) for i in range(3)], axis=-1)
    return rgb, n * 0.35


def tex_leather(size=512, base=(74, 46, 30), seed=61):
    """Кожа: зерно, потёртости, шов по краю не рисуем — он геометрией."""
    w = h = size
    grain = fbm(w, h, base=22, octaves=4, seed=seed)
    wear = fbm(w, h, base=5, octaves=3, seed=seed + 9)
    height = np.clip(grain * 0.8 + wear * 0.35, 0.0, 1.0)
    shade = 0.78 + 0.34 * height + wear * 0.10
    rgb = np.stack([np.clip(base[i] * shade, 0, 255) for i in range(3)], axis=-1)
    return rgb, height


def tex_goldstone(size=256, base=(206, 170, 92), seed=71, relief=0.0):
    """Металл: направленный прокат + мелкая ковка, `relief` — крупные замины.

    Волокно проката строится как одномерный сглаженный профиль, растянутый по
    высоте: именно он даёт «полосы» вдоль U. Двумерный шум на тонкой полосе
    (первые версии) давал вату без направления.
    """
    w = h = size
    roll = fbm(w, h, base=8, octaves=3, seed=seed)
    forge = fbm(w, h, base=3, octaves=4, seed=seed + 5)
    rng = np.random.default_rng(seed + 2)
    prof = rng.random(w).astype(np.float32)
    for kern in (9, 5, 3):
        kk = np.hanning(kern).astype(np.float32)
        prof = np.convolve(prof, kk / kk.sum(), mode="same").astype(np.float32)
    prof = (prof - prof.min()) / max(1e-6, float(prof.max() - prof.min()))
    streak = np.tile(prof[None, :], (h, 1))
    rng2 = np.random.default_rng(seed + 3)
    prof2 = rng2.random(w).astype(np.float32)
    kk = np.hanning(3).astype(np.float32)
    prof2 = np.convolve(prof2, kk / kk.sum(), mode="same")
    fine = np.tile(prof2[None, :], (h, 1))
    height = roll * 0.22 + streak * 0.55 + fine * 0.23 + forge * relief
    tone = np.clip(roll * 0.14 + streak * 0.72 + fine * 0.14, 0, 1)
    rgb = _grad(None, tuple(int(c * 0.70) for c in base),
                tuple(min(255, int(c * 1.20)) for c in base), tone)
    return rgb, np.clip(height, 0.0, 1.0)


GOLD = (232, 190, 96)
GOLD_DARK = (176, 138, 58)
SILVER = (198, 202, 208)
INK_RED = (168, 14, 18)
FIELD_RED = (176, 16, 18)


def _drawn_emblem(size=1024):
    """Эмблема для ткани, нарисованная в той же логике, что 3D-герб.

    Раньше на полотнище клеился кроп исходного логотипа: он приходил со своим
    фоном другого оттенка, и на флаге выходил тёмный прямоугольник. Теперь
    эмблема рисуется на прозрачном слое: лавровый венец, шестерня, меч, глобус.
    Слои: венец -> шестерня (кольцо с пробитым отверстием) -> меч -> квиллоны
    -> рукоять -> глобус. Клинок виден и над шестернёй, и под глобусом.
    """
    from PIL import Image, ImageDraw

    S = size
    art = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    cx = cy = S / 2.0
    r_out, r_in = S * 0.335, S * 0.238
    gold, dark, silver = GOLD + (255,), GOLD_DARK + (255,), SILVER + (255,)

    # --- лавровый венец: две ветви по нижней дуге, листья наружу -------------
    stem_r = S * 0.405
    for a0, a1 in ((96.0, 196.0), (84.0, -16.0)):
        d.arc([cx - stem_r, cy - stem_r, cx + stem_r, cy + stem_r],
              start=min(a0, a1), end=max(a0, a1), fill=gold, width=max(3, int(S * 0.010)))
    for side in (1, -1):
        for i in range(12):
            t = i / 11.0
            ang = math.radians(90 + side * (8 + 78 * t))
            rr = S * (0.432 - 0.008 * t)
            lx, ly = cx + rr * math.cos(ang), cy + rr * math.sin(ang)
            ll = S * (0.062 - 0.016 * t)
            lw = S * (0.019 - 0.005 * t)
            na = ang + math.radians(side * 58)
            ca, sa = math.cos(na), math.sin(na)
            nx, ny = ca * ll * 0.5, sa * ll * 0.5
            px, py = -sa * lw, ca * lw
            d.polygon([(lx + px, ly + py), (lx + nx, ly + ny), (lx - px, ly - py)], fill=gold)
            d.polygon([(lx + px * 0.55, ly + py * 0.55),
                       (lx - nx * 0.55 + px * 0.3, ly - ny * 0.55 + py * 0.3),
                       (lx - px * 0.55, ly - py * 0.55)], fill=gold)

    # --- шестерня: тело-кольцо с пробитым отверстием + зубцы ------------------
    d.ellipse([cx - r_out, cy - r_out, cx + r_out, cy + r_out], fill=gold)
    d.ellipse([cx - r_in, cy - r_in, cx + r_in, cy + r_in], fill=(0, 0, 0, 0))
    teeth = 18
    for i in range(teeth):
        a = math.radians(360.0 * i / teeth + 10.0)
        tr = r_out + (r_out - r_in) * 0.10
        tw = (r_out - r_in) * 0.23
        th = (r_out - r_in) * 0.50
        px, py = cx + tr * math.cos(a), cy + tr * math.sin(a)
        ca, sa = math.cos(a), math.sin(a)
        pts = [(px + dx * ca - dy * sa, py + dx * sa + dy * ca)
               for dx, dy in ((-tw, -th), (tw, -th), (tw, th), (-tw, th))]
        d.polygon(pts, fill=gold)

    # --- меч ------------------------------------------------------------------
    bw = S * 0.036
    d.polygon([(cx, cy - S * 0.485), (cx + bw, cy - S * 0.34), (cx + bw, cy + S * 0.19),
               (cx, cy + S * 0.225), (cx - bw, cy + S * 0.19), (cx - bw, cy - S * 0.34)],
              fill=gold, outline=dark)
    d.line([(cx, cy - S * 0.33), (cx, cy + S * 0.18)], fill=dark, width=max(2, int(S * 0.007)))
    d.rectangle([cx - S * 0.115, cy + S * 0.195, cx + S * 0.115, cy + S * 0.245],
                fill=gold, outline=dark, width=max(2, int(S * 0.006)))
    d.rectangle([cx - S * 0.021, cy + S * 0.245, cx + S * 0.021, cy + S * 0.395],
                fill=dark, outline=gold)
    d.ellipse([cx - S * 0.040, cy + S * 0.375, cx + S * 0.040, cy + S * 0.455],
              fill=gold, outline=dark)

    # --- глобус поверх клинка -------------------------------------------------
    gr = S * 0.135
    gy = cy + S * 0.015
    d.ellipse([cx - gr, gy - gr, cx + gr, gy + gr], fill=silver, outline=dark)
    lw = max(3, int(S * 0.007))
    d.ellipse([cx - gr * 0.44, gy - gr, cx + gr * 0.44, gy + gr], outline=gold, width=lw)
    d.ellipse([cx - gr, gy - gr * 0.46, cx + gr, gy + gr * 0.46], outline=gold, width=lw)
    d.line([(cx - gr, gy), (cx + gr, gy)], fill=gold, width=lw)
    return art


def _drawn_monogram(size=512, text="Г"):
    """Монограмма для узкого баннера: буква в лавровом полукруге."""
    from PIL import Image, ImageDraw, ImageFont

    art = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(art)
    try:
        font = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
                                  int(size * 0.78))
    except OSError:
        font = ImageFont.load_default()
    box = d.textbbox((0, 0), text, font=font)
    d.text(((size - (box[2] - box[0])) / 2 - box[0], (size - (box[3] - box[1])) / 2 - box[1]),
           text, font=font, fill=GOLD + (255,))
    return art


def _logo_image():
    from PIL import Image
    for p in (LOGO, LOGO_ALT):
        p = Path(os.path.normpath(p))
        if p.exists():
            return Image.open(p).convert("RGB")
    raise SystemExit(f"не найден логотип: {LOGO}")


def _fit_into(canvas, art, cx, cy, height=None, width=None):
    if height:
        k = height / art.height
        art = art.resize((max(1, round(art.width * k)), height), 1)
    elif width:
        k = width / art.width
        art = art.resize((width, max(1, round(art.height * k))), 1)
    canvas.alpha_composite(art.convert("RGBA"), (round(cx - art.width / 2), round(cy - art.height / 2)))
    return art



def _fit_into_wh(canvas, art, cx, cy, w, h):
    """Вписать арт в прямоугольник w x h без сохранения пропорций.

    Нужно для полотнищ: текстура 2:1 натягивается на ткань 1.5:1, и круглый
    герб на ней выходил вертикальным овалом. Здесь сжатие/растяжение считается
    заранее, чтобы на ткани эмблема снова стала круглой.
    """
    art = art.resize((max(1, int(w)), max(1, int(h))), 1)
    canvas.alpha_composite(art.convert("RGBA"),
                           (round(cx - art.width / 2), round(cy - art.height / 2)))
    return art


def tex_logo(size, kind, seed=81):
    """Полотнища и щиты: эмблема и монограмма вашего логотипа на красном поле."""
    from PIL import Image, ImageDraw

    w, h = size
    canvas = Image.new("RGBA", (w, h), FIELD_RED + (255,))
    height = fbm(w, h, base=6, octaves=3, seed=seed) * 0.4
    emblem = _drawn_emblem(1024)
    mono = _drawn_monogram(512, "Г")

    if kind in ("flag", "flag_wide"):
        # Текстура 2:1, а ткань у флагов 1.4...1.5:1 (настенный -- ровно 2:1).
        # Круглый герб в UV-прямоугольнике выходит овалом, поэтому по ширине
        # эмблему растягиваем на (w/h)/(aspect ткани): на ткани снова круг.
        cloth_aspect = 2.0 if kind == "flag_wide" else 1.45
        eh = int(h * 0.66)
        _fit_into_wh(canvas, emblem, w // 2, h // 2, int(eh * (w / h) / cloth_aspect), eh)
    elif kind == "banner_tall":
        _fit_into(canvas, emblem, w // 2, int(h * 0.36), height=int(h * 0.54))
        _fit_into(canvas, mono, w // 2, int(h * 0.80), height=int(h * 0.22))
    elif kind == "banner_wide":
        _fit_into(canvas, emblem, int(w * 0.14), h // 2, height=int(h * 0.82))
    elif kind == "emblem_panel":
        # щит панели 0.70 (выше, чем шире), текстура 1:1 -> растягиваем по ширине,
        # иначе круглая эмблема на панели читается овалом
        eh = int(h * 0.80)
        _fit_into_wh(canvas, emblem, w // 2, h // 2, int(eh * (w / h) / 0.70), eh)
    elif kind == "emblem_square":
        _fit_into(canvas, emblem, w // 2, h // 2, height=int(h * 0.88))
    else:
        raise SystemExit(f"unknown logo texture {kind!r}")

    # шов по кромке + плотный бамп ткани
    d = ImageDraw.Draw(canvas)
    inset = max(3, w // 90)
    d.rectangle([inset, inset, w - 1 - inset, h - 1 - inset], outline=(120, 10, 12, 255), width=inset)
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    weave = 0.5 + 0.5 * np.cos(2 * np.pi * xx / max(3.0, w / 170.0))
    height = np.clip(height * 0.6 + weave * 0.5, 0.0, 1.0)

    # кромка чуть темнее — читается как подгиб
    arr = np.asarray(canvas.convert("RGB")).astype(np.float64)
    edge = np.minimum(np.minimum(xx, w - 1 - xx), np.minimum(yy, h - 1 - yy)) < inset * 2.2
    arr[edge] *= 0.82
    return arr, height


def tex_mic_weave(size=256, seed=91):
    """Сетка капсюля: плетение с металлическим блеском (тайлится)."""
    w = h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float64)
    cell = size / 16.0
    fx, fy = (xx % cell) / cell - 0.5, (yy % cell) / cell - 0.5
    hole = np.clip(1.0 - np.sqrt(fx * fx + fy * fy) * 2.3, 0.0, 1.0)
    wire = 1.0 - hole
    height = wire * 0.9
    shade = 0.30 + 0.70 * wire
    rgb = np.stack([np.clip(c * shade, 0, 255) for c in (150, 154, 160)], axis=-1)
    return rgb, height


# --------------------------------------------------------------------------- #
# библиотека материалов
# --------------------------------------------------------------------------- #

MATERIALS = {
    # --- ткань ------------------------------------------------------------- #
    "gr_flag": dict(kind="logo", logo="flag", size=(2048, 1024), surfaceprop="cloth",
                    nocull=True, phong=True, phongexponent=6, phongboost=0.55,
                    envmaptint=(0.16, 0.16, 0.18), bump_scale=0.7),
    "gr_flag_wall": dict(kind="logo", logo="flag_wide", size=(2048, 1024), surfaceprop="cloth",
                         nocull=True, phong=True, phongexponent=6, phongboost=0.55,
                         envmaptint=(0.16, 0.16, 0.18), bump_scale=0.7),
    "gr_banner_tall": dict(kind="logo", logo="banner_tall", size=(512, 1024), surfaceprop="cloth",
                           nocull=True, phong=True, phongexponent=6, phongboost=0.5,
                           envmaptint=(0.14, 0.14, 0.16), bump_scale=0.8),
    "gr_banner_wide": dict(kind="logo", logo="banner_wide", size=(2048, 512), surfaceprop="cloth",
                           nocull=True, phong=True, phongexponent=6, phongboost=0.5,
                           envmaptint=(0.14, 0.14, 0.16), bump_scale=0.8),
    "gr_emblem_panel": dict(kind="logo", logo="emblem_panel", size=(1024, 1024), surfaceprop="cloth",
                            nocull=True, phong=True, phongexponent=8, phongboost=0.6,
                            envmaptint=(0.16, 0.16, 0.18), bump_scale=0.6),
    "gr_emblem_square": dict(kind="logo", logo="emblem_square", size=(512, 512), surfaceprop="cloth",
                             nocull=True, phong=True, phongexponent=8, phongboost=0.6,
                             envmaptint=(0.16, 0.16, 0.18), bump_scale=0.6),
    "gr_cloth_red": dict(kind="cloth", tex=dict(base=(176, 22, 24), seed=31),
                         surfaceprop="cloth", nocull=True, bump_scale=0.9),
    "gr_cloth_deep": dict(kind="cloth", tex=dict(base=(126, 16, 18), seed=32, weave=(5, 0.5)),
                          surfaceprop="cloth", nocull=True, bump_scale=0.9),
    "gr_cloth_black": dict(kind="cloth", tex=dict(base=(38, 36, 40), seed=33, weave=(7, 0.45)),
                           surfaceprop="cloth", nocull=True, bump_scale=0.85),
    "gr_silk_ribbon": dict(kind="silk", surfaceprop="cloth", nocull=True, bump_scale=0.45),
    "gr_fringe": dict(kind="cloth", tex=dict(base=(206, 170, 92), seed=34, weave=(3, 0.9)),
                      surfaceprop="cloth", nocull=True, phong=True, phongexponent=16,
                      phongboost=0.8, envmaptint=(0.42, 0.36, 0.22), bump_scale=1.1),
    # --- металл ------------------------------------------------------------ #
    "gr_gold": dict(kind="gold", tex=dict(base=(214, 176, 96), seed=71),
                    surfaceprop="metal", bump_scale=0.9, envmaptint=(0.52, 0.46, 0.30),
                    phongexponent=24, phongboost=1.7),
    "gr_silver": dict(kind="gold", tex=dict(base=(208, 212, 218), seed=72),
                      surfaceprop="metal", bump_scale=0.8, envmaptint=(0.44, 0.46, 0.50),
                      phongexponent=30, phongboost=1.5),
    "gr_bronze": dict(kind="gold", tex=dict(base=(158, 112, 68), seed=73, relief=0.4),
                      surfaceprop="metal", bump_scale=1.0, envmaptint=(0.34, 0.28, 0.20),
                      phongexponent=20, phongboost=1.2),
    "gr_nickel": dict(kind="gold", tex=dict(base=(178, 182, 186), seed=74),
                      surfaceprop="metal", bump_scale=0.7, envmaptint=(0.38, 0.40, 0.44),
                      phongexponent=34, phongboost=1.3),
    "gr_steel": dict(kind="gold", tex=dict(base=(118, 124, 132), seed=75),
                     surfaceprop="metal", bump_scale=0.8, envmaptint=(0.34, 0.36, 0.40),
                     phongexponent=28, phongboost=1.5),
    "gr_brass": dict(kind="gold", tex=dict(base=(176, 140, 74), seed=76),
                     surfaceprop="metal", bump_scale=0.8, envmaptint=(0.42, 0.38, 0.26),
                     phongexponent=22, phongboost=1.4),
    "gr_black": dict(kind="cloth", tex=dict(base=(40, 40, 44), seed=35, weave=(9, 0.25)),
                     surfaceprop="default", bump_scale=0.35, phong=True, phongexponent=18,
                     phongboost=0.7, envmaptint=(0.18, 0.18, 0.20)),
    # --- эмаль, кожа, дерево ----------------------------------------------- #
    "gr_enamel_red": dict(kind="enamel", tex=dict(base=(148, 18, 20), seed=51),
                          surfaceprop="glass", bump_scale=0.35, phongexponent=48,
                          phongboost=2.2, envmaptint=(0.40, 0.30, 0.30),
                          fresnel=(0.06, 0.20, 0.92)),
    "gr_enamel_black": dict(kind="enamel", tex=dict(base=(26, 24, 26), seed=52),
                            surfaceprop="glass", bump_scale=0.3, phongexponent=52,
                            phongboost=2.0, envmaptint=(0.26, 0.26, 0.30),
                            fresnel=(0.06, 0.20, 0.92)),
    "gr_leather": dict(kind="leather", surfaceprop="leather", bump_scale=1.1,
                       phong=True, phongexponent=10, phongboost=0.5,
                       envmaptint=(0.16, 0.14, 0.12)),
    "gr_wood_mid": dict(kind="wood", tex=dict(base=(120, 82, 52), seed=27, grain=0.55),
                        surfaceprop="wood", bump_scale=0.9),
    "gr_wood_dark": dict(kind="wood", tex=dict(base=(86, 56, 36), seed=28, grain=0.65),
                         surfaceprop="wood", bump_scale=1.05, phong=True,
                         phongexponent=12, phongboost=0.6, envmaptint=(0.18, 0.14, 0.10)),
    # --- микрофоны (те же имена, что в v7: перенесённые модели их ждут) ----- #
    "gr_mic_grille": dict(kind="mic_weave", surfaceprop="metal", bump_scale=1.2,
                          phong=True, phongexponent=20, phongboost=1.1,
                          envmaptint=(0.30, 0.32, 0.34)),
    "gr_mic_knurl": dict(kind="gold", tex=dict(base=(112, 114, 120), seed=77),
                         surfaceprop="metal", bump_scale=1.3, envmaptint=(0.30, 0.32, 0.34),
                         phongexponent=26, phongboost=1.2),
    "gr_mic_body": dict(kind="cloth", tex=dict(base=(54, 54, 60), seed=36, weave=(10, 0.2), fold=0.15),
                        surfaceprop="default", bump_scale=0.4, phong=True,
                        phongexponent=14, phongboost=0.6, envmaptint=(0.16, 0.16, 0.18)),
    "gr_mic_cable": dict(kind="cloth", tex=dict(base=(34, 34, 38), seed=37, weave=(6, 0.3), fold=0.1),
                         surfaceprop="default", bump_scale=0.5, phong=True,
                         phongexponent=10, phongboost=0.5, envmaptint=(0.12, 0.12, 0.14)),
    "gr_mic_steel": dict(kind="gold", tex=dict(base=(134, 138, 146), seed=78),
                         surfaceprop="metal", bump_scale=0.9, envmaptint=(0.36, 0.38, 0.42),
                         phongexponent=30, phongboost=1.4),
}


def tex_wood(size=512, base=(122, 84, 54), seed=27, grain=0.55, rings=9.0):
    """Дерево: годовые кольца поперёк волокна + мелкий ворс вдоль него.

    Дерево в наборе нужно для древков, трибуны и подставки флажка; в v7
    `gr_wood_dark` был собран на кожаной текстуре (зерно вместо волокна),
    здесь волокно настоящее: медленный синус по V, промодулированный шумом,
    плюс вытянутый вдоль U ворс.
    """
    n = fbm(size, size, base=8, octaves=4, seed=seed)
    warp = fbm(size, size, base=3, octaves=3, seed=seed + 1)
    yy = np.linspace(0.0, 1.0, size, dtype=np.float32)[:, None]
    lines = 0.5 + 0.5 * np.sin((yy * rings + 0.55 * warp) * 2.0 * np.pi)
    fib = value_noise(6, size, 3, seed + 2)          # (size, 6) — тянем по U
    fib = np.repeat(fib, size // 6 + 1, axis=1)[:, :size]
    shade = (0.72 + 0.28 * lines) * (0.90 + 0.10 * n) * (0.94 + 0.06 * fib)
    rgb = np.stack([base[0] * shade, base[1] * shade, base[2] * shade], axis=-1)
    rgb = np.clip(rgb, 0, 255).astype(np.float32)
    height = 0.55 * lines + 0.25 * n + 0.20 * fib
    return rgb, np.clip(height * grain, 0.0, 1.0).astype(np.float32)


# --------------------------------------------------------------------------- #
# VMT
# --------------------------------------------------------------------------- #

def vmt_text(name, spec, has_normal=True):
    bt = f"{CDMAT}{name}"
    out = ['"VertexLitGeneric"', "{",
           f'\t"$basetexture" "{bt}"',
           f'\t"$surfaceprop" "{spec.get("surfaceprop", "metal")}"',
           '\t"$model" "1"']
    if has_normal and spec.get("bump_scale", 1.0) > 0.0:
        out.append(f'\t"$bumpmap" "{bt}_normal"')
        out.append('\t"$normalmapalphaenvmapmask" "1"')
    if spec.get("phong", True):
        out.append('\t"$phong" "1"')
        out.append(f'\t"$phongexponent" "{spec.get("phongexponent", 12)}"')
        out.append(f'\t"$phongboost" "{spec.get("phongboost", 1.2)}"')
        fr = spec.get("fresnel", (0.10, 0.28, 0.85))
        out.append('\t"$phongfresnelranges" "[%.2f %.2f %.2f]"' % tuple(fr))
    out.append('\t"$envmap" "env_cubemap"')
    out.append('\t"$envmaptint" "[%.2f %.2f %.2f]"' % tuple(spec.get("envmaptint", (0.30, 0.30, 0.32))))
    if spec.get("nocull"):
        out.append('\t"$nocull" "1"')
    out.append("}")
    return "\n".join(out) + "\n"


def _pad_pow2(img):
    W, H = 1, 1
    while W < img.shape[1]:
        W *= 2
    while H < img.shape[0]:
        H *= 2
    if (H, W) == img.shape[:2]:
        return img
    out = np.zeros((H, W, img.shape[2]), dtype=img.dtype)
    out[H - img.shape[0]:, :img.shape[1]] = img          # Source растёт вверх
    return out


def build(out_root, size=512, verbose=True):
    from PIL import Image

    matdir = Path(out_root) / "materials" / "models" / "gr" / "props" / LIBDIR
    matdir.mkdir(parents=True, exist_ok=True)
    info = {}
    for name, spec in MATERIALS.items():
        kind = spec["kind"]
        tex = spec.get("tex", {})
        if kind == "logo":
            w, h = spec["size"]
            rgb, height = tex_logo((w, h), spec["logo"])
        elif kind == "cloth":
            rgb, height = tex_cloth(size=size, **tex)
        elif kind == "silk":
            rgb, height = tex_silk(size=size)
        elif kind == "enamel":
            rgb, height = tex_enamel(size=min(size, 256), **tex)
        elif kind == "wood":
            rgb, height = tex_wood(size=size, **tex)
        elif kind == "leather":
            rgb, height = tex_leather(size=size, **tex)
        elif kind == "gold":
            rgb, height = tex_goldstone(size=size, **tex)
        elif kind == "mic_weave":
            rgb, height = tex_mic_weave(size=min(size, 256))
        else:
            raise SystemExit(f"unknown material kind {kind!r}")

        rgba = _with_alpha(rgb, 1.0)
        rgba = _pad_pow2(rgba)
        if rgba.shape[0] != height.shape[0] or rgba.shape[1] != height.shape[1]:
            height = np.pad(height, ((rgba.shape[0] - height.shape[0], 0),
                                     (0, rgba.shape[1] - height.shape[1])), mode="edge")
        vtf = write_vtf(str(matdir / f"{name}.vtf"), rgba)

        has_normal = False
        bs = spec.get("bump_scale", 1.0)
        if bs > 0.0:
            nrm = height_to_normal(height, strength=bs * 5.0)
            hn = (height - height.min()) / max(float(height.max() - height.min()), 1e-9)
            mask = np.clip(90 + 110 * hn, 40, 220).astype(np.uint8)
            nrm = np.dstack([nrm, mask])
            write_vtf(str(matdir / f"{name}_normal.vtf"), nrm)
            has_normal = True

        (matdir / f"{name}.vmt").write_text(vmt_text(name, spec, has_normal), encoding="utf-8")
        info[name] = {"vmt": f"{CDMAT}{name}.vmt", "vtf": vtf, "normal": has_normal,
                      "surfaceprop": spec.get("surfaceprop", "metal"),
                      "kind": kind, "qc_flags": []}
        if verbose:
            print(f"[material] {name:18s} {kind:10s} normal={'yes' if has_normal else 'no '}"
                  f" -> {name}.vmt")
    return info


def proof_sheet(out_path, out_root, size=170, cols=6):
    """Контрольный лист: все базовые текстуры набора с подписями."""
    from PIL import Image, ImageDraw

    matdir = Path(out_root) / "materials" / "models" / "gr" / "props" / LIBDIR
    pngs = [p for p in sorted(matdir.glob("*.png")) if not p.stem.endswith("_normal")]
    if not pngs:
        return None
    rows = (len(pngs) + cols - 1) // cols
    pad, cap = 8, 18
    W = cols * (size + pad) + pad
    H = rows * (size + pad + cap) + pad
    sheet = Image.new("RGB", (W, H), (32, 33, 37))
    d = ImageDraw.Draw(sheet)
    for i, f in enumerate(pngs):
        r, c = divmod(i, cols)
        im = Image.open(f).convert("RGB")
        im.thumbnail((size, size), Image.LANCZOS)
        x = pad + c * (size + pad)
        y = pad + r * (size + pad + cap)
        sheet.paste(im, (x, y))
        d.text((x, y + size + 3), f.stem, fill=(228, 228, 232))
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out_path)
    return sheet


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/cgv8")
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--proof", default=None)
    a = ap.parse_args()
    info = build(a.out, size=a.size)
    print(f"[materials] {len(info)} vmt/vtf -> {a.out}/materials/models/gr/props/{LIBDIR}")
    if a.proof:
        proof_sheet(a.proof, a.out)
        print(f"[proof] {a.proof}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
