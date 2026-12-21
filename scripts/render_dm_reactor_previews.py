#!/usr/bin/env python3
"""Превью реактора ДМ-4 (v8) программным рендерером — Blender в песочнице нет.

Рендерит по тем же SMD, что попадают в пак, и собирает контактные листы.
Камера ортографическая, положительный `elevation` — сверху вниз (см.
`render_smd_software.camera`). Интерьерные виды снимаются с `clip`: near-плоскость
разрезает стены и коробки, ближняя половина зала убирается, поэтому ядро видно.

    python3 scripts/render_dm_reactor_previews.py \\
        --pack /tmp/dmr/gr_darkmatter_reactor/modelsrc/gr/props \\
        --dir previews/darkmatter_reactor_2026-12-19
"""
import argparse
import importlib.util
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


rs = _load("render_smd_software", HERE / "render_smd_software.py")
bs = _load("build_congress_sheets", HERE / "build_congress_sheets.py")

HALL, CORE, GANTRY, CONSOLE, TERMINAL = "hal", "cor", "gan", "con", "ter"

# (файл, набор, азимут, возвышение, фокус, полукадр, clip, размер)
VIEWS = [
    # --- зал снаружи: куб 16×16×11.2 м --------------------------------- #
    ("room_exterior_a.png", (HALL,), -38, 26, (0, 0, 560), 1300, None, 660),
    ("room_exterior_b.png", (HALL,), 54, 34, (0, 0, 560), 1300, None, 660),
    # --- разрез: ближняя половина зала срезана -------------------------- #
    ("room_interior_a.png", (HALL, CORE, GANTRY), -28, 24, (0, 0, 470), 1260, -560, 700),
    ("room_interior_b.png", (HALL, CORE, GANTRY), 34, 18, (0, 0, 470), 1260, -560, 700),
    ("room_interior_c.png", (HALL, CORE, GANTRY), 118, 30, (0, 0, 440), 1260, -560, 700),
    # --- гермодверь в стене +X ------------------------------------------ #
    ("room_door.png", (HALL,), 12, 8, (740, 0, 210), 460, -200, 620),
    # --- ядро ----------------------------------------------------------- #
    ("core_front.png", (CORE,), 0, 6, (0, 0, 560), 940, None, 660),
    ("core_threequarter.png", (CORE,), -35, 24, (0, 0, 540), 980, None, 660),
    ("core_dais_top.png", (CORE,), 30, 42, (0, 0, 215), 1150, None, 660),
    ("core_glass_macro.png", (CORE,), -22, 10, (0, -150, 560), 430, None, 660),
    # --- обход, мостики, лестница --------------------------------------- #
    ("gantry_ring.png", (GANTRY,), -30, 20, (0, 0, 560), 1280, None, 660),
    ("gantry_stair.png", (GANTRY,), -40, 34, (-380, -700, 300), 980, None, 660),
    ("gantry_stair_side.png", (GANTRY,), -92, 12, (-380, -700, 290), 980, None, 660),
    ("gantry_stair_bottom.png", (HALL, GANTRY), -70, 14, (-600, -560, 220), 520, -160, 620),
    ("gantry_stair_top.png", (GANTRY,), 162, 22, (-95, -700, 540), 250, None, 620),
    ("gantry_walkway_clear.png", (HALL, GANTRY, CORE), 70, 26, (0, 0, 470), 1260, -560, 700),
    # --- настенный щит и рабочее место у стены --------------------------- #
    ("wall_cabinet.png", (HALL,), 24, 8, (500, -730, 290), 320, -120, 620),
    # --- рабочее место оператора и терминал доступа, отдельными пропами -- #
    ("console_prop.png", (CONSOLE,), 148, 16, (0, 0, 30), 92, None, 660),
    ("console_front.png", (CONSOLE,), 92, 6, (0, 0, 28), 76, None, 660),
    ("console_panel.png", (CONSOLE,), 104, 3, (0, 0, 42), 58, None, 660),
    ("terminal_prop.png", (TERMINAL,), 148, 14, (0, 0, 31), 46, None, 660),
    ("terminal_front.png", (TERMINAL,), 92, 5, (0, 0, 31), 40, None, 660),
]

TITLES = {
    "room_exterior_a.png": ("зал снаружи, 3/4", "куб 16 × 16 × 11.2 м: панели, рёбра, фриз, цоколь"),
    "room_exterior_b.png": ("зал снаружи, вид с другой стороны", "цоколь, панели, верхняя кромка"),
    "room_interior_a.png": ("разрез зала, азимут −28°", "ядро на подиуме, обход r 470–560, потолочное кольцо"),
    "room_interior_b.png": ("разрез зала, азимут 34°", "лестница у стены −Y, мостик 270°"),
    "room_interior_c.png": ("разрез зала, азимут 118°", "щиты на стенах с лотками, обход без консолей"),
    "room_door.png": ("гермодверь в стене +X", "рама, полотно, рёбра, колесо-задвижка"),
    "core_front.png": ("ядро, фронт", "сфера r 300 из четырёх стёкол, 6 лап, корона"),
    "core_threequarter.png": ("ядро, 3/4", "вложенные оболочки, рёбра, лучи короны"),
    "core_dais_top.png": ("подиум сверху", "три ступени, латунные пояса, настил, спицы"),
    "core_glass_macro.png": ("стекло крупно", "clear / tint / deep, рёбра и плазма за ними"),
    "gantry_ring.png": ("обход и мостики", "24 сектора, ограждения с проёмами на 4 мостика"),
    "gantry_stair.png": ("лестница, 3/4 сверху", "один марш 70 ступеней, верх на кромке мостика"),
    "gantry_stair_side.png": ("лестница в профиль", "уклон 38.7°, тетивы, стойки ограждения"),
    "gantry_stair_bottom.png": ("низ марша", "башмак на полу, упоры из тетивы в стену"),
    "gantry_stair_top.png": ("верх марша", "верхняя ступень вровень с настилом мостика"),
    "gantry_walkway_clear.png": ("обход свободен", "на настиле нет ни пультов, ни ящиков"),
    "wall_cabinet.png": ("щит на стене", "корпус прижат к стене, кронштейны, лоток по полу"),
    "console_prop.png": ("dm_reactor_console, 3/4", "тумба с дверцей, столешница 76 см, клин с панелью 28.6°, кресло сбоку"),
    "console_front.png": ("dm_reactor_console, фронт", "табло 4 × 3, экран с козырьком, четыре прибора, клавишное поле"),
    "console_panel.png": ("dm_reactor_console, панель", "рамка экрана, ряд кнопок, приборы со стрелками, табло"),
    "terminal_prop.png": ("dm_reactor_terminal, 3/4", "стойка на анкерах, голова-клин 22°, рамка экрана, клавиши, считыватель"),
    "terminal_front.png": ("dm_reactor_terminal, фронт", "экран в рамке, три клавиши, щель карты, индикаторы, сальник в полу"),
}

SHEETS = [
    ("sheet_reactor.png", "GRÖNNERLAND — РЕАКТОР ДМ-4: ЗАЛ",
     "разрез по ближней половине зала, ядро из четырёх стёкол, обход r 470–560",
     [[("room_exterior_a.png", 660), ("room_exterior_b.png", 660)],
      [("room_interior_a.png", 700), ("room_interior_b.png", 700), ("room_interior_c.png", 700)],
      [("room_door.png", 620)]]),
    ("sheet_core.png", "GRÖNNERLAND — РЕАКТОР ДМ-4: ЯДРО",
     "четыре прозрачные оболочки, шесть лап-захватов, подиум с настилом",
     [[("core_front.png", 660), ("core_threequarter.png", 660), ("core_glass_macro.png", 660)],
      [("core_dais_top.png", 660)]]),
    ("sheet_gantry.png", "GRÖNNERLAND — РЕАКТОР ДМ-4: ОБХОД И ЛЕСТНИЦА",
     "кольцо обхода, четыре мостика, один марш 70 ступеней до кромки мостика",
     [[("gantry_ring.png", 660), ("gantry_stair.png", 660), ("gantry_stair_side.png", 660)],
      [("gantry_stair_top.png", 620), ("gantry_stair_bottom.png", 620),
       ("gantry_walkway_clear.png", 620)],
      [("wall_cabinet.png", 620), ("console_prop.png", 620), ("terminal_prop.png", 620)]]),
]


def collect(pack: Path, tags):
    files = []
    for tag in tags:
        for prop in ("dm_reactor_hall", "dm_reactor_core", "dm_reactor_gantry",
                     "dm_reactor_console", "dm_reactor_terminal"):
            if not prop.split("_")[-1].startswith(tag):
                continue
            for p in sorted((pack / prop).glob("*.smd")):
                if p.name.endswith(("phys.smd", "idle.smd")):
                    continue
                files.append(p)
    return files


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", default="/tmp/dmr/gr_darkmatter_reactor/modelsrc/gr/props")
    ap.add_argument("--dir", default="previews/darkmatter_reactor_2026-12-19")
    a = ap.parse_args()
    pack, out_dir = Path(a.pack), Path(a.dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    cache = {}

    def meshes(tags):
        key = "".join(tags)
        if key not in cache:
            files = collect(pack, tags)
            if not files:
                raise SystemExit(f"нет SMD для набора {tags} в {pack}")
            cache[key] = [rs.read_smd(p) for p in files]
        return cache[key]

    for name, tags, az, el, focus, span, clip, size in VIEWS:
        out = out_dir / name
        ms = meshes(tags)
        rs.render(ms, out, focus, span, width=size, height=size,
                  azimuth=az, elevation=el, clip=clip)
        print(f"[render] {name:26s} {len(ms):2d} smd  az {az:5.1f} el {el:4.1f}  "
              f"span {span:5.0f}  clip {clip}")

    for name, title, sub, rows in SHEETS:
        items = [[(str(out_dir / f), *TITLES.get(f, (f, ""))) for f, _ in row] for row in rows]
        heights = [max(h for _, h in row) for row in rows]
        bs.sheet(str(out_dir / name), title, sub,
                 [(it, h) for it, h in zip(items, heights)], width=2100)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
