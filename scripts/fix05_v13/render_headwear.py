"""Превью посадки головных уборов без Blender (ортографический софт-рендер).

Рисует голову и убор в трёх ракурсах, до и после правки, и отмечает вершины,
которые были внутри головы (красным) и остались после правки (жёлтым).

Запуск:
  python3 scripts/fix05_v13/render_headwear.py --src <source_current> --patched <patched> \
      --model female_01 --hat hat_beret.smd --out previews/beret_f01.png
"""
from __future__ import annotations

import argparse
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from smd_geometry import Smd, Surface

SKIN = (228, 186, 156)
CLOTH = (82, 86, 96)
HAIR = (60, 46, 36)
BAD = (226, 74, 62)
GOOD = (86, 214, 120)
BG = (26, 28, 33)


def basis(azimuth_deg: float, elevation_deg: float):
    az, el = math.radians(azimuth_deg), math.radians(elevation_deg)
    forward = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), math.sin(el)])
    right = np.cross(np.array([0.0, 0.0, 1.0]), forward)
    right /= np.linalg.norm(right)
    up = np.cross(forward, right)
    return forward, right, up


def draw_mesh(draw, mesh: Smd, color, center, extent, forward, right, up, W, H,
              shade_light=True):
    pos = mesh.positions
    tri = pos.reshape(-1, 3, 3)
    n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
    ln = np.linalg.norm(n, axis=1, keepdims=True)
    ln[ln < 1e-12] = 1.0
    normals = n / ln
    scale = (min(W, H) * 0.46) / extent
    rel = tri - center
    sx, sy, depth = rel @ right, rel @ up, rel @ forward
    facing = normals @ (-forward)
    shade = np.full(len(tri), 0.24)
    if shade_light:
        for d, g in ((np.array([0.3, -0.7, 0.65]), 0.62), (np.array([-0.8, 0.2, 0.35]), 0.26),
                     (np.array([0.1, 0.9, 0.2]), 0.2)):
            d = d / np.linalg.norm(d)
            shade += g * np.maximum(normals @ d, 0.0)
    shade = np.clip(shade, 0.14, 1.05)
    order = np.argsort(depth.mean(axis=1))
    for i in order:
        if facing[i] <= 0:
            continue
        k = shade[i]
        col = tuple(int(min(255, max(0, c * k))) for c in color)
        pts = [(W * 0.5 + sx[i, j] * scale, H * 0.5 - sy[i, j] * scale) for j in range(3)]
        draw.polygon(pts, fill=col)


def project(points, center, extent, forward, right, up, W, H):
    scale = (min(W, H) * 0.46) / extent
    rel = points - center
    return W * 0.5 + (rel @ right) * scale, H * 0.5 - (rel @ up) * scale


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--src", required=True, type=Path)
    ap.add_argument("--patched", required=True, type=Path)
    ap.add_argument("--model", required=True)
    ap.add_argument("--dept", default="fg")
    ap.add_argument("--hat", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--size", type=int, default=520)
    args = ap.parse_args()

    src = args.src / "modelsrc" if (args.src / "modelsrc").is_dir() else args.src
    patched = args.patched / "modelsrc" if (args.patched / "modelsrc").is_dir() else args.patched
    head_smd = Smd(src / args.model / "common" / "head.smd")
    head = Surface.from_smd(head_smd)
    src_hat = Smd(src / args.model / args.dept / args.hat)
    patched_hat_path = patched / args.model / args.dept / args.hat
    patched_hat = Smd(patched_hat_path) if patched_hat_path.exists() else src_hat

    def penetration(smd):
        groups = smd.welded_groups()
        uniq, first = np.unique(groups, return_index=True)
        signed, _ = head.signed_distance(smd.positions[first])
        return smd.positions[first][signed < 0]

    bad_before = penetration(src_hat)
    bad_after = penetration(patched_hat)

    pts = np.concatenate([head_smd.positions, src_hat.positions, patched_hat.positions])
    lo, hi = pts.min(axis=0), pts.max(axis=0)
    center = (lo + hi) / 2
    extent = float(np.max(hi - lo)) / 2 * 1.45

    views = ((0.0, 6.0), (-90.0, 6.0), (-40.0, 18.0))
    W = H = args.size
    canvas = Image.new("RGB", (W * len(views), H * 2), BG)
    for row, (hat, bad) in enumerate(((src_hat, bad_before), (patched_hat, bad_after))):
        for col, (az, el) in enumerate(views):
            tile = Image.new("RGB", (W, H), BG)
            draw = ImageDraw.Draw(tile)
            forward, right, up = basis(az, el)
            draw_mesh(draw, head_smd, SKIN, center, extent, forward, right, up, W, H)
            draw_mesh(draw, hat, CLOTH, center, extent, forward, right, up, W, H)
            if len(bad):
                px, py = project(bad, center, extent, forward, right, up, W, H)
                for x, y in zip(px, py):
                    draw.ellipse([x - 2, y - 2, x + 2, y + 2], fill=BAD if row == 0 else GOOD)
            label = f"{'BEFORE' if row == 0 else 'AFTER'}  {args.model} {args.hat}  "
            label += f"penetrating verts: {len(bad)}"
            draw.text((10, 8), label, fill=(225, 225, 225))
            canvas.paste(tile, (col * W, row * H))
    args.out.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(args.out)
    print(f"{args.out}: до {len(bad_before)} врезающихся вершин, после {len(bad_after)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
