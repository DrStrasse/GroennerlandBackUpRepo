#!/usr/bin/env python3
"""Превью микрофонов конгрессного пака без Blender.

Заменяет `render_congress_mics.py` (тот зовёт `render_smd_preview.py` на bpy),
когда Blender в песочнице недоступен. Читает те же SMD из уже собранного
пака, поэтому показывает ровно ту геометрию, что лежит в архиве.

Кадры повторяют имена прежних превью (`mic_desk_front.png` и т.д.), чтобы
контактные листы и отчёт не пришлось переписывать, и добавляют новые
крупные планы шарнира (`*_hinge.png`) — именно там была ошибка v6.

Usage:
  python3 scripts/render_congress_mics_software.py \
      --pack /tmp/out7/gr_congress_props_v7 --out previews/props_2026-12-19
"""
from __future__ import annotations

import argparse
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

MATS = ["mic_body", "mic_steel", "mic_grille", "brass", "mic_knurl", "mic_cable"]

# model, tag, azimuth, elevation, focus-z, span
#   az 180 = камера на +X (лицевая сторона пропа), az 215 = три четверти;
#   наклон головки идёт вокруг оси Y, поэтому профиль (az 180/0) показывает
#   наклон целиком, а три четверти — ещё и сетку.
JOBS = [
    ("mic_desk", "mic_desk", 180, 10, 9.2, 9.4),
    ("mic_desk", "mic_desk", 215, 12, 9.2, 9.4),
    ("mic_desk", "mic_desk_head", 180, 6, 13.9, 3.2),
    ("mic_desk", "mic_desk", 205, 8, 13.75, 1.6),
    ("mic_desk_40", "mic_desk_40", 180, 10, 9.0, 9.0),
    ("mic_desk_40", "mic_desk_40", 215, 12, 9.0, 9.0),
    ("mic_desk_40", "mic_desk_40_head", 180, 6, 13.9, 3.2),
    ("mic_desk_40", "mic_desk_40", 205, 8, 13.75, 1.6),
    ("mic_desk_60", "mic_desk_60", 180, 10, 8.8, 8.6),
    ("mic_desk_60", "mic_desk_60", 215, 12, 8.8, 8.6),
    ("mic_desk_60", "mic_desk_60_head", 180, 6, 13.9, 3.2),
    ("mic_desk_60", "mic_desk_60", 205, 8, 13.75, 1.6),
    ("mic_floor", "mic_floor", 180, 8, 30.5, 31.5),
    ("mic_floor", "mic_floor", 215, 10, 30.5, 31.5),
    ("mic_floor", "mic_floor_head", 180, 5, 58.3, 4.0),
    ("mic_floor", "mic_floor", 205, 7, 56.75, 2.0),
    ("mic_floor", "mic_floor_base", 180, 8, 5.2, 6.0),
    ("mic_floor_40", "mic_floor_40", 180, 8, 29.5, 31.0),
    ("mic_floor_40", "mic_floor_40", 215, 10, 29.5, 31.0),
    ("mic_floor_40", "mic_floor_40_head", 180, 5, 57.8, 4.0),
    ("mic_floor_40", "mic_floor_40", 205, 7, 56.75, 2.0),
    ("mic_floor_60", "mic_floor_60", 180, 8, 29.0, 30.5),
    ("mic_floor_60", "mic_floor_60", 215, 10, 29.0, 30.5),
    ("mic_floor_60", "mic_floor_60_head", 180, 5, 57.6, 4.0),
    ("mic_floor_60", "mic_floor_60", 205, 7, 56.75, 2.0),
]

VIEWS = {180: "front", 215: "threequarter"}


def load_renderer():
    spec = importlib.util.spec_from_file_location(
        "render_smd_software", os.path.join(HERE, "render_smd_software.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--size", default="720x800")
    a = ap.parse_args(argv)

    rs = load_renderer()
    modelsrc = os.path.join(a.pack, "modelsrc", "gr", "props")
    width, height = (int(v) for v in a.size.lower().split("x"))
    os.makedirs(a.out, exist_ok=True)

    meshes_cache = {}
    done = 0
    for model, tag, az, el, fz, span in JOBS:
        key = (model,)
        if key not in meshes_cache:
            mdir = os.path.join(modelsrc, model)
            meshes = []
            for m in MATS:
                smd = os.path.join(mdir, f"{model}_{m}.smd")
                if not os.path.exists(smd):
                    continue
                pos, tris, mats = rs.read_smd(__import__("pathlib").Path(smd))
                if len(pos):
                    meshes.append((pos, tris, mats))
            if not meshes:
                raise SystemExit("нет SMD для " + model)
            meshes_cache[key] = meshes
        suffix = VIEWS.get(az, "hinge")
        name = f"{tag}_{suffix}.png"
        out = os.path.join(a.out, name)
        rs.render(meshes_cache[key], __import__("pathlib").Path(out),
                  center=(0.0, 0.0, fz), span=span, width=width, height=height,
                  azimuth=az, elevation=el, ss=2)
        print("[render]", name, flush=True)
        done += 1
    print(f"готово: {done} кадров -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
