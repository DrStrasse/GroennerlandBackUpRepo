#!/usr/bin/env python3
"""Procedural textures for the dark-matter core installation.

Everything is generated here (numpy noise + PIL drawing), so the pack can be
rebuilt from scratch with no external art.  Textures that wrap around a part
(steel, hazard, cables, grating) tile seamlessly: noise is mirrored and stripes
are drawn at an exact period.

    python3 scripts/build_darkmatter_art.py --out props/darkmatter/art
"""
from __future__ import annotations

import argparse
import json
import math
import os

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

FONT_DIRS = ["/usr/share/fonts/truetype/dejavu", "/usr/share/fonts/dejavu"]
FONT_BOLD = None
FONT_REG = None


def _font(size, bold=True):
    global FONT_BOLD, FONT_REG
    names = ("DejaVuSans-Bold.ttf",) if bold else ("DejaVuSans.ttf",)
    for d in FONT_DIRS:
        for n in names:
            p = os.path.join(d, n)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    return ImageFont.load_default()


# --------------------------------------------------------------------------- #
# noise helpers
# --------------------------------------------------------------------------- #

def fbm(size, octaves=6, seed=0, persistence=0.55, tile=True):
    """Fractal value noise in [0,1], seamlessly tileable."""
    rng = np.random.default_rng(seed)
    acc = np.zeros((size, size), dtype=np.float32)
    amp = 1.0
    total = 0.0
    for o in range(octaves):
        n = 2 ** (o + 2)
        base = rng.random((n, n)).astype(np.float32)
        if tile:
            base[-1, :] = base[0, :]
            base[:, -1] = base[:, 0]
        img = Image.fromarray((base * 255).astype(np.uint8), "L").resize(
            (size, size), Image.BICUBIC)
        acc += amp * (np.asarray(img, dtype=np.float32) / 255.0)
        total += amp
        amp *= persistence
    acc /= total
    return acc


def streaks(size, seed=0, horizontal=True, strength=1.0):
    """Brushed-metal streaks: stretched noise."""
    rng = np.random.default_rng(seed)
    h, w = (2, size) if horizontal else (size, 2)
    strip = rng.random((h, w)).astype(np.float32)
    img = Image.fromarray((strip * 255).astype(np.uint8), "L").resize((size, size),
                                                                      Image.BICUBIC)
    a = np.asarray(img, dtype=np.float32) / 255.0
    return 0.5 + (a - 0.5) * strength


def tint(gray, rgb, amount=1.0, lo=0.0, hi=1.0):
    """Colourise a height field: gray in [0,1] scaled to [lo,hi] around rgb."""
    g = np.clip((gray - 0.5) * amount + 0.5, 0.0, 1.0)
    g = lo + g * (hi - lo)
    out = np.zeros(gray.shape + (3,), dtype=np.float32)
    for i, c in enumerate(rgb):
        out[..., i] = g * c
    return out


def to_img(arr):
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def grime(base, size, seed, amount=0.35, colour=(38, 34, 28)):
    """Darken crevices / add dirt blotches on top of a coloured array."""
    n = fbm(size, octaves=5, seed=seed)[:base.shape[0], :base.shape[1]]
    mask = np.clip((n - 0.55) * 2.4, 0.0, 1.0) * amount
    out = base.copy()
    for i, c in enumerate(colour):
        out[..., i] = base[..., i] * (1 - mask) + c * mask
    return out


# --------------------------------------------------------------------------- #
# materials
# --------------------------------------------------------------------------- #

def mat_steel(size=512, base=(82, 88, 96), seed=1):
    s = streaks(size, seed, True, 0.55)
    n = fbm(size, 6, seed + 7)
    a = tint(s * 0.55 + n * 0.45, base, amount=1.1, lo=0.72, hi=1.22)
    # panel seams + weld lines
    img = to_img(a)
    d = ImageDraw.Draw(img)
    step = size // 4
    for x in range(0, size, step):
        d.line([(x, 0), (x, size)], fill=(40, 43, 48), width=2)
    for y in range(0, size, step * 2):
        d.line([(0, y), (size, y)], fill=(40, 43, 48), width=2)
    a = np.asarray(img, dtype=np.float32)
    return to_img(grime(a, size, seed + 3, 0.30))


def mat_steel_light(size=512, seed=11):
    s = streaks(size, seed, False, 0.7)
    n = fbm(size, 6, seed + 5)
    a = tint(s * 0.4 + n * 0.6, (118, 124, 132), amount=1.0, lo=0.74, hi=1.2)
    img = to_img(a)
    d = ImageDraw.Draw(img)
    for _ in range(90):                      # galvanised spangle
        x, y = np.random.default_rng(seed + _).integers(0, size, 2)
        r = int(np.random.default_rng(seed + _ * 3).integers(6, 26))
        d.arc([x - r, y - r, x + r, y + r], 0, 360, fill=(96, 101, 108))
    a = np.asarray(img, dtype=np.float32)
    return to_img(grime(a, size, seed + 9, 0.22, (52, 50, 46)))


def mat_rust(size=512, seed=21):
    n = fbm(size, 7, seed)
    s = streaks(size, seed + 2, True, 0.5)
    base = tint(s * 0.5 + n * 0.5, (86, 92, 100), lo=0.6, hi=1.15)
    rust = tint(fbm(size, 7, seed + 30), (126, 66, 30), amount=1.6, lo=0.15, hi=1.0)
    mask = np.clip((n - 0.45) * 2.0, 0.0, 1.0)[..., None]
    out = base * (1 - mask) + rust * mask
    # vertical rust runs
    runs = streaks(size, seed + 4, False, 0.8)
    drip = np.clip((runs - 0.62) * 3.0, 0, 1)[..., None]
    out = out * (1 - 0.5 * drip) + np.array([92, 44, 20]) * 0.5 * drip
    return to_img(out)


def mat_flat(rgb, size=256, seed=31, wear=0.18, scratches=True):
    n = fbm(size, 5, seed)
    a = tint(n, rgb, amount=0.5, lo=0.85, hi=1.1)
    img = to_img(a)
    if scratches:
        d = ImageDraw.Draw(img)
        rng = np.random.default_rng(seed)
        for _ in range(26):
            x0, y0 = rng.integers(0, size, 2)
            ln = int(rng.integers(6, 40))
            ang = rng.random() * math.tau
            x1, y1 = x0 + ln * math.cos(ang), y0 + ln * math.sin(ang)
            c = tuple(int(v * 1.25) for v in rgb)
            d.line([(x0, y0), (x1, y1)], fill=c, width=1)
        a = np.asarray(img, dtype=np.float32)
    return to_img(grime(a, size, seed + 5, wear))


def mat_hazard(size=512, tile_w=64):
    """45-degree yellow/black stripes, seamlessly tileable."""
    img = Image.new("RGB", (size, size), (214, 168, 24))
    d = ImageDraw.Draw(img)
    period = tile_w * 2
    for i in range(-size, size * 2, period):
        d.polygon([(i, 0), (i + tile_w, 0), (i + tile_w - size, size), (i - size, size)],
                  fill=(22, 20, 18))
    a = np.asarray(img, dtype=np.float32)
    n = fbm(size, 6, 41)
    a = a * (0.78 + 0.35 * n)[..., None]
    a = grime(a, size, 44, 0.30)
    img = to_img(a)
    d = ImageDraw.Draw(img)
    rng = np.random.default_rng(7)                     # chips / worn paint
    for _ in range(70):
        x, y = rng.integers(0, size, 2)
        r = int(rng.integers(1, 5))
        d.ellipse([x - r, y - r, x + r, y + r], fill=(96, 88, 76))
    return img


def mat_grating(size=256):
    img = Image.new("RGB", (size, size), (24, 25, 27))
    d = ImageDraw.Draw(img)
    cell = size // 6
    for y in range(0, size, cell):
        for x in range(0, size, cell):
            d.rectangle([x + 3, y + 3, x + cell - 4, y + cell - 4], fill=(6, 6, 7))
            d.line([(x + 2, y + 2), (x + cell - 2, y + 2)], fill=(96, 100, 106), width=2)
            d.line([(x + 2, y + 2), (x + 2, y + cell - 2)], fill=(84, 88, 94), width=2)
            d.line([(x + 3, y + cell - 3), (x + cell - 3, y + cell - 3)], fill=(52, 55, 60), width=1)
    a = np.asarray(img, dtype=np.float32)
    return to_img(grime(a, size, 51, 0.28))


def mat_cable(rgb, size=128, seed=61, ribs=8):
    n = fbm(size, 5, seed)
    a = tint(0.4 + 0.6 * n, rgb, amount=0.8, lo=0.7, hi=1.18)
    img = to_img(a)
    d = ImageDraw.Draw(img)
    for x in range(0, size, ribs):                 # longitudinal ribs
        d.line([(x, 0), (x, size)], fill=tuple(int(c * 0.72) for c in rgb), width=1)
    d.line([(0, 0), (size, 0)], fill=tuple(int(c * 1.2) for c in rgb), width=1)
    return img


def mat_screen(size=512, seed=71, accent=(96, 226, 255), variant=0):
    img = Image.new("RGB", (size, size), (10, 26, 38))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, size, 46], fill=(18, 52, 68))
    f = _font(26)
    fs = _font(15, bold=False)
    d.text((14, 8), "ДМ-4 // КОНТУР", font=f, fill=accent)
    d.text((size - 132, 14), "07:12", font=fs, fill=(150, 190, 205))
    rows = [
        ("уровень поля", "97.4 %"),
        ("давление в контуре", "18.6 бар"),
        ("темп. ядра", "2 410 K"),
        ("поток сателлитов", "A-OK"),
        ("утечка тёмной материи", "0.0004"),
    ]
    y = 62
    for k, v in (rows if variant == 0 else rows[::-1]):
        d.text((14, y), k, font=fs, fill=(120, 160, 175))
        d.text((300, y), v, font=fs, fill=accent)
        d.line([(14, y + 22), (size - 14, y + 22)], fill=(34, 86, 104), width=1)
        y += 30
    # waveform
    d.rectangle([14, 232, size - 14, 372], outline=(28, 70, 86))
    pts = []
    for i in range(120):
        t = i / 119
        val = math.sin(t * 26 + variant) * 26 * math.sin(t * 7.3) + math.sin(t * 61) * 5
        pts.append((14 + t * (size - 28), 302 - val))
    d.line(pts, fill=accent, width=2)
    # bar graph
    bx = 14
    for i in range(16):
        h = int(abs(math.sin(i * 1.7 + variant)) * 92) + 8
        d.rectangle([bx, 496 - h, bx + 22, 496], fill=(20, 60, 74))
        d.rectangle([bx, 496 - h, bx + 22, 496 - h + 4], fill=accent)
        bx += 30
    # scanlines
    a = np.asarray(img, dtype=np.float32)
    for yy in range(0, size, 3):
        a[yy, :, :] *= 0.82
    img = to_img(a)
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, size - 1, size - 1], outline=(30, 90, 110))
    return img


def mat_glow(size=512, seed=81):
    """Dark-matter plasma: deep violet body, hot white filaments, a few voids."""
    n1 = fbm(size, 6, seed)
    n2 = fbm(size, 7, seed + 3)
    n3 = fbm(size, 8, seed + 9)
    base = 0.30 + 0.34 * n1                       # deep violet, never flat black
    swirl = np.clip((n2 - 0.5) * 2.4, -1, 1)
    veins = np.clip((n3 - 0.64) * 5.0, 0, 1) ** 0.8
    out = np.zeros((size, size, 3), dtype=np.float32)
    out += base[..., None] * np.array([150, 78, 226])
    out += np.clip(swirl, 0, 1)[..., None] * np.array([120, 30, 190])
    out += veins[..., None] * np.array([255, 214, 255]) * 1.25
    voids = np.clip((fbm(size, 5, seed + 21) - 0.72) * 5.0, 0, 1)[..., None]
    out *= (1.0 - 0.7 * voids)
    img = to_img(np.clip(out, 0, 255))
    d = ImageDraw.Draw(img)                          # plasma filaments
    rng = np.random.default_rng(seed + 77)
    for _ in range(46):
        x, y = rng.integers(0, size, 2).astype(float)
        pts = [(x, y)]
        ang = rng.random() * math.tau
        for _step in range(9):
            ang += (rng.random() - 0.5) * 1.3
            x += math.cos(ang) * size * 0.035
            y += math.sin(ang) * size * 0.035
            pts.append((x, y))
        d.line(pts, fill=(255, 236, 255), width=1)
        d.line([(px + 1.5, py + 1.5) for px, py in pts], fill=(206, 140, 255), width=1)
    return img


def mat_energy(size=512, seed=91, rgb=(120, 240, 255)):
    n = fbm(size, 7, seed)
    v = np.clip((n - 0.60) * 4.2, 0, 1)
    fine = fbm(size, 8, seed + 5)
    v = np.clip(v * 0.8 + np.clip((fine - 0.72) * 6.0, 0, 1) * 0.7, 0, 1)
    out = np.zeros((size, size, 3), dtype=np.float32) + np.array([6, 10, 14])
    out += v[..., None] * np.array(rgb) * 1.05
    hot = np.clip((v - 0.55) * 2.2, 0, 1)[..., None]
    out += hot * np.array([240, 255, 255]) * 0.9
    return to_img(out)



# --------------------------------------------------------------------------- #
# the core: layered plasma, dark matter, containment field, arcs, motes
# --------------------------------------------------------------------------- #

def _rgba(rgb, alpha):
    a = np.clip(alpha, 0.0, 1.0) * 255.0
    out = np.zeros(rgb.shape[:2] + (4,), dtype=np.float32)
    out[..., :3] = rgb
    out[..., 3] = a
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8), "RGBA")


def mat_core_hot(size=512, seed=131):
    """Inner singularity: white-hot centre with a violet halo, seamless-ish."""
    n = fbm(size, 6, seed)
    n2 = fbm(size, 7, seed + 5)
    v = 0.55 + 0.45 * n + 0.25 * np.clip((n2 - 0.5) * 2.0, 0, 1)
    out = np.zeros((size, size, 3), dtype=np.float32)
    out += np.clip(v, 0, 1.4)[..., None] * np.array([255, 246, 255])
    out += np.clip(v - 0.55, 0, 1)[..., None] * np.array([190, 150, 255]) * 0.8
    return to_img(np.clip(out, 0, 255))


def mat_plasma(size=1024, seed=141):
    """Turbulent plasma shell: bright filaments over a violet haze (additive)."""
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    cx = cy = (size - 1) / 2.0
    r = np.sqrt((xx - cx) ** 2 + (yy - cy) ** 2) / (size * 0.5)
    ang = np.arctan2(yy - cy, xx - cx)
    warp = fbm(size, 5, seed + 3) - 0.5
    swirl = np.sin(ang * 3.0 + warp * 9.0 + r * 6.0) * 0.5 + 0.5
    fine = fbm(size, 8, seed + 11)
    fil = fbm(size, 8, seed + 23)
    body = 0.17 + 0.30 * swirl * (0.35 + 0.65 * fine)
    veins = np.clip((fil - 0.52) * 3.6, 0, 1) ** 0.7
    veins = np.clip(veins + np.clip((fbm(size, 6, seed + 41) - 0.60) * 4.0, 0, 1) * 0.6, 0, 1)
    out = np.zeros((size, size, 3), dtype=np.float32)
    out += body[..., None] * np.array([126, 56, 208])
    out += (veins * 0.58)[..., None] * np.array([228, 166, 255])
    return _rgba(out, np.ones(out.shape[:2], dtype=np.float32))


def mat_void(size=1024, seed=151):
    """Dark matter envelope: near-black wisps with violet edges, mostly clear."""
    n1 = fbm(size, 6, seed)
    n2 = fbm(size, 7, seed + 7)
    yarn = np.clip((n1 - 0.48) * 2.6, 0, 1) * np.clip((n2 - 0.42) * 2.2, 0, 1)
    core = np.clip((n2 - 0.62) * 4.0, 0, 1)
    out = np.zeros((size, size, 3), dtype=np.float32) + np.array([16, 6, 30])
    out += yarn[..., None] * np.array([64, 20, 104])
    out += core[..., None] * np.array([186, 128, 255])
    alpha = np.clip(0.04 + 0.34 * yarn + 0.45 * core, 0, 0.62)
    return _rgba(out, alpha)


def mat_field(size=512, seed=161):
    """Containment field: organic plasma filaments instead of a geometric net (additive)."""
    n = fbm(size, 6, seed)
    w = fbm(size, 4, seed + 13)
    f1 = np.abs(np.sin((n * 1.35 + w * 0.70) * math.pi * 3.0))
    f2 = np.abs(np.sin((w * 1.75 - n * 0.55) * math.pi * 2.0))
    l1 = np.clip((0.075 - f1) / 0.075, 0, 1) ** 0.60
    l2 = np.clip((0.050 - f2) / 0.050, 0, 1) ** 0.70
    a = np.zeros((size, size, 3), dtype=np.float32)
    a += l1[..., None] * np.array([92, 196, 246])
    a += l2[..., None] * np.array([132, 118, 250])
    glow = np.asarray(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8))
                      .filter(ImageFilter.GaussianBlur(size * 0.012)), dtype=np.float32)
    a = a + glow * 0.55
    a *= np.clip(0.45 + 0.85 * n, 0, 1.35)[..., None]
    return _rgba(np.clip(a, 0, 255), np.ones((size, size), dtype=np.float32))


def mat_arc(size=256, seed=171):
    """Ribbon for crawling arcs: bright core, soft edges (u across, v along)."""
    w, h = size, size * 4
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    across = (xx - (w - 1) / 2.0) / (w * 0.5)
    core = np.clip(1.0 - np.abs(across) * 2.2, 0, 1) ** 1.6
    pulse = 0.80 + 0.20 * np.sin(yy / h * 8.0)
    n = np.zeros((h, w), dtype=np.float32)
    for i in range(0, h, 4):
        n[i] = fbm(16, 3, seed + i)[0, 0] if False else 1.0
    out = np.zeros((h, w, 3), dtype=np.float32)
    out += (core * pulse)[..., None] * np.array([235, 245, 255])
    out += (core * pulse * 0.55)[..., None] * np.array([150, 90, 255])
    return _rgba(out, np.ones(out.shape[:2], dtype=np.float32))


def mat_spark(size=64):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) / 2.0
    d = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / (size * 0.5)
    k = np.clip(1.0 - d, 0, 1) ** 1.8
    out = np.zeros((size, size, 3), dtype=np.float32)
    out += k[..., None] * np.array([235, 225, 255])
    out += (k ** 3)[..., None] * np.array([255, 255, 255])
    return _rgba(out, np.ones(out.shape[:2], dtype=np.float32))


def mat_lamp(rgb, size=64):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    c = (size - 1) / 2
    r = np.sqrt((xx - c) ** 2 + (yy - c) ** 2) / (size * 0.5)
    k = np.clip(1.0 - r, 0, 1) ** 0.5
    out = np.zeros((size, size, 3), dtype=np.float32) + np.array(rgb) * 0.25
    out += k[..., None] * np.array(rgb) * 1.1
    out += (k ** 4)[..., None] * np.array([255, 255, 255]) * 0.7
    return to_img(out)


def mat_label(size=1024, h=512):
    img = Image.new("RGB", (size, h), (206, 162, 22))
    d = ImageDraw.Draw(img)
    d.rectangle([0, 0, size - 1, h - 1], outline=(16, 15, 14), width=14)
    # hazard border
    for i in range(-h, size + h, 96):
        d.polygon([(i, 0), (i + 48, 0), (i + 48 - h, h), (i - h, h)],
                  fill=(22, 20, 18))
    d.rectangle([86, 56, size - 86, h - 56], fill=(214, 172, 26))
    d.rectangle([86, 56, size - 86, h - 56], outline=(22, 20, 18), width=6)
    # trefoil-ish radiation mark
    cx, cy, R = 210, 250, 84
    for ang in (-90, 30, 150):
        a0 = math.radians(ang - 30)
        a1 = math.radians(ang + 30)
        d.pieslice([cx - R, cy - R, cx + R, cy + R], ang - 30, ang + 30,
                   fill=(22, 20, 18))
    d.ellipse([cx - 26, cy - 26, cx + 26, cy + 26], fill=(214, 172, 26))
    d.ellipse([cx - 18, cy - 18, cx + 18, cy + 18], fill=(22, 20, 18))
    # text
    f1 = _font(66)
    f2 = _font(29, bold=False)
    d.text((344, 112), "ОПАСНО", font=f1, fill=(20, 18, 16))
    d.text((344, 196), "ЯДРО НА ТЁМНОЙ МАТЕРИИ", font=f2, fill=(20, 18, 16))
    d.text((344, 238), "НЕ ПРИБЛИЖАТЬСЯ БЛИЖЕ 3 М", font=f2, fill=(20, 18, 16))
    d.text((344, 280), "КОНТУР СДЕРЖИВАНИЯ: 4-Б", font=f2, fill=(20, 18, 16))
    d.text((344, 322), "СЕКТОР ЗАКРЫТ · ДОСТУП 1", font=f2, fill=(20, 18, 16))
    a = np.asarray(img, dtype=np.float32)
    n = fbm(size, 6, 101)[:h, :]
    a = a * (0.8 + 0.3 * n)[..., None]
    return to_img(grime(a, size, 102, 0.22)).crop((0, 0, size, h))


def mat_keyboard(size=512):
    img = Image.new("RGB", (size, size), (26, 26, 28))
    d = ImageDraw.Draw(img)
    cols, rows = 16, 6
    kw, kh = size / cols, size / rows
    f = _font(11, bold=False)
    letters = "ЙЦУКЕНГШЩЗФЫВАПРОЛДЖЭЯЧСМИТЬБЮ0123456789"
    for r in range(rows):
        for c in range(cols):
            x0, y0 = c * kw + 3, r * kh + 3
            d.rectangle([x0, y0, x0 + kw - 6, y0 + kh - 6], fill=(44, 45, 48),
                        outline=(16, 16, 18))
            ch = letters[(r * cols + c) % len(letters)]
            d.text((x0 + 6, y0 + 8), ch, font=f, fill=(150, 155, 160))
    a = np.asarray(img, dtype=np.float32)
    return to_img(grime(a, size, 111, 0.3))


def mat_glass(size=256):
    yy, xx = np.mgrid[0:size, 0:size].astype(np.float32)
    g = 0.18 + 0.5 * (xx / size) * 0.4 + 0.2 * (yy / size)
    out = np.zeros((size, size, 3), dtype=np.float32) + \
        np.stack([g * 46, g * 58, g * 70], axis=-1)
    sheen = np.clip(1.0 - abs((xx - yy) / size + 0.15) * 6, 0, 1)[..., None]
    out += sheen * np.array([90, 110, 130])
    return to_img(out)


def mat_concrete(size=256):
    n = fbm(size, 7, 121)
    a = tint(n, (86, 86, 84), amount=1.0, lo=0.72, hi=1.16)
    return to_img(grime(a, size, 122, 0.25, (40, 38, 34)))


# --------------------------------------------------------------------------- #

def mat_armor_glass(size=512, seed=181):
    """Armoured glass: faint green tint, dust streaks and scratches (translucent)."""
    n = fbm(size, 5, seed)
    n2 = fbm(size, 8, seed + 7)
    streak = np.clip((fbm(size, 3, seed + 19) - 0.55) * 3.0, 0, 1)
    yy = np.mgrid[0:size, 0:size][0].astype(np.float32) / size
    rgb = np.zeros((size, size, 3), dtype=np.float32)
    rgb += np.array([66, 88, 88])
    rgb += (n[..., None] - 0.5) * np.array([26, 34, 34])
    rgb += streak[..., None] * np.array([70, 84, 82])
    rgb += (n2[..., None] - 0.5) * np.array([18, 20, 20])
    # grime collects along the bottom, dust sheets near the top
    rgb *= (0.86 + 0.20 * (1.0 - yy))[..., None]
    alpha = 0.19 + 0.12 * streak + 0.07 * np.clip(1.0 - yy * 3.0, 0, 1)
    return _rgba(np.clip(rgb, 0, 255), np.clip(alpha, 0, 0.38))


def mat_gauge(size=256, seed=191):
    """Round analogue dial: dark face, white scale, red needle, brass rim."""
    ss = 4
    big = size * ss
    img = Image.new("RGB", (big, big), (14, 15, 17))
    d = ImageDraw.Draw(img)
    c = big / 2.0
    R = big * 0.47
    d.ellipse([c - R, c - R, c + R, c + R], fill=(226, 220, 200))
    R2 = R * 0.86
    d.ellipse([c - R2, c - R2, c + R2, c + R2], fill=(26, 28, 32))
    f = _font(int(big * 0.075))
    for i in range(11):
        a = math.radians(-140 + 280 * i / 10.0)
        ca, sa = math.cos(a), math.sin(a)
        r0, r1 = R2 * 0.72, R2 * 0.93
        w = 3 if i % 5 else 6
        d.line([(c + ca * r0, c + sa * r0), (c + ca * r1, c + sa * r1)],
               fill=(224, 224, 214), width=w)
        if i % 5 == 0:
            tx, ty = c + ca * R2 * 0.52, c + sa * R2 * 0.52
            d.text((tx, ty), str(i), font=f, fill=(206, 206, 196), anchor="mm")
    # red danger arc from 8 to 10
    d.arc([c - R2 * 0.86, c - R2 * 0.86, c + R2 * 0.86, c + R2 * 0.86],
          28, 40, fill=(206, 46, 34), width=int(big * 0.016))
    a = math.radians(-140 + 280 * 0.62)
    d.line([(c - math.cos(a) * R2 * 0.12, c - math.sin(a) * R2 * 0.12),
            (c + math.cos(a) * R2 * 0.78, c + math.sin(a) * R2 * 0.78)],
           fill=(212, 48, 36), width=int(big * 0.020))
    d.ellipse([c - big * 0.026, c - big * 0.026, c + big * 0.026, c + big * 0.026],
              fill=(70, 66, 58))
    # glass reflection
    d.arc([c - R2 * 0.9, c - R2 * 0.9, c + R2 * 0.9, c + R2 * 0.9],
          200, 260, fill=(96, 102, 110), width=int(big * 0.010))
    return img.resize((size, size), Image.LANCZOS)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default="props/darkmatter/art")
    args = ap.parse_args(argv)
    os.makedirs(args.out, exist_ok=True)
    written = {}

    def save(img, name):
        path = os.path.join(args.out, name + ".png")
        if img.mode not in ("RGB", "RGBA"):
            img = img.convert("RGBA" if "A" in img.getbands() else "RGB")
        img.save(path)
        written[name] = {"file": os.path.basename(path), "size": list(img.size)}
        print(f"  {name:18s} {img.size[0]}x{img.size[1]}")

    print("[art] dark matter core")
    save(mat_steel(), "dm_steel")
    save(mat_steel_light(), "dm_steel_light")
    save(mat_rust(), "dm_rust")
    save(mat_flat((34, 34, 37), seed=33, wear=0.12), "dm_black")
    save(mat_flat((206, 162, 22), seed=35, wear=0.2), "dm_yellow")
    save(mat_flat((188, 84, 26), seed=37, wear=0.22), "dm_orange")
    save(mat_flat((124, 130, 138), seed=39, wear=0.15), "dm_galv")
    save(mat_hazard(), "dm_hazard")
    save(mat_grating(), "dm_grating")
    save(mat_cable((150, 26, 22), seed=63, ribs=6), "dm_cable_red")
    save(mat_cable((30, 30, 34), seed=65, ribs=8), "dm_cable_black")
    save(mat_cable((186, 96, 20), seed=67, ribs=7), "dm_cable_orange")
    save(mat_flat((168, 118, 62), seed=43, wear=0.2), "dm_copper")
    save(mat_flat((166, 134, 70), seed=45, wear=0.22), "dm_brass")
    save(mat_screen(variant=0), "dm_screen")
    save(mat_screen(seed=73, accent=(255, 176, 72), variant=1), "dm_screen_amber")
    save(mat_glow(), "dm_glow")
    save(mat_core_hot(), "dm_core_hot")
    save(mat_plasma(), "dm_plasma")
    save(mat_void(), "dm_void")
    save(mat_field(), "dm_field")
    save(mat_arc(), "dm_arc")
    save(mat_spark(), "dm_spark")
    save(mat_energy(rgb=(120, 240, 255)), "dm_energy")
    save(mat_energy(seed=93, rgb=(196, 130, 255)), "dm_energy_violet")
    save(mat_lamp((255, 168, 32)), "dm_lamp_amber")
    save(mat_lamp((90, 255, 140)), "dm_lamp_green")
    save(mat_lamp((255, 40, 30)), "dm_lamp_red")
    save(mat_label(), "dm_label")
    save(mat_keyboard(), "dm_keyboard")
    save(mat_glass(), "dm_glass")
    save(mat_concrete(), "dm_concrete")
    save(mat_armor_glass(), "dm_armor_glass")
    save(mat_gauge(), "dm_gauge")

    meta = {"generator": "scripts/build_darkmatter_art.py",
            "note": "procedural; no external art", "textures": written}
    with open(os.path.join(args.out, "art_manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(f"[art] {len(written)} textures -> {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
