#!/usr/bin/env python3
"""Cut the supplied Grönerland logo into prop textures.

Source art (kept verbatim in sources/props_2026-12-19/art_src/) is 700x1700:
a red field, the gear/sword/globe emblem (rows 307..1169) and the "GR"
monogram (rows 1343..1499).  Everything below is generated from those two
regions plus flat colour swatches, so the pack can be rebuilt from scratch.

    python3 scripts/build_prop_art.py --out props/congress/art
"""
from __future__ import annotations

import argparse
import json
import os

from PIL import Image, ImageDraw

RED = (254, 0, 0)
EMBLEM_BOX = (23, 297, 679, 1179)          # x0, y0, x1, y1 of the emblem only
SRC = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..",
                   "sources", "props_2026-12-19", "art_src", "groennerland_reich.jpg")


def _red(w, h, tint=RED):
    return Image.new("RGB", (w, h), tint)


def _paste_centered(canvas, art, cx, cy, height=None, width=None):
    if height:
        scale = height / art.height
        art = art.resize((max(1, round(art.width * scale)), height), Image.LANCZOS)
    elif width:
        scale = width / art.width
        art = art.resize((width, max(1, round(art.height * scale))), Image.LANCZOS)
    canvas.paste(art, (round(cx - art.width / 2), round(cy - art.height / 2)))
    return art


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--src", default=SRC)
    ap.add_argument("--out", default="props/congress/art")
    args = ap.parse_args(argv)
    os.makedirs(args.out, exist_ok=True)

    logo = Image.open(args.src).convert("RGB")
    emblem = logo.crop(EMBLEM_BOX)
    monogram = logo.crop((150, 1320, 550, 1520))

    written = {}

    def save(img, name):
        path = os.path.join(args.out, name + ".png")
        img.save(path)
        written[name] = {"file": os.path.basename(path), "size": list(img.size)}

    # 1. wide flag cloth (2:1) - emblem centred, red field
    flag = _red(2048, 1024)
    _paste_centered(flag, emblem, 1024, 512, height=700)
    save(flag, "flag_wide")

    # 2. tall wall banner (1:2) - the poster layout: emblem over the monogram
    banner = _red(512, 1024)
    _paste_centered(banner, emblem, 256, 390, height=600)
    _paste_centered(banner, monogram, 256, 850, width=300)
    save(banner, "banner_tall")

    # 3. long horizontal transparency (4:1) - emblem at the hoist, red field to spare
    wide = _red(2048, 512)
    _paste_centered(wide, emblem, 330, 256, height=430)
    save(wide, "banner_wide")

    # 4. square emblem panel for the tribune front
    panel = _red(1024, 1024)
    _paste_centered(panel, emblem, 512, 512, height=880)
    save(panel, "emblem_panel")

    # 5. plain emblem plate, square, for small signs / desk flags
    small = _red(512, 512)
    _paste_centered(small, emblem, 256, 256, height=470)
    save(small, "emblem_square")

    # 6. microphone grille - dark weave with metal highlights (tiles seamlessly)
    grille = Image.new("RGB", (256, 256), (18, 18, 20))
    gd = ImageDraw.Draw(grille)
    for y in range(0, 256, 16):
        for x in range(0, 256, 16):
            off = 8 if (y // 16) % 2 else 0
            px = (x + off) % 256
            gd.ellipse([px + 2, y + 2, px + 6, y + 6], fill=(112, 116, 122))
            gd.ellipse([px + 3, y + 3, px + 5, y + 5], fill=(176, 180, 186))
    for y in range(0, 256, 16):                       # woven thread lines
        gd.line([(0, y), (255, y)], fill=(34, 34, 38))
    for x in range(0, 256, 16):
        gd.line([(x, 0), (x, 255)], fill=(30, 30, 34))
    save(grille, "mic_grille")

    # 7. fine-knurl ring for clutches (tiles around a cylinder)
    knurl = Image.new("RGB", (256, 64), (78, 78, 82))
    kd = ImageDraw.Draw(knurl)
    for x in range(0, 256, 8):
        kd.line([(x, 0), (x + 4, 63)], fill=(52, 52, 56))
        kd.line([(x + 5, 0), (x + 7, 63)], fill=(116, 116, 120))
    save(knurl, "mic_knurl")

    # 8. matte rubber / powder-coat black with a faint sheen
    rubber = Image.new("RGB", (64, 64), (52, 52, 57))
    rd = ImageDraw.Draw(rubber)
    for i in range(0, 64, 3):
        rd.line([(0, i), (63, i)], fill=(58, 58, 64))
    save(rubber, "mic_body")

    # 9. cable sheath
    cable = Image.new("RGB", (64, 64), (32, 32, 35))
    cd = ImageDraw.Draw(cable)
    for x in range(0, 64, 6):
        cd.line([(x, 0), (x, 63)], fill=(40, 40, 44))
    save(cable, "mic_cable")

    # 10. brushed steel band (capsule ring / yoke)
    brush = Image.new("RGB", (128, 128), (128, 132, 138))
    bd = ImageDraw.Draw(brush)
    for i in range(0, 128, 2):
        shade = 120 + (i * 7) % 22
        bd.line([(0, i), (127, i)], fill=(shade, shade + 3, shade + 8))
    save(brush, "mic_steel")

    # 11. flat colour swatches for wood / metal / cloth
    for name, rgb in {
        "cloth_red": (196, 18, 18),
        "deep_red": (138, 14, 14),
        "gold": (198, 166, 90),
        "wood_dark": (86, 56, 36),
        "wood_mid": (124, 86, 54),
        "steel": (104, 108, 116),
        "black": (26, 26, 28),
        "brass": (150, 120, 62),
    }.items():
        sw = Image.new("RGB", (64, 64), rgb)
        d = ImageDraw.Draw(sw)
        for i in range(0, 64, 8):                     # faint grain, avoids flat banding
            shade = tuple(max(0, c - 6) for c in rgb)
            d.line([(0, i), (63, i)], fill=shade)
        save(sw, name)

    meta = {"source": os.path.relpath(os.path.abspath(args.src), os.getcwd()),
            "source_size": list(logo.size), "emblem_crop": list(EMBLEM_BOX),
            "textures": written}
    with open(os.path.join(args.out, "art_manifest.json"), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(meta, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps({k: v["size"] for k, v in written.items()}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
