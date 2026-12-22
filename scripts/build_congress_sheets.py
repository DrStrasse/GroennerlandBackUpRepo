#!/usr/bin/env python3
"""Contact sheets for the congress props pack (PIL only, no external deps)."""
import argparse
import os
from PIL import Image, ImageDraw, ImageFont

BG = (18, 20, 24)
CELL_BG = (34, 37, 43)
INK = (238, 240, 245)
DIM = (146, 152, 164)
GOLD = (215, 197, 138)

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
        if name and os.path.exists(name):
            im = fit(Image.open(name), cell_w - 8, img_h - 8)
            draw._image.paste(im, (x + (cell_w - im.width) // 2,
                                   y0 + (img_h - im.height) // 2))
        else:
            draw.text((x + 16, y0 + img_h // 2), "нет кадра", font=font(FONT, 20), fill=DIM)
        draw.text((x, y0 + img_h + 12), title, font=font(FONT_BOLD, 24), fill=INK)
        if sub:
            draw.text((x, y0 + img_h + 42), sub, font=font(FONT, 19), fill=DIM)
    return y0 + img_h + cap_h


def sheet(path, title, sub, rows, width=1800, margin=26, gap=18):
    pad_top = 108 if title else 24
    heights = [img_h + 74 for _items, img_h in rows]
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
    ap.add_argument("--dir", default="previews/props_2026-12-19")
    a = ap.parse_args()
    d = a.dir

    def p(name):
        return os.path.join(d, name)

    flags = [
        (p("flag_desk_front.png"), "flag_desk", "настольный, 44 см"),
        (p("flag_desk_base.png"), "основание настольного", "точение, гладкие нормали"),
        (p("flag_wall_front.png"), "flag_wall", "настенный, 234 × 117 см"),
        (p("flag_mast_front.png"), "flag_mast", "мачта 6.2 м"),
        (p("flag_mast_base.png"), "пьедестал мачты", "12 болтов, точёный профиль"),
        (p("flag_mast_threequarter.png"), "flag_mast — 3/4", "флаг, фал, утка"),
    ]
    banners = [
        (p("banner_wall_front.png"), "banner_wall", "163 × 320 см"),
        (p("banner_wide_threequarter.png"), "banner_wide", "508 × 127 см"),
        (p("demo_slogan_front.png"), "demo_slogan", "«ДА ЗДРАВСТВУЕТ XII СЪЕЗД»"),
        (p("banner_wall_threequarter.png"), "banner_wall — 3/4", "штанг с наконечниками"),
    ]
    mics = [
        (p("mic_desk_front.png"), "mic_desk", "прямо, 0°"),
        (p("mic_desk_40_threequarter.png"), "mic_desk_40", "наклон 40°"),
        (p("mic_desk_60_threequarter.png"), "mic_desk_60", "наклон 60°"),
        (p("mic_desk_head_front.png"), "головка настольного", "сетка, капсюль, шарнир"),
        (p("mic_floor_front.png"), "mic_floor", "стойка, прямо, 0°"),
        (p("mic_floor_40_threequarter.png"), "mic_floor_40", "наклон 40°"),
        (p("mic_floor_60_threequarter.png"), "mic_floor_60", "наклон 60°"),
        (p("mic_floor_head_front.png"), "головка стойки", "сетка, обойма, шарнир"),
    ]
    # the crop that settles the question: whole head (body + grille + dome)
    mic_tilt = [
        (p("mic_floor_head_front.png"), "стойка 0°", "головка вертикально"),
        (p("mic_floor_40_head_front.png"), "стойка 40°", "наклоняется вся головка"),
        (p("mic_floor_60_head_front.png"), "стойка 60°", "наклоняется вся головка"),
        (p("mic_desk_head_front.png"), "настольный 0°", "головка вертикально"),
        (p("mic_desk_40_head_front.png"), "настольный 40°", "наклоняется вся головка"),
        (p("mic_desk_60_head_front.png"), "настольный 60°", "наклоняется вся головка"),
    ]
    tribune = [
        (p("tribune_front.png"), "tribune — лицо", "141 × 80 × 125 см"),
        (p("tribune_threequarter.png"), "tribune — 3/4", "пилястры, филёнка с эмблемой, карниз"),
        (p("tribune_side.png"), "tribune — профиль", "пюпитр 15°, полка под микрофоны"),
        (p("tribune_back.png"), "tribune — тыл", "люк на петлях, ступеней нет"),
    ]

    sheet(p("sheet_flags.png"), "GRÖNNERLAND — ФЛАГИ",
          "рендеры по тем же SMD и текстурам, что в паке gr_congress_props_v9",
          [(flags[:3], 400), (flags[3:], 400)])
    sheet(p("sheet_banners.png"), "GRÖNNERLAND — ТРАНСПАРАНТЫ И БУКВЫ",
          "$staticprop, $contents \"solid\", коллизия — бокс-халл",
          [(banners, 400)])
    hinge = [
        (p("mic_desk_hinge.png"), "настольный, 0°", "воротник, плечи, цапфы, винты"),
        (p("mic_desk_40_hinge.png"), "настольный, 40°", "цапфы в головках плеч"),
        (p("mic_desk_60_hinge.png"), "настольный, 60°", "юбка закрывает низ конуса"),
        (p("mic_floor_hinge.png"), "стойка, 0°", "тот же узел на штоке"),
        (p("mic_floor_40_hinge.png"), "стойка, 40°", "зазоры 0.005\""),
        (p("mic_floor_60_hinge.png"), "стойка, 60°", "ничего не пересекается"),
    ]
    sheet(p("sheet_mics.png"), "GRÖNNERLAND — МИКРОФОНЫ: 0° / 40° / 60°",
          "v7: наклоняется вся головка, шарнир — воротник на штоке + два плеча со скруглёнными "
          "головками + цапфы юбки + латунные винты оси",
          [(mics[:4], 400), (mics[4:], 400), (mic_tilt[:3], 400), (mic_tilt[3:], 400),
           (hinge[:3], 400), (hinge[3:], 400)])
    sheet(p("sheet_mic_hinge.png"), "GRÖNNERLAND — ШАРНИР МИКРОФОНА v7 (крупный план)",
          "барабан и шайба v6 убраны: цапфы юбки головки входят между плечами точно на оси вращения",
          [(hinge[:3], 460), (hinge[3:], 460)])
    sheet(p("sheet_tribune.png"), "GRÖNNERLAND — ТРИБУНА (v9)",
          "плинт, база, поле с эмблемой, карниз, столешница 104 см, пюпитр 15°",
          [(tribune[:2], 420), (tribune[2:], 420)])

    overview = [
        (p("flag_desk_front.png"), "flag_desk", "44 см"),
        (p("flag_wall_front.png"), "flag_wall", "234 × 117 см"),
        (p("flag_mast_front.png"), "flag_mast", "6.2 м"),
        (p("banner_wall_front.png"), "banner_wall", "163 × 320 см"),
        (p("banner_wide_front.png"), "banner_wide", "508 × 127 см"),
        (p("tribune_threequarter.png"), "tribune", "141 × 80 × 125 см"),
        (p("mic_desk_front.png"), "mic_desk", "0°"),
        (p("mic_desk_40_front.png"), "mic_desk_40", "40°"),
        (p("mic_desk_60_front.png"), "mic_desk_60", "60°"),
        (p("mic_floor_60_head_front.png"), "mic_floor_60", "стойка, 60° — вся головка"),
        (p("demo_slogan_threequarter.png"), "demo_slogan", "растяжка"),
    ]
    sheet(p("sheet_all.png"), "GRÖNNERLAND — ПРОПЫ СЪЕЗДА v9",
          "58 моделей, 30 материалов · трибуна v9 без ступеней: плинт, база, пилястры, эмблема 51 см, "
          "столешница 104 см, пюпитр 15° · StudioMDL не запускался",
          [(overview[:4], 380), (overview[4:8], 380), (overview[8:], 380)])


if __name__ == "__main__":
    main()
