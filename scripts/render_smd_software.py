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
    # ДМ-4: реакторный зал и стеклянное ядро
    "dm_glass_clear": (156, 196, 208),
    "dm_glass_tint": (116, 168, 150),
    "dm_glass_deep": (72, 108, 122),
    "dm_glass_frost": (188, 202, 210),
    "dm_steel": (146, 152, 160),
    "dm_steel_dark": (86, 92, 100),
    "dm_brass": (178, 148, 84),
    "dm_copper": (166, 108, 78),
    "dm_ribbed": (120, 126, 134),
    "dm_paint": (86, 96, 104),
    "dm_paint_dark": (58, 62, 70),
    "dm_paint_red": (122, 48, 44),
    "dm_concrete": (104, 104, 106),
    "dm_plasma": (206, 236, 255),
    "dm_lamp": (244, 240, 220),
}

# альфа "по материалу" — как в VMT: стекло $translucent, плазма $additive
ADDITIVE = {"dm_plasma", "dm_lamp"}

DEFAULT_ALPHA = {
    "dm_glass_clear": 0.30,
    "dm_glass_tint": 0.42,
    "dm_glass_deep": 0.52,
    "dm_glass_frost": 0.46,
    "dm_plasma": 0.55,
}


def read_smd(path: Path):
    """(позиции (N,3), индексы (T,3), материалы, нормали вершин (N,3) или None)."""
    pos, tris, mats, nrm = [], [], [], []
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
                try:
                    nrm.append((float(parts[4]), float(parts[5]), float(parts[6])))
                except (IndexError, ValueError):
                    nrm.append((0.0, 0.0, 0.0))
                tris.append(len(pos) - 1)
                if len(tris) % 3 == 0:
                    mats.append(pending)
            else:
                pending = s
    if not pos:
        return np.zeros((0, 3)), np.zeros((0, 3), int), [], None
    n = np.asarray(nrm, float).reshape(-1, 3)
    if not np.any(n):
        n = None
    return np.asarray(pos, float).reshape(-1, 3), np.asarray(tris, int).reshape(-1, 3), mats, n


def camera(azimuth_deg, elevation_deg):
    """Ортокамера. Положительный elevation — камера СВЕРХУ и смотрит вниз.

    Раньше здесь стоял `+sin(el)`: взгляд уходил вверх, камера оказывалась
    под сценой, и горизонтальные поверхности (пол, крышки) рисовались с
    изнанки — чёрными. Знак исправлен, поэтому все ракурсы читаются сверху.
    """
    az, el = math.radians(azimuth_deg), math.radians(elevation_deg)
    forward = np.array([math.cos(el) * math.cos(az), math.cos(el) * math.sin(az), -math.sin(el)])
    right = np.cross(np.array([0.0, 0.0, 1.0]), forward)
    right /= np.linalg.norm(right)
    up = np.cross(forward, right)
    return forward, right, up


def clip_near(tri, vn3, mats, center, forward, clip):
    """Обрезать геометрию плоскостью (p - center) @ forward >= clip.

    Раньше треугольник выбрасывался целиком, если его ближняя вершина уходила
    за плоскость. Из-за этого длинные коробки стен (1600 юнитов вдоль оси
    взгляда) оставались целиком и их ближний край закрывал интерьер. Здесь
    выполняется честный разрез: пересечённые треугольники делятся по
    плоскости, координаты и нормали интерполируются.
    """
    dep = (tri - center) @ forward
    inside_all = dep.min(axis=1) >= clip
    if inside_all.all():
        return tri, vn3, mats
    out_p, out_n, out_m = [], [], []
    for i in np.where(inside_all)[0]:
        out_p.append(tri[i])
        out_m.append(mats[i])
        out_n.append(None if vn3 is None else vn3[i])
    for i in np.where(~inside_all)[0]:
        if dep[i].max() < clip:
            continue                      # треугольник целиком перед плоскостью
        pts, nrm = [], []
        for a in range(3):
            b = (a + 1) % 3
            da, db = dep[i, a] - clip, dep[i, b] - clip
            if da >= 0.0:
                pts.append(tri[i, a])
                nrm.append(None if vn3 is None else vn3[i, a])
            if (da >= 0.0) != (db >= 0.0):
                t = da / (da - db)
                pts.append(tri[i, a] + (tri[i, b] - tri[i, a]) * t)
                nrm.append(None if vn3 is None else
                           vn3[i, a] + (vn3[i, b] - vn3[i, a]) * t)
        for k in range(1, len(pts) - 1):   # веер из разрезанного полигона
            out_p.append(np.array([pts[0], pts[k], pts[k + 1]]))
            out_m.append(mats[i])
            out_n.append(None if vn3 is None else
                         np.array([nrm[0], nrm[k], nrm[k + 1]]))
    if not out_p:
        return np.zeros((0, 3, 3)), None, []
    tri_new = np.array(out_p)
    mats_new = list(out_m)
    vn_new = None
    if vn3 is not None:
        vn_new = np.array([n if n is not None else np.zeros((3, 3)) for n in out_n])
    return tri_new, vn_new, mats_new


def render(meshes, out_path, center, span, width=760, height=760, azimuth=-60.0,
           elevation=12.0, ss=1, background=(58, 60, 66), colors=None, alpha=None,
           clip=None):
    """Z-буферный рендер: большие плоскости (стены, пол) больше не «съедают»
    мелкие детали, как это делал painter's algorithm по среднему depth."""
    colors = {**DEFAULT_COLORS, **(colors or {})}
    alpha = {**DEFAULT_ALPHA, **(alpha or {})}
    W, H = int(width * ss), int(height * ss)
    forward, right, up = camera(azimuth, elevation)
    scale = (min(W, H) * 0.5) / span
    center = np.asarray(center, float)
    # три направленных + «фара» от камеры + слабый отражённый свет снизу:
    # без последнего потолочные плиты и днища коробок рисовались в ноль.
    lights = [(np.array([0.35, -0.75, 0.6]), 0.55), (np.array([-0.85, 0.25, 0.35]), 0.24),
              (np.array([0.1, 0.85, 0.2]), 0.18), (-forward, 0.30),
              (np.array([0.0, 0.0, -1.0]), 0.20)]
    lights = [(d / np.linalg.norm(d), g) for d, g in lights]

    buf = np.empty((H, W, 3), np.float32)
    buf[:] = np.asarray(background, np.float32)
    zbuf = np.full((H, W), np.inf, np.float32)

    opaque, transparent = [], []
    for mesh in meshes:
        pos, tris, mats = mesh[0], mesh[1], mesh[2]
        vn = mesh[3] if len(mesh) > 3 else None
        tri = pos[tris]
        vn3 = vn[tris] if vn is not None else None
        if clip is not None:
            tri, vn3, mats = clip_near(tri, vn3, mats, center, forward, clip)
            if len(tri) == 0:
                continue                  # весь меш перед плоскостью среза
        n = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        ln = np.linalg.norm(n, axis=1, keepdims=True)
        ln[ln < 1e-12] = 1.0
        normals = n / ln
        if vn3 is not None:
            avg = vn3.mean(axis=1)
            al = np.linalg.norm(avg, axis=1, keepdims=True)
            good = al[:, 0] > 1e-6
            if good.any():
                normals[good] = (avg / np.where(al < 1e-12, 1.0, al))[good]
        rel = tri - center
        x = rel @ right * scale
        y = -(rel @ up) * scale
        z = rel @ forward
        facing = normals @ (-forward)
        normals = normals * np.where(facing >= 0.0, 1.0, -1.0)[:, None]
        shade = np.full(len(tri), 0.36, np.float32)
        for d, g in lights:
            shade += g * np.maximum(normals @ d, 0.0)
        shade += 0.10 * (0.5 + 0.5 * normals[:, 2])
        shade = np.clip(shade, 0.22, 1.15)
        for i in range(len(tri)):
            col = colors.get(mats[i], (120, 120, 120))
            c = np.clip(np.array(col, np.float32) * shade[i], 0, 255)
            item = (x[i] + W * 0.5, y[i] + H * 0.5, z[i], c, mats[i])
            if mats[i] in alpha:
                a = float(alpha[mats[i]])
                graze = 1.0 - abs(float(facing[i]))
                item = item + (min(0.97, a + (1.0 - a) * 0.55 * graze * graze), mats[i] in ADDITIVE)
                transparent.append(item)
            else:
                opaque.append(item)

    def raster(item, blend):
        xs, ys, zs = item[0], item[1], item[2]
        c = item[3]
        x0 = int(max(0, np.floor(xs.min())))
        x1 = int(min(W - 1, np.ceil(xs.max())))
        y0 = int(max(0, np.floor(ys.min())))
        y1 = int(min(H - 1, np.ceil(ys.max())))
        if x1 < x0 or y1 < y0:
            return
        px = np.arange(x0, x1 + 1) + 0.5
        py = np.arange(y0, y1 + 1) + 0.5
        gx, gy = np.meshgrid(px, py)
        # барицентрика
        x0v, y0v = xs[0], ys[0]
        x1v, y1v = xs[1], ys[1]
        x2v, y2v = xs[2], ys[2]
        det = (y1v - y2v) * (x0v - x2v) + (x2v - x1v) * (y0v - y2v)
        if abs(det) < 1e-12:
            return
        w0 = ((y1v - y2v) * (gx - x2v) + (x2v - x1v) * (gy - y2v)) / det
        w1 = ((y2v - y0v) * (gx - x2v) + (x0v - x2v) * (gy - y2v)) / det
        w2 = 1.0 - w0 - w1
        eps = -1e-6
        inside = (w0 >= eps) & (w1 >= eps) & (w2 >= eps) & ((w0 + w1 + w2) <= 1.0 + 1e-6)
        if not inside.any():
            return
        zz = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
        sub_z = zbuf[y0:y1 + 1, x0:x1 + 1]
        sub_c = buf[y0:y1 + 1, x0:x1 + 1]
        if blend is None:
            m = inside & (zz < sub_z)
            if not m.any():
                return
            sub_z[m] = zz[m]
            sub_c[m] = c
        else:
            m = inside & (zz <= sub_z + 1e-4)
            if not m.any():
                return
            a = blend[0]
            if blend[1]:
                sub_c[m] = np.clip(sub_c[m] + c * a * 1.35, 0, 255)
            else:
                sub_c[m] = sub_c[m] * (1.0 - a) + c * a

    for item in opaque:
        raster(item, None)
    # прозрачное — от дальних к ближним, поверх готового кадра
    for item in sorted(transparent, key=lambda t: -float(np.mean(t[2]))):
        raster(item, (item[5], item[6]))

    img = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), "RGB")
    if (W, H) != (width, height):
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
    ap.add_argument("--clip", type=float, default=None,
                    help="срезать геометрию ближе этой глубины (интерьерные виды: 0)")
    args = ap.parse_args()

    meshes = [read_smd(p) for p in args.smd]
    allpos = np.concatenate([m[0] for m in meshes])
    lo, hi = allpos.min(axis=0), allpos.max(axis=0)
    center = np.array([float(v) for v in args.focus.split(",")]) if args.focus else (lo + hi) / 2
    span = args.span if args.span else float(np.max(hi - lo)) / 2 * 1.25
    render(meshes, args.out, center, span, width=args.size, height=args.size,
           azimuth=args.azimuth, elevation=args.elevation, clip=args.clip)
    print(f"{args.out}: {len(meshes)} файлов, кадр {np.round(center, 2)}, полуразмер {span:.2f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
