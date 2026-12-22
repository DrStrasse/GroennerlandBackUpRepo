#!/usr/bin/env python3
"""Превью набора `gr_congress_props_v8` с настоящими текстурами (UV-выборка).

Раньше цвет брался как средний по альбедо (`render_congress_v8.py`): полотнище
флага выходило ровным красным, эмблема на ткани не читалась, бахрома и обмотка
рукояти сливались. Здесь рендер `render_smd_textured.py` берёт цвет из реальной
PNG-текстуры материала по UV из SMD, поэтому на кадрах видно то, что попадёт
в игру: рисунок полотнища, эмаль, золото, ткань.

    python3 scripts/render_props_v8.py --pack /tmp/cgv8h/gr_congress_props_v8 \
        --dir previews/props_2026-12-19/v8
"""
from __future__ import annotations

import argparse
import importlib.util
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


tx = _load("render_smd_textured", HERE / "render_smd_textured.py")
bs = _load("build_congress_sheets", HERE / "build_congress_sheets.py")

# (файл, модель, азимут, возвышение)
VIEWS = [
    # --- полотнища ------------------------------------------------------- #
    ("flag_desk_front", "flag_desk", 8.0, 6.0),
    ("flag_desk_threequarter", "flag_desk", 46.0, 16.0),
    ("flag_wall_front", "flag_wall", 6.0, 4.0),
    ("flag_wall_threequarter", "flag_wall", 44.0, 14.0),
    ("flag_mast_front", "flag_mast", 8.0, 3.0),
    ("flag_mast_threequarter", "flag_mast", 44.0, 10.0),
    ("banner_wall_front", "banner_wall", 6.0, 3.0),
    ("banner_wall_threequarter", "banner_wall", 42.0, 12.0),
    ("banner_wide_front", "banner_wide", 6.0, 3.0),
    ("banner_wide_threequarter", "banner_wide", 42.0, 12.0),
    ("gr_standard_front", "gr_standard", 6.0, 3.0),
    ("gr_standard_threequarter", "gr_standard", 42.0, 9.0),
    ("gr_pennant_front", "gr_pennant", 6.0, 4.0),
    ("gr_pennant_threequarter", "gr_pennant", 44.0, 12.0),
    ("flag_crossbar_front", "flag_crossbar", 8.0, 6.0),
    ("flag_crossbar_threequarter", "flag_crossbar", 46.0, 14.0),
    # --- символика ------------------------------------------------------- #
    ("gr_state_emblem_front", "gr_state_emblem", 92.0, 3.0),
    ("gr_state_emblem_threequarter", "gr_state_emblem", 134.0, 14.0),
    ("gr_emblem_panel_front", "gr_emblem_panel", 92.0, 3.0),
    ("gr_emblem_panel_threequarter", "gr_emblem_panel", 130.0, 12.0),
    ("gr_medal_gold_front", "gr_medal_gold", 92.0, 3.0),
    ("gr_medal_gold_threequarter", "gr_medal_gold", 130.0, 14.0),
    ("gr_medal_silver_front", "gr_medal_silver", 92.0, 3.0),
    ("gr_medal_silver_threequarter", "gr_medal_silver", 130.0, 14.0),
    ("gr_medal_bronze_front", "gr_medal_bronze", 92.0, 3.0),
    ("gr_medal_bronze_threequarter", "gr_medal_bronze", 130.0, 14.0),
    ("gr_medal_bar_front", "gr_medal_bar", 92.0, 8.0),
    ("gr_medal_bar_threequarter", "gr_medal_bar", 128.0, 20.0),
    ("gr_order_star_front", "gr_order_star", 92.0, 3.0),
    ("gr_order_star_threequarter", "gr_order_star", 132.0, 16.0),
    ("gr_cockade_front", "gr_cockade", 92.0, 4.0),
    ("gr_cockade_threequarter", "gr_cockade", 128.0, 18.0),
    ("gr_badge_chest_front", "gr_badge_chest", 92.0, 6.0),
    ("gr_badge_chest_threequarter", "gr_badge_chest", 130.0, 18.0),
    # --- перенесённое из v7, теперь с текстурами ------------------------- #
    ("demo_slogan_front", "demo_slogan", 6.0, 3.0),
    ("demo_slogan_threequarter", "demo_slogan", 42.0, 10.0),
    # трибуна лицом к +X: азимут 200 — это её лицо, 20 — задняя стенка
    ("tribune_front", "tribune", 200.0, 5.0),
    ("tribune_threequarter", "tribune", 236.0, 15.0),
    ("tribune_side", "tribune", 272.0, 8.0),
    ("tribune_back", "tribune", 20.0, 12.0),
    ("mic_desk_front", "mic_desk", 92.0, 4.0),
    ("mic_desk_40_front", "mic_desk_40", 92.0, 4.0),
    ("mic_desk_60_front", "mic_desk_60", 92.0, 4.0),
    ("mic_floor_front", "mic_floor", 92.0, 4.0),
    ("mic_floor_40_front", "mic_floor_40", 92.0, 4.0),
    ("mic_floor_60_front", "mic_floor_60", 92.0, 4.0),
    ("mic_desk_head_front", "mic_desk", 92.0, 2.0),
    ("mic_floor_head_front", "mic_floor", 92.0, 2.0),
    ("let_a_front", "let_a", 30.0, 2.0),
    ("let_zh_front", "let_zh", 30.0, 2.0),
    ("let_ya_front", "let_ya", 30.0, 2.0),
]

TITLES = {
    "flag_desk_front": ("настольный флаг", "полотнище с волной, бахрома, кисть, точёная база"),
    "flag_desk_threequarter": ("настольный флаг 3/4", "виден провис полотнища и толщина"),
    "flag_wall_front": ("флаг на стене", "древко на двух кронштейнах, полотнище с рисунком"),
    "flag_wall_threequarter": ("флаг на стене 3/4", "кольца по верхнему краю, подгиб кромок"),
    "flag_mast_front": ("флагшток 2.2 м", "полотнище 84 x 56 см, фал, кнехт"),
    "flag_mast_threequarter": ("флагшток 3/4", "ткань с текстурой и рисунком"),
    "banner_wall_front": ("баннер настенный", "эмблема и монограмма на красном поле"),
    "banner_wall_threequarter": ("баннер настенный 3/4", "бахрома по низу, кисти"),
    "banner_wide_front": ("баннер широкий", "растяжка с эмблемой у древка"),
    "banner_wide_threequarter": ("баннер широкий 3/4", "провис и волна полотна"),
    "gr_standard_front": ("штандарт", "шёлк, бахрома, наконечник"),
    "gr_standard_threequarter": ("штандарт 3/4", "ткань и рисунок при косом свете"),
    "gr_pennant_front": ("вымпел", "длинный клин на коротком древке"),
    "gr_pennant_threequarter": ("вымпел 3/4", "провис клина"),
    "flag_crossbar_front": ("флаг на перекладине", "полотнище 92 x 126 см на девяти кольцах, бахрома, кисти"),
    "flag_crossbar_threequarter": ("флаг на перекладине 3/4", "древко, перекладина, наконечники"),
    "gr_state_emblem_front": ("герб", "чёрная шестерня 16 зубьев, белый глобус, чёрный меч"),
    "gr_state_emblem_threequarter": ("герб 3/4", "два слоя: щит с шестернёй и меч впереди"),
    "gr_emblem_panel_front": ("герб на панели", "рама с фаской, подложка, полотно с эмблемой"),
    "gr_emblem_panel_threequarter": ("герб на панели 3/4", "толщина рамы и ушки для подвеса"),
    "gr_medal_gold_front": ("награда I степени", "колодка, подвес, эмаль с эмблемой"),
    "gr_medal_gold_threequarter": ("награда I степени 3/4", "толщина диска и бортик"),
    "gr_medal_silver_front": ("награда II степени", "чёрная эмаль, серебро"),
    "gr_medal_silver_threequarter": ("награда II степени 3/4", "серебро и бортик"),
    "gr_medal_bronze_front": ("награда III степени", "красная эмаль, бронза"),
    "gr_medal_bronze_threequarter": ("награда III степени 3/4", "бронза и бортик"),
    "gr_medal_bar_front": ("колодка на три ленты", "рамка, ленты, булавка"),
    "gr_medal_bar_threequarter": ("колодка 3/4", "толщина и крепление"),
    "gr_order_star_front": ("орденская звезда", "восемь лучей, медальон с эмблемой"),
    "gr_order_star_threequarter": ("звезда 3/4", "лучи в два яруса"),
    "gr_cockade_front": ("кокарда", "концентрические кольца эмали"),
    "gr_cockade_threequarter": ("кокарда 3/4", "выпуклый рельеф"),
    "gr_badge_chest_front": ("нагрудный знак", "щит с эмалью и эмблемой"),
    "gr_badge_chest_threequarter": ("нагрудный знак 3/4", "толщина и булавка"),
    "demo_slogan_front": ("растяжка", "объёмные буквы на полотне"),
    "demo_slogan_threequarter": ("растяжка 3/4", "толщина букв, тени на ткани"),
    "tribune_front": ("трибуна, лицо", "плинт, база, поле с эмблемой, карниз, пюпитр"),
    "tribune_threequarter": ("трибуна, 3/4", "пилястры, филёнки, козырёк пюпитра"),
    "tribune_side": ("трибуна, профиль", "наклон пюпитра 15°, полка под микрофоны"),
    "tribune_back": ("трибуна, тыл", "люк на петлях, ручка-защёлка, ступеней нет"),
    "mic_desk_front": ("микрофон настольный 0°", "головка в покое"),
    "mic_desk_40_front": ("настольный 40°", "наклоняется вся головка"),
    "mic_desk_60_front": ("настольный 60°", "предел шарнира"),
    "mic_floor_front": ("стойка 0°", "гусёк и головка"),
    "mic_floor_40_front": ("стойка 40°", "наклон вокруг шарнира"),
    "mic_floor_60_front": ("стойка 60°", "предел шарнира"),
    "mic_desk_head_front": ("головка настольного", "корпус, сетка, купол"),
    "mic_floor_head_front": ("головка стойки", "корпус, сетка, купол"),
    "let_a_front": ("буква А", "литой объём, фаска, тыл"),
    "let_zh_front": ("буква Ж", "литой объём"),
    "let_ya_front": ("буква Я", "литой объём"),
}

SHEETS = [
    ("sheet_flags_v8.png", "GROENNERLAND - ПОЛОТНИЩА v8",
     "флаги, баннеры, штандарт, вымпел: ткань с настоящей текстурой и рисунком",
     [[("flag_desk_front", 620), ("flag_wall_front", 620), ("flag_mast_front", 620)],
      [("banner_wall_front", 620), ("banner_wide_front", 620), ("gr_standard_front", 620)],
      [("flag_crossbar_front", 620), ("flag_crossbar_threequarter", 620),
       ("gr_pennant_front", 620)],
      [("flag_mast_threequarter", 620), ("banner_wall_threequarter", 620),
       ("demo_slogan_front", 620)]]),
    ("sheet_heraldry_v8.png", "GROENNERLAND - СИМВОЛИКА v8",
     "герб, три степени награды, колодка, звезда, кокарда, нагрудный знак",
     [[("gr_state_emblem_front", 700), ("gr_state_emblem_threequarter", 700)],
      [("gr_medal_gold_front", 700), ("gr_medal_silver_front", 700),
       ("gr_medal_bronze_front", 700)],
      [("gr_order_star_front", 700), ("gr_cockade_front", 700),
       ("gr_badge_chest_front", 700)],
      [("gr_medal_bar_front", 700), ("gr_order_star_threequarter", 700),
       ("gr_badge_chest_threequarter", 700)],
      [("gr_emblem_panel_front", 700), ("gr_emblem_panel_threequarter", 700),
       ("gr_cockade_threequarter", 700)]]),
    ("sheet_mics_v8.png", "GROENNERLAND - МИКРОФОНЫ v8",
     "наклон головки вокруг шарнира: 0, 40, 60 градусов",
     [[("mic_desk_front", 700), ("mic_desk_40_front", 700), ("mic_desk_60_front", 700)],
      [("mic_floor_front", 700), ("mic_floor_40_front", 700), ("mic_floor_60_front", 700)]]),
]


def auto_span(meshes):
    lo, hi = tx.bbox_of(meshes)
    return max(4.0, float(np.linalg.norm(hi - lo)) * 0.52)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", type=Path, default=Path("/tmp/cgv8h/gr_congress_props_v8"))
    ap.add_argument("--dir", type=Path, default=Path("previews/props_2026-12-19/v8"))
    ap.add_argument("--only", nargs="*", default=None)
    a = ap.parse_args()
    pack = a.pack / "modelsrc" / "gr" / "props"
    out = a.dir
    out.mkdir(parents=True, exist_ok=True)
    textures = tx.load_textures(a.pack)

    for name, model, az, el in VIEWS:
        if a.only and name not in a.only:
            continue
        meshes = tx.load_model(pack, model)
        if not meshes:
            print(f"[skip] {model}: нет SMD")
            continue
        lo, hi = tx.bbox_of(meshes)
        center = (lo + hi) / 2.0
        # трибуна занимает кадр целиком: для неё полукадр теснее, иначе объект
        # теряется в поле, как было в превью v8
        span = auto_span(meshes) * (0.82 if model == "tribune" else 1.0)
        tx.render_textured(meshes, textures, out / f"{name}.png", center, span,
                           width=760, height=760, azimuth=az, elevation=el, ss=2)
        print(f"[textured] {name:32s} {model:18s} az {az:5.1f} el {el:4.1f}")

    if a.only:
        return 0
    for fname, title, sub, rows in SHEETS:
        items, heights = [], []
        for row in rows:
            items.append([(str(out / f"{n}.png"), *TITLES.get(n, (n, ""))) for n, _ in row])
            heights.append(max(h for _, h in row))
        bs.sheet(out / fname, title, sub, list(zip(items, heights)), width=2100)
        print(f"[sheet] {fname}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
