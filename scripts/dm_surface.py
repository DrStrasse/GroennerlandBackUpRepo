#!/usr/bin/env python3
"""ДМ-4: материалы — нормал-мапы, альфа-каналы и правильные VMT.

Это отдельный слой, потому что до v6 материалы писались «одной строкой
$basetexture»: ни бампа, ни альфы, ни нормального описания стекла. Здесь
собирается библиотека материалов, где у каждого есть:

    albedo  (RGB) + alpha (A)   -> $basetexture
    normal  (tangent space)     -> $bumpmap
    (опц.)  карта свечения      -> $selfillum / $selfillummask

и VMT, в котором прописаны прозрачность, блик и окружение:

  * стекло        VertexLitGeneric + $translucent 1 + $nocull 1
                  (две стороны!), $envmap env_cubemap, $envmaptint,
                  $phong 1, $phongexponent, $phongboost,
                  $phongfresnelranges "(0.05 0.20 0.85)",
                  $surfaceprop "glass", $bumpmap — тонкий, чтобы
                  стекло не было «плоской плёнкой».
  * металл        $bumpmap + $envmap + $normalmapalphaenvmapmask 1
                  (альфа нормал-мапы = маска отражений — так блик
                  ложится по штриховке, а не по всей плоскости).
  * краска        $bumpmap (клёпка/рёбра), низкий $phongexponent.
  * плазма        $selfillum 1 + $selfillumtint + аддитивная альфа.

Соглашение по нормал-мапам: Source ждёт DirectX-конвенцию (зелёный канал
вниз). Генератор считает градиент по высоте и по умолчанию пишет
`flip_green=True`; для OpenGL-конвенции флаг снимается.

    python3 scripts/dm_surface.py --out props/darkmatter/art --proof
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
LIBDIR = "darkmatter"
CDMAT = f"models/gr/props/{LIBDIR}/"


# --------------------------------------------------------------------------- #
# текстурные примитивы (всё тайлится: шум и функции считаются по модулю)
# --------------------------------------------------------------------------- #

def _rng(seed):
    return np.random.default_rng(seed)


def value_noise(w, h, cells, seed=0):
    """Гладкий тайлящийся шум: решётка cells×cells, косинусная интерполяция."""
    g = _rng(seed).random((cells, cells))
    xs = np.linspace(0.0, cells, w, endpoint=False)
    ys = np.linspace(0.0, cells, h, endpoint=False)
    xi = np.floor(xs).astype(int) % cells
    yi = np.floor(ys).astype(int) % cells
    xf = xs - np.floor(xs)
    yf = ys - np.floor(ys)
    sx = 0.5 - 0.5 * np.cos(np.pi * xf)          # smoothstep по косинусу
    sy = 0.5 - 0.5 * np.cos(np.pi * yf)
    x1 = (xi + 1) % cells
    y1 = (yi + 1) % cells
    g00 = g[np.ix_(yi, xi)]
    g10 = g[np.ix_(yi, x1)]
    g01 = g[np.ix_(y1, xi)]
    g11 = g[np.ix_(y1, x1)]
    a = g00 * (1 - sx)[None, :] + g10 * sx[None, :]
    b = g01 * (1 - sx)[None, :] + g11 * sx[None, :]
    return a * (1 - sy)[:, None] + b * sy[:, None]


def fbm(w, h, base=4, octaves=4, seed=0, gain=0.5):
    out = np.zeros((h, w))
    amp, cells = 1.0, base
    for i in range(octaves):
        out += amp * value_noise(w, h, cells, seed + i * 17)
        amp *= gain
        cells = min(cells * 2, min(w, h) // 2)
    out -= out.min()
    return out / max(out.max(), 1e-9)


def height_to_normal(height, strength=2.0, flip_green=True):
    """Sobel по высоте -> RGB нормал-мапа (0..255). Тайлится, т.к. height тайлится."""
    h = height.astype(np.float64)
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx = -dx * strength
    ny = (-dy if flip_green else dy) * strength
    nz = np.ones_like(h)
    ln = np.sqrt(nx * nx + ny * ny + nz * nz)
    nx, ny, nz = nx / ln, ny / ln, nz / ln
    rgb = np.stack([(nx * 0.5 + 0.5), (ny * 0.5 + 0.5), (nz * 0.5 + 0.5)], axis=-1)
    return np.clip(rgb * 255.0, 0, 255).astype(np.uint8)


def _grad(rgb, c0, c1, t):
    return np.stack([c0[i] + (c1[i] - c0[i]) * t for i in range(3)], axis=-1)


def _with_alpha(rgb, alpha):
    a = np.asarray(alpha, dtype=np.float64)
    if a.ndim == 0:
        a = np.full(rgb.shape[:2], float(a))
    a = np.clip(a, 0.0, 1.0) * 255.0
    return np.dstack([rgb, a]).astype(np.uint8)


# --------------------------------------------------------------------------- #
# материалы
# --------------------------------------------------------------------------- #

def tex_glass(size=512, tint=(150, 190, 205), alpha=0.34, seed=1, frosted=0.0,
              thickness=0.55):
    """Стекло: плотное (высокий тинт + альфа 0.28…0.42), но прозрачное.

    Плотность даёт не «серость», а: тинт по краю (толще стекло — темнее),
    лёгкая неоднородность проката и микроцарапины в нормал-мапе.
    """
    w = h = size
    yy, xx = np.mgrid[0:h, 0:w]
    u = (xx / w - 0.5) * 2.0
    v = (yy / h - 0.5) * 2.0
    r = np.clip(np.sqrt(u * u + v * v) / 1.15, 0.0, 1.0)
    roll = fbm(w, h, base=3, octaves=4, seed=seed)            # неоднородность проката
    streak = value_noise(w, h, 48, seed + 5) * 0.35 + value_noise(w, h, 96, seed + 9) * 0.25
    t = np.clip(0.55 * r + 0.35 * roll + 0.10 * streak, 0.0, 1.0)
    dark = tuple(int(c * (0.62 - 0.12 * thickness)) for c in tint)
    light = tuple(min(255, int(c * 1.06)) for c in tint)
    rgb = _grad(None, dark, light, 1.0 - t)                    # к центру светлее
    speck = (value_noise(w, h, 128, seed + 3) > 0.965).astype(np.float64)
    rgb = np.clip(rgb + (speck * 26.0)[..., None], 0, 255)
    a = alpha * (0.86 + 0.28 * (1.0 - t)) + 0.05 * speck
    if frosted > 0.0:
        a = a * (1.0 + frosted * 0.55)
        rgb = rgb * (1.0 - 0.10 * frosted) + 235.0 * 0.10 * frosted
    return rgb, np.clip(a, 0.0, 1.0), (roll * 0.7 + streak * 0.3)


def tex_metal(size=512, base=(128, 134, 142), seed=2, brushed=True, ribs=0.0):
    """Сталь: штриховка проката в бампе, клёпка/рёбра — по желанию."""
    w = h = size
    roll = fbm(w, h, base=6, octaves=3, seed=seed)
    if brushed:
        streak = value_noise(w, h, 256, seed + 4) * 0.6 + value_noise(w, h, 64, seed + 6) * 0.4
        streak = np.repeat(streak.mean(axis=0)[None, :], h, axis=0) * 0.55 + streak * 0.45
    else:
        streak = np.zeros((h, w))
    height = roll * 0.8 + streak * 0.2
    if ribs > 0.0:
        yy, xx = np.mgrid[0:h, 0:w]
        period = max(8, int(w / max(ribs, 1.0)))
        rib = 0.5 + 0.5 * np.cos(2 * np.pi * xx / period)
        height = height * (0.55 + 0.45 * rib)
        rgb = _grad(None, base, tuple(min(255, int(c * 1.35)) for c in base), rib * 0.75 + roll * 0.25)
    else:
        rgb = _grad(None, tuple(int(c * 0.80) for c in base),
                    tuple(min(255, int(c * 1.12)) for c in base), roll * 0.75 + streak * 0.25)
    return rgb, height


def tex_paint(size=512, base=(78, 88, 96), seed=3, wear=0.35):
    w = h = size
    grain = fbm(w, h, base=8, octaves=4, seed=seed)
    chip = (value_noise(w, h, 96, seed + 11) > (1.0 - wear * 0.06)).astype(np.float64)
    chip = np.maximum(chip, (value_noise(w, h, 32, seed + 13) > 0.985).astype(np.float64))
    rgb = _grad(None, tuple(int(c * 0.82) for c in base),
                tuple(min(255, int(c * 1.14)) for c in base), grain)
    # сколы: под краской металл, он светлее и «злее» по бампу
    steel = np.array([148, 154, 162], dtype=np.float64)
    rgb = rgb * (1.0 - chip[..., None]) + steel * chip[..., None]
    height = grain * (1.0 - chip) + chip * 0.15
    return rgb, height


def tex_concrete(size=512, base=(96, 96, 98), seed=4):
    w = h = size
    n = fbm(w, h, base=5, octaves=5, seed=seed)
    pit = (value_noise(w, h, 160, seed + 21) > 0.972).astype(np.float64)
    rgb = _grad(None, tuple(int(c * 0.74) for c in base),
                tuple(min(255, int(c * 1.16)) for c in base), n)
    rgb = np.clip(rgb - (pit * 34.0)[..., None], 0, 255)
    height = n - pit * 0.7
    return rgb, height


def tex_plasma(size=512, base=(210, 236, 255), seed=5):
    """Ядро: яркая неоднородная плазма + альфа для аддитивного слоя."""
    w = h = size
    n = fbm(w, h, base=4, octaves=5, seed=seed)
    yy, xx = np.mgrid[0:h, 0:w]
    u, v = (xx / w - 0.5) * 2.0, (yy / h - 0.5) * 2.0
    r = np.clip(np.sqrt(u * u + v * v), 0.0, 1.0)
    core = np.clip(1.15 - r, 0.0, 1.0)
    t = np.clip(n * 0.55 + core * 0.75, 0.0, 1.0)
    rgb = _grad(None, tuple(int(c * 0.30) for c in base), base, t)
    alpha = np.clip(0.30 + 0.55 * t, 0.0, 1.0)
    return rgb, alpha, n


# --------------------------------------------------------------------------- #
# библиотека: имя -> (тип, параметры VMT)
# --------------------------------------------------------------------------- #

MATERIALS = {
    # --- стекло (то, ради чего всё: плотное, но прозрачное) --------------- #
    "dm_glass_clear": dict(kind="glass", tex=dict(tint=(168, 198, 208), alpha=0.30, seed=11),
                           surfaceprop="glass", phongboost=3.6, phongexponent=9,
                           fresnel=(0.05, 0.22, 0.95), envmaptint=(0.55, 0.60, 0.66),
                           bump_scale=0.35),
    "dm_glass_tint": dict(kind="glass", tex=dict(tint=(120, 170, 150), alpha=0.42, seed=12, thickness=0.9),
                          surfaceprop="glass", phongboost=3.0, phongexponent=14,
                          fresnel=(0.04, 0.18, 0.85), envmaptint=(0.32, 0.44, 0.40),
                          bump_scale=0.3),
    "dm_glass_deep": dict(kind="glass", tex=dict(tint=(84, 120, 132), alpha=0.52, seed=13, thickness=1.0),
                          surfaceprop="glass", phongboost=2.4, phongexponent=20,
                          fresnel=(0.03, 0.16, 0.80), envmaptint=(0.24, 0.30, 0.34),
                          bump_scale=0.25),
    "dm_glass_frost": dict(kind="glass", tex=dict(tint=(196, 208, 214), alpha=0.46, seed=14, frosted=0.7),
                           surfaceprop="glass", phongboost=1.6, phongexponent=30,
                           fresnel=(0.10, 0.30, 0.75), envmaptint=(0.40, 0.44, 0.48),
                           bump_scale=0.5),
    # --- металл ----------------------------------------------------------- #
    "dm_steel": dict(kind="metal", tex=dict(base=(126, 132, 140), seed=21),
                     surfaceprop="metal", phongboost=1.8, phongexponent=28,
                     envmaptint=(0.34, 0.36, 0.40), bump_scale=1.0),
    "dm_steel_dark": dict(kind="metal", tex=dict(base=(74, 78, 84), seed=22, brushed=True),
                          surfaceprop="metal", phongboost=1.5, phongexponent=36,
                          envmaptint=(0.24, 0.26, 0.30), bump_scale=0.9),
    "dm_brass": dict(kind="metal", tex=dict(base=(176, 146, 82), seed=23, brushed=False),
                     surfaceprop="metal", phongboost=2.2, phongexponent=22,
                     envmaptint=(0.55, 0.46, 0.30), bump_scale=0.7),
    "dm_copper": dict(kind="metal", tex=dict(base=(162, 104, 74), seed=24),
                      surfaceprop="metal", phongboost=2.0, phongexponent=26,
                      envmaptint=(0.46, 0.32, 0.26), bump_scale=0.8),
    "dm_ribbed": dict(kind="metal", tex=dict(base=(104, 110, 118), seed=25, ribs=14.0),
                      surfaceprop="metal", phongboost=1.6, phongexponent=18,
                      envmaptint=(0.30, 0.32, 0.36), bump_scale=1.2),
    # --- окрашенные и строительные --------------------------------------- #
    "dm_paint": dict(kind="paint", tex=dict(base=(74, 84, 92), seed=31),
                     surfaceprop="metal", phongboost=1.0, phongexponent=8,
                     envmaptint=(0.18, 0.20, 0.24), bump_scale=0.9),
    "dm_paint_dark": dict(kind="paint", tex=dict(base=(46, 50, 58), seed=32, wear=0.5),
                          surfaceprop="metal", phongboost=0.9, phongexponent=7,
                          envmaptint=(0.14, 0.15, 0.18), bump_scale=1.0),
    "dm_paint_red": dict(kind="paint", tex=dict(base=(112, 42, 38), seed=33),
                         surfaceprop="metal", phongboost=1.1, phongexponent=9,
                         envmaptint=(0.22, 0.14, 0.14), bump_scale=0.9),
    "dm_concrete": dict(kind="concrete", tex=dict(base=(98, 98, 100), seed=34),
                        surfaceprop="concrete", phongboost=0.35, phongexponent=5,
                        envmaptint=(0.10, 0.10, 0.11), bump_scale=1.4),
    # --- свечение --------------------------------------------------------- #
    "dm_plasma": dict(kind="plasma", tex=dict(base=(214, 240, 255), seed=41),
                      surfaceprop="glass", selfillum=True, selfillumtint=(1.9, 2.3, 2.6),
                      alpha_mode="additive", phong=False, bump_scale=0.0),
    "dm_lamp": dict(kind="paint", tex=dict(base=(236, 232, 214), seed=42),
                    surfaceprop="metal", selfillum=True, selfillumtint=(1.5, 1.5, 1.4),
                    phong=False, bump_scale=0.0),
}

GLASS_KINDS = {"glass"}


# --------------------------------------------------------------------------- #
# писатели VMT / VTF
# --------------------------------------------------------------------------- #

def vmt_text(name, spec, has_normal=True):
    """VMT для модели: стекло с $translucent, металл с бампом и кубмапой."""
    bt = f"{CDMAT}{name}"
    surf = spec.get("surfaceprop", "metal")
    out = ['"VertexLitGeneric"', "{",
           f'\t"$basetexture" "{bt}"',
           f'\t"$surfaceprop" "{surf}"',
           '\t"$model" "1"']
    if has_normal and spec.get("bump_scale", 1.0) > 0.0:
        out.append(f'\t"$bumpmap" "{bt}_normal"')
        out.append('\t"$normalmapalphaenvmapmask" "1"')
    if spec.get("phong", True):
        out.append('\t"$phong" "1"')
        out.append(f'\t"$phongexponent" "{spec.get("phongexponent", 12)}"')
        out.append(f'\t"$phongboost" "{spec.get("phongboost", 1.3)}"')
        fr = spec.get("fresnel", (0.10, 0.28, 0.85))
        out.append('\t"$phongfresnelranges" "[%.2f %.2f %.2f]"' % tuple(fr))
    out.append('\t"$envmap" "env_cubemap"')
    tint = spec.get("envmaptint", (0.35, 0.35, 0.35))
    out.append('\t"$envmaptint" "[%.2f %.2f %.2f]"' % tuple(tint))
    if "envmapcontrast" in spec:
        out.append(f'\t"$envmapcontrast" "{spec["envmapcontrast"]}"')
    if "envmapsaturation" in spec:
        out.append(f'\t"$envmapsaturation" "{spec["envmapsaturation"]}"')
    mode = spec.get("alpha_mode")
    if mode == "additive":
        out.append('\t"$additive" "1"')
        out.append('\t"$nocull" "1"')
    elif spec.get("translucent", spec.get("kind") in GLASS_KINDS):
        # именно $translucent: $alphatest даёт «дыру» вместо стекла
        out.append('\t"$translucent" "1"')
        out.append('\t"$nocull" "1"')          # видно и лицевую, и обратную сторону
        out.append('\t"$allowalphatocoverage" "1"')
    # NB: $mostlyopaque — команда QC, а не ключ VMT; её пишет сборщик модели
    if spec.get("selfillum"):
        out.append('\t"$selfillum" "1"')
        st = spec.get("selfillumtint", (1.0, 1.0, 1.0))
        out.append('\t"$selfillumtint" "[%.2f %.2f %.2f]"' % tuple(st))
    if spec.get("halflambert"):
        out.append('\t"$halflambert" "1"')
    out.append("}")
    return "\n".join(out) + "\n"


def write_vtf(path, rgba):
    """VTF BGRA8888 с альфой и мип-уровнями."""
    from PIL import Image
    from srctools.vtf import VTF, ImageFormats

    img = Image.fromarray(rgba, mode="RGBA")
    w, h = img.size
    vtf = VTF(w, h, fmt=ImageFormats.BGRA8888, thumb_fmt=ImageFormats.BGRA8888)
    vtf.get().copy_from(img.tobytes("raw", "RGBA"), ImageFormats.RGBA8888)
    try:
        vtf.compute_mipmaps()
    except Exception:
        pass
    with open(path, "wb") as fh:
        vtf.save(fh)
    img.save(os.path.splitext(path)[0] + ".png")
    return {"width": w, "height": h, "format": "BGRA8888"}


def build(out_root, size=512, only=None, verbose=True):
    """Собрать materials/models/gr/props/darkmatter/*.vmt|.vtf."""
    matdir = os.path.join(out_root, "materials", "models", "gr", "props", LIBDIR)
    os.makedirs(matdir, exist_ok=True)
    info = {}
    for name, spec in MATERIALS.items():
        if only and name not in only:
            continue
        kind = spec["kind"]
        tex = spec.get("tex", {})
        normal = None
        if kind == "glass":
            rgb, alpha, height = tex_glass(size=size, **tex)
            rgba = _with_alpha(rgb, alpha)
        elif kind == "metal":
            rgb, height = tex_metal(size=size, **tex)
            rgba = _with_alpha(rgb, 1.0)
        elif kind == "paint":
            rgb, height = tex_paint(size=size, **tex)
            rgba = _with_alpha(rgb, 1.0)
        elif kind == "concrete":
            rgb, height = tex_concrete(size=size, **tex)
            rgba = _with_alpha(rgb, 1.0)
        elif kind == "plasma":
            rgb, alpha, height = tex_plasma(size=size, **tex)
            rgba = _with_alpha(rgb, alpha)
        else:
            raise SystemExit(f"unknown material kind {kind!r}")

        vtf = write_vtf(os.path.join(matdir, f"{name}.vtf"), rgba)
        has_normal = False
        bs = spec.get("bump_scale", 1.0)
        if bs > 0.0:
            nrm = height_to_normal(height, strength=bs * 6.0)
            # в альфу нормал-мапы — маску отражений ($normalmapalphaenvmapmask)
            if kind == "glass":
                mask = np.full(normal.shape[:2] if normal is not None else (size, size), 255)
                mask = np.clip(200 + 55 * (height - height.mean()) / max(height.std(), 1e-6), 60, 255)
            else:
                hn = (height - height.min()) / max(height.max() - height.min(), 1e-9)
                mask = np.clip(70 + 120 * hn, 40, 210)
            nrm = np.dstack([nrm, mask.astype(np.uint8)])
            write_vtf(os.path.join(matdir, f"{name}_normal.vtf"), nrm)
            has_normal = True

        text = vmt_text(name, spec, has_normal=has_normal)
        with open(os.path.join(matdir, f"{name}.vmt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        info[name] = {"vmt": f"{CDMAT}{name}.vmt", "vtf": vtf,
                      "normal": has_normal, "surfaceprop": spec.get("surfaceprop", "metal"),
                      "qc_flags": ["$mostlyopaque"] if spec.get("mostlyopaque") else [],
                      "translucent": spec.get("kind") in GLASS_KINDS or
                                     spec.get("alpha_mode") == "additive"}
        if verbose:
            print(f"[material] {name:16s} {kind:9s} alpha={'yes' if spec.get('kind') in GLASS_KINDS else 'no '}"
                  f" normal={'yes' if has_normal else 'no '} -> {name}.vmt")
    return info


def proof_sheet(out_path, size=180):
    """Полоса образцов: каждый материал — квадрат albedo + нормал-мапа."""
    from PIL import Image, ImageDraw, ImageFont

    names = list(MATERIALS.keys())
    cols = 7
    rows = (len(names) + cols - 1) // cols
    pad, cap = 10, 26
    W = cols * (size + pad) + pad
    H = rows * (size * 2 + cap + pad) + pad + 40
    img = Image.new("RGB", (W, H), (18, 20, 24))
    d = ImageDraw.Draw(img)
    try:
        fnt = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
    except Exception:
        fnt = ImageFont.load_default()

    def gen(name, spec, s):
        tex = spec.get("tex", {})
        kind = spec["kind"]
        if kind == "glass":
            rgb, alpha, height = tex_glass(size=s, **tex)
            return _with_alpha(rgb, alpha), height
        if kind == "metal":
            rgb, height = tex_metal(size=s, **tex)
            return _with_alpha(rgb, 1.0), height
        if kind == "paint":
            rgb, height = tex_paint(size=s, **tex)
            return _with_alpha(rgb, 1.0), height
        if kind == "concrete":
            rgb, height = tex_concrete(size=s, **tex)
            return _with_alpha(rgb, 1.0), height
        rgb, alpha, height = tex_plasma(size=s, **tex)
        return _with_alpha(rgb, alpha), height

    for i, name in enumerate(names):
        spec = MATERIALS[name]
        c, r = i % cols, i // cols
        x = pad + c * (size + pad)
        y = pad + r * (size * 2 + cap + pad)
        rgba, height = gen(name, spec, size)
        base = Image.fromarray(rgba, "RGBA")
        # показываем альфу как шахматку — видно, где стекло реально прозрачное
        bg = Image.new("RGB", base.size, (52, 56, 62))
        chk = ImageDraw.Draw(bg)
        for cy in range(0, size, 16):
            for cx in range(0, size, 16):
                if (cx // 16 + cy // 16) % 2 == 0:
                    chk.rectangle([cx, cy, cx + 15, cy + 15], fill=(74, 78, 86))
        bg.paste(base, (0, 0), base)
        img.paste(bg, (x, y))
        nrm = height_to_normal(height, strength=spec.get("bump_scale", 1.0) * 6.0)
        img.paste(Image.fromarray(nrm, "RGB"), (x, y + size))
        d.text((x, y + size * 2 + 4), name, font=fnt, fill=(232, 236, 244))
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    img.save(out_path)
    return out_path


def main(argv=None):
    ap = argparse.ArgumentParser(description="ДМ-4: текстуры и VMT (нормал-мапы, альфа, прозрачность)")
    ap.add_argument("--out", default="/tmp/dm_reactor", help="корень пака (сюда materials/...)")
    ap.add_argument("--size", type=int, default=512)
    ap.add_argument("--proof", action="store_true", help="нарисовать полосу образцов")
    ap.add_argument("--proof-out", default="previews/darkmatter_2026-12-19/dm_materials_proof.png")
    ap.add_argument("--only", nargs="*")
    a = ap.parse_args(argv)
    info = build(a.out, size=a.size, only=a.only)
    if a.proof:
        print("[proof]", proof_sheet(a.proof_out))
    print(json.dumps({"materials": len(info)}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
