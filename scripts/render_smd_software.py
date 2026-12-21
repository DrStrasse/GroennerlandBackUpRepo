#!/usr/bin/env python3
"""Софт-рендер SMD без Blender: ортографическая проекция, painter's algorithm.

Нужен для быстрой проверки пропов глазами там, где нет bpy: рисует треугольники
по материалу, с тремя источниками света и z-сортировкой. Текстуры (VTF) не
используются — цвет берётся из карты материалов, поэтому годятся проверки формы,
посадки и пересечений, а не окончательный вид.

    python3 scripts/render_smd_software.py --smd a.smd b.smd --out x.png \
        --azimuth -60 --elevation 12 --size 700 --focus 0,0,13.6 --span 4
"""
from __future__ import annotations

import argparse
import math
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

DEFAULT_COLORS = {
    "gr_mic_body": (58, 60, 66),
    "gr_mic_steel": (150, 156, 164),
    "gr_mic_knurl": (96, 100, 108),
    "gr_mic_grille": (36, 38, 42),
    "gr_mic_cable": (28, 28, 30),
    "gr_brass": (176, 146, 82),
}


def read_smd(path: Path):
    """(позиции (N,3), индексы треугольников (T,3), материалы треугольников)."""
    pos, tris, mats = [], [], []
    material = None
    section = None
    pending = None
    with path.open("r", errors="replace") as fh:
        for raw in fh:
            s = raw.strip()
            if not s:
                continue
            if s in ("nodes", "skeleton", "triangles"):
                section = s
                continue
            if s == "end":
                if section == "triangles":
                    break
                section = None
                continue
            if section != "triangles":
                continue
            parts = s.split()
            if len(parts) >= 9 and parts[0].lstrip("-").isdigit():
                pos.append((float(parts[1]), float(parts[2]), float(parts[3])))
                tris.append(len(pos) - 1)
                if len(tris) % 3 == 0:
                    mats.append(pending)
            else:
                pending = s
    if not pos:
        return np.zeros((0, 3)), np.zeros((0, 3), int), []
    return np.asarray(pos, float).reshape(-1, 3), np.asarray(tris, int).reshape(-1, 3), mats


def camera(azimuth_deg, elevation_deg):
    az, el = math.radians(azimuth_deg), math.radians(elevation_deg)
    forward = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    right = np.cross(np.array([0.0, 0.0, 1.0]), forward)
    right /= np.linalg.norm(right)
    up = np.cross(forward, right)
    return forward, right, up


def render(meshes, out_path, center, span, width=760, height=760, azimuth=-60.0,
           elevation=12.0, ss=2, background=(58, 60, 66), colors=None):
    colors = {**DEFAULT_COLORS, **(colors or {})}
    W, H = width * ss, height * ss
    img = Image.new("RGB", (W, H), background)
    draw = ImageDraw.Draw(img)
    forward, right, up = camera(azimuth, elevation)
    scale = (min(W, H) * 0.5) / span
    lights = [(np.array([0.35, -0.75, 0.6]), 0.62), (np.array([-0.85, 0.25, 0.35]), 0.26),
              (np.array([0.1, 0.85, 0.2]), 0.2)]
    lights = [(d / np.linalg.norm(d), g) for d, g in lights]

    polys = []
    for pos, tris, mats in meshes:
        tri = pos[tris]
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        ln = np.linalg.norm(n, axis=1, keepdims=True)
        ln[ln < 1e-12] = 1.0
        normals = n / ln
        rel = tri - np.asarray(center, float)
        depth = rel @ forward
        sx, sy = rel @ right, rel @ up
        facing = normals @ (-forward)
        # двусторонняя закраска: нормаль разворачиваем к камере, иначе крышки
        # цилиндров выпадают из кадра и деталь выглядит пустой трубой
        normals = normals * np.where(facing >= 0.0, 1.0, -1.0)[:, None]
        shade = np.full(len(tri), 0.30)
        for d, g in lights:
            shade += g * np.maximum(normals @ d, 0.0)
        shade += 0.10 * (0.5 + 0.5 * normals[:, 2])
        shade = np.clip(shade, 0.20, 1.10)
        for i in np.argsort(depth.mean(axis=1)):
            col = colors.get(mats[i], (120, 120, 120))
            k = shade[i]
            c = tuple(int(min(255, max(0, v * k))) for v in col)
            pts = [(W * 0.5 + sx[i, j] * scale, H * 0.5 - sy[i, j] * scale) for j in range(3)]
            draw.polygon(pts, fill=c)
    img = img.resize((width, height), Image.LANCZOS)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return img


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--smd", nargs="+", required=True, type=Path)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--size", type=int, default=760)
    ap.add_argument("--azimuth", type=float, default=-60.0)
    ap.add_argument("--elevation", type=float, default=12.0)
    ap.add_argument("--focus", default=None, help="x,y,z — центр кадра")
    ap.add_argument("--span", type=float, default=None, help="полуразмер кадра в юнитах")
    args = ap.parse_args()

    meshes = [read_smd(p) for p in args.smd]
    allpos = np.concatenate([m[0] for m in meshes])
    lo, hi = allpos.min(axis=0), allpos.max(axis=0)
    center = np.array([float(v) for v in args.focus.split(",")]) if args.focus else (lo + hi) / 2
    span = args.span if args.span else float(np.max(hi - lo)) / 2 * 1.25
    render(meshes, args.out, center, span, width=args.size, height=args.size,
           azimuth=args.azimuth, elevation=args.elevation)
    print(f"{args.out}: {len(meshes)} файлов, кадр {np.round(center, 2)}, полуразмер {span:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
