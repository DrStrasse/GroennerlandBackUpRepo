#!/usr/bin/env python3
"""Превью моделей набора `gr_congress_props_v8` со «средним цветом материала».

Рендерер `render_smd_software.py` рисует без текстур, поэтому все материалы
выходили серыми. Здесь цвет каждой модели берётся из реального PNG-превью
материала, который положил `congress_surface_v8.py` (средний цвет альбедо),
и подставляется в тот же z-буферный рендер. Форма и рельеф видны честно,
цвет — приближение по текстуре.

    python3 scripts/render_congress_v8.py --pack <pack> --out <dir> \
        --model gr_state_emblem --azimuth 92 --elevation 6 --span 52
"""
from __future__ import annotations

import argparse
import importlib.util
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

_spec = importlib.util.spec_from_file_location(
    "render_smd_software", HERE / "render_smd_software.py")
_r = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_r)
read_smd = _r.read_smd
render = _r.render

SKIP = ("phys.smd", "idle.smd")


def material_colors(pack: Path) -> dict:
    """Средний цвет альбедо по PNG-превью каждого материала."""
    colors = {}
    mdir = pack / "materials" / "models" / "gr" / "props" / "congress"
    if not mdir.is_dir():
        return colors
    for png in sorted(mdir.glob("*.png")):
        if png.stem.endswith("_normal"):
            continue
        img = Image.open(png).convert("RGB")
        img.thumbnail((64, 64))
        arr = np.asarray(img, np.float32).reshape(-1, 3)
        # логотипы (флаг/баннер) наполовину белые — берём среднее по «плотной» части
        lum = arr.mean(axis=1)
        keep = arr[lum > 12]
        if len(keep) < 16:
            keep = arr
        colors[f"gr_{png.stem[3:]}" if png.stem.startswith("gr_") else png.stem] = \
            tuple(float(v) for v in keep.mean(axis=0))
    return colors


def smd_files(model_dir: Path):
    return [p for p in sorted(model_dir.glob("*.smd")) if p.name not in SKIP]


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True, type=Path,
                    help="каталог распакованного набора (…/gr_congress_props_v8)")
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--model", nargs="+", required=True)
    ap.add_argument("--size", type=int, default=720)
    ap.add_argument("--ss", type=int, default=2)
    ap.add_argument("--azimuth", type=float, default=92.0)
    ap.add_argument("--elevation", type=float, default=6.0)
    ap.add_argument("--span", type=float, default=None)
    ap.add_argument("--focus", default=None)
    ap.add_argument("--background", default="58,60,66")
    args = ap.parse_args()

    colors = material_colors(args.pack)
    bg = tuple(int(v) for v in args.background.split(","))
    root = args.pack / "modelsrc" / "gr" / "props"
    args.out.mkdir(parents=True, exist_ok=True)
    for name in args.model:
        files = smd_files(root / name)
        if not files:
            print(f"[warn] нет SMD: {name}")
            continue
        meshes = [read_smd(p) for p in files]
        allpos = np.concatenate([m[0] for m in meshes])
        lo, hi = allpos.min(axis=0), allpos.max(axis=0)
        center = np.array([float(v) for v in args.focus.split(",")]) if args.focus \
            else (lo + hi) / 2
        span = args.span if args.span else float(np.max(hi - lo)) / 2 * 1.15
        out = args.out / f"{name}.png"
        render(meshes, out, center, span, width=args.size, height=args.size,
               azimuth=args.azimuth, elevation=args.elevation, ss=args.ss,
               background=bg, colors=colors)
        used = sorted({m for mesh in meshes for m in mesh[2]})
        missing = [m for m in used if m not in colors]
        print(f"{out}: {len(files)} smd, span {span:.1f}, материалов {len(used)}"
              + (f", без цвета: {missing}" if missing else ""))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
