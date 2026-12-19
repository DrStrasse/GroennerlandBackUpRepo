#!/usr/bin/env python3
"""Contact sheets for the dark-matter core pack (PIL only, no external deps)."""
import argparse
import os
from PIL import Image, ImageDraw, ImageFont

BG = (18, 20, 24)
CELL_BG = (34, 37, 43)
INK = (238, 240, 245)
DIM = (146, 152, 164)

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()


def fit(img, box_w, box_h):
    img = img.convert("RGB")
    k = min(box_w / img.width, box_h / img.height)
    return img.resize((max(1, int(img.width * k)), max(1, int(img.height * k))),
                      Image.LANCZOS)


def row(draw, items, x0, y0, width, img_h, gap, cap_h, cols=None):
    n = cols or len(items)
    cell_w = (width - gap * (n - 1)) // n
    for i, (name, title, sub) in enumerate(items):
        x = x0 + i * (cell_w + gap)
        draw.rounded_rectangle([x, y0, x + cell_w, y0 + img_h], 6, fill=CELL_BG)
        if name:
            im = fit(Image.open(name), cell_w - 8, img_h - 8)
            draw._image.paste(im, (x + (cell_w - im.width) // 2,
                                   y0 + (img_h - im.height) // 2))
        draw.text((x, y0 + img_h + 12), title, font=font(FONT_BOLD, 24), fill=INK)
        if sub:
            draw.text((x, y0 + img_h + 42), sub, font=font(FONT, 19), fill=DIM)
    return y0 + img_h + cap_h


def sheet(path, title, sub, rows, width=1800, margin=26, gap=18):
    pad_top = 108 if title else 24
    heights = []
    for items, img_h in rows:
        heights.append(img_h + 74)
    total = pad_top + sum(heights) + margin + 10 * len(rows)
    img = Image.new("RGB", (width, total), BG)
    draw = ImageDraw.Draw(img)
    draw._image = img
    if title:
        draw.text((margin + 4, 30), title, font=font(FONT_BOLD, 46), fill=INK)
        draw.text((margin + 4, 80), sub, font=font(FONT, 21), fill=DIM)
    y = pad_top
    for items, img_h in rows:
        row(draw, items, margin, y, width - 2 * margin, img_h, gap, 74)
        y += img_h + 74 + 10
    img.save(path)
    print(path, img.size)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--dir", default="previews/darkmatter_2026-12-19")
    a = ap.parse_args()
    d = a.dir

    def p(name):
        return os.path.join(d, name)

    rig = [
        (p("rig_front.png"), "dm_core_rig_sealed — фронт", "за бронестеклом · 21.7 × 22.3 × 30.7 м"),
        (p("rigbare_threequarter.png"), "dm_core_rig — 3/4 без стекла", "114 202 треугольника"),
        (p("rigcore_front.png"), "ядро за стеклом (макро)", "камера-октагон, 5 слоёв сферы, разряды"),
        (p("rigtop_front.png"), "корона и ферма", "сопло, катушки, излучатели"),
    ]
    deck = [
        (p("rigdeck_front.png"), "палуба", "балкон, лотки, терминал"),
        (p("rigdeck2_70.png"), "палуба, азимут 70", "маячки, баки, лотки"),
        (p("rigstair_0.png"), "лестница в установке", "площадка, марш, поручни"),
        (p("detail_stair.png"), "лестница — узел", "ступени, тетивы, анкеры"),
        (p("detail_balcony.png"), "балкон под пульт — узел", "кронштейны, ноги, ограждение"),
    ]
    parts = [
        (p("console_front.png"), "dm_console_main", "2 ЭЛТ, приборы, рычаг"),
        (p("consoleside_threequarter.png"), "dm_console_side", "1 экран"),
        (p("terminal_front.png"), "dm_terminal", "стоечный пульт"),
        (p("pod_threequarter.png"), "dm_emitter_pod", "излучатель 7.2 м"),
        (p("cablerun_threequarter.png"), "dm_cable_run", "кабельная трасса 2.4 м"),
    ]
    sheet(p("sheet_rig.png"), "ДМ-4 — установка: общие виды",
          "рендеры Blender по тем же SMD и текстурам, что в паке gr_darkmatter_core_v6",
          [(rig, 430)])
    sheet(p("sheet_parts.png"), "ДМ-4 — палуба, узлы и отдельные пропы",
          "$staticprop, $contents \"solid\", коллизия — бокс-халл",
          [(deck, 330), (parts, 330)])
    sheet(p("sheet_all.png"), "ДМ-4 — УСТАНОВКА ЯДРА НА ТЁМНОЙ МАТЕРИИ",
          "Blender-рендеры по SMD из пака · текстуры из пака · StudioMDL не запускался",
          [(rig, 380), (deck, 280), (parts, 280)])


if __name__ == "__main__":
    main()
