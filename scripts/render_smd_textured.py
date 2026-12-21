#!/usr/bin/env python3
"""Текстурный программный рендер SMD: z-буфер + выборка реальной текстуры по UV.

Зачем: `render_smd_software.py` рисует одним цветом на материал (без текстур),
поэтому полотнища флага выходили ровным красным, а эмблема, бахрома и ткань
не читались. Здесь у каждого треугольника есть UV (SMD пишет `u v` в строках
вершин), и цвет пикселя берётся из настоящей PNG-текстуры материала.

Что поддерживается:
* ортокамера с азимутом и возвышением (положительное — сверху);
* направленные источники + «фара» камеры, как в непрозрачном рендерере;
* z-буфер (не painter's algorithm: большие плоскости не съедают мелочь);
* билинейная выборка с зажимом по кромке, `wrap` для тайлящихся тканей;
* прозрачность по альфа-каналу текстуры и по таблице `alpha` (стекло).

    python3 scripts/render_smd_textured.py --pack <pack>/modelsrc/gr/props \
        --model gr_state_emblem --out /tmp/emblem.png --size 720
"""
from __future__ import annotations

import argparse
import importlib.util
import math
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent


def _load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


_r = _load("render_smd_software", HERE / "render_smd_software.py")
camera = _r.camera
SKIP = ("phys.smd", "idle.smd")


def read_smd_uv(path: Path):
    """(позиции (T,3,3), uv (T,3,2), нормали (T,3,3), материалы (T,))."""
    pos, nrm, uv, mats = [], [], [], []
    tri_pos, tri_nrm, tri_uv = [], [], []
    pending = None
    section = None
    with Path(path).open("r", errors="replace") as fh:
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
                tri_pos.append((float(parts[1]), float(parts[2]), float(parts[3])))
                tri_nrm.append((float(parts[4]), float(parts[5]), float(parts[6])))
                tri_uv.append((float(parts[7]), float(parts[8])))
                if len(tri_pos) == 3:
                    pos.append(tri_pos)
                    nrm.append(tri_nrm)
                    uv.append(tri_uv)
                    mats.append(pending)
                    tri_pos, tri_nrm, tri_uv = [], [], []
            else:
                pending = s
    if not pos:
        return (np.zeros((0, 3, 3)), np.zeros((0, 3, 2)), np.zeros((0, 3, 3)), [])
    return (np.asarray(pos, float), np.asarray(uv, float),
            np.asarray(nrm, float), list(mats))


def load_textures(pack: Path) -> dict:
    """{материал: (RGB float32 HxWx3, alpha HxW или None)} из PNG пака."""
    out = {}
    mdir = pack / "materials" / "models" / "gr" / "props" / "congress"
    if not mdir.is_dir():
        return out
    for png in sorted(mdir.glob("*.png")):
        if png.stem.endswith("_normal"):
            continue
        img = Image.open(png).convert("RGBA")
        arr = np.asarray(img, np.float32)
        out[png.stem] = (arr[:, :, :3], arr[:, :, 3] / 255.0)
    return out


def sample(tex, u, v):
    """Билинейная выборка. v=0 — низ текстуры (как в SMD), строка 0 PNG — верх."""
    rgb, alpha = tex
    h, w = rgb.shape[:2]
    x = np.mod(u, 1.0) * (w - 1)
    y = (1.0 - np.mod(v, 1.0)) * (h - 1)
    x0 = np.floor(x).astype(np.int32)
    y0 = np.floor(y).astype(np.int32)
    x1 = np.minimum(x0 + 1, w - 1)
    y1 = np.minimum(y0 + 1, h - 1)
    fx = (x - x0)[..., None]
    fy = (y - y0)[..., None]
    c00 = rgb[y0, x0]
    c10 = rgb[y0, x1]
    c01 = rgb[y1, x0]
    c11 = rgb[y1, x1]
    top = c00 * (1 - fx) + c10 * fx
    bot = c01 * (1 - fx) + c11 * fx
    col = top * (1 - fy) + bot * fy
    if alpha is None:
        return col, None
    a = (alpha[y0, x0] * (1 - fx[..., 0]) + alpha[y0, x1] * fx[..., 0]) * (1 - fy[..., 0]) + \
        (alpha[y1, x0] * (1 - fx[..., 0]) + alpha[y1, x1] * fx[..., 0]) * fy[..., 0]
    return col, a


def render_textured(meshes, textures, out_path, center, span, width=760, height=760,
                    azimuth=-60.0, elevation=12.0, background=(58, 60, 66),
                    fallback=None, alpha=None, ss=1, gain=1.0):
    """meshes: список (pos (T,3,3), uv (T,3,2), nrm (T,3,3), mats (T,))."""
    W, H = int(width * ss), int(height * ss)
    forward, right, up = camera(azimuth, elevation)
    scale = (min(W, H) * 0.5) / span
    center = np.asarray(center, float)
    lights = [(np.array([0.35, -0.75, 0.6]), 0.55), (np.array([-0.85, 0.25, 0.35]), 0.24),
              (np.array([0.1, 0.85, 0.2]), 0.18), (-forward, 0.30),
              (np.array([0.0, 0.0, -1.0]), 0.20)]
    lights = [(d / np.linalg.norm(d), g) for d, g in lights]
    fallback = fallback or {}

    buf = np.empty((H, W, 3), np.float32)
    buf[:] = np.asarray(background, np.float32)
    zbuf = np.full((H, W), np.inf, np.float32)

    for pos, uv, nrm, mats in meshes:
        if len(pos) == 0:
            continue
        n = np.cross(pos[:, 1] - pos[:, 0], pos[:, 2] - pos[:, 0])
        ln = np.linalg.norm(n, axis=1, keepdims=True)
        ln[ln < 1e-12] = 1.0
        fn = n / ln
        avg = nrm.mean(axis=1)
        al = np.linalg.norm(avg, axis=1, keepdims=True)
        good = al[:, 0] > 1e-6
        if good.any():
            fn[good] = (avg / np.where(al < 1e-12, 1.0, al))[good]
        rel = pos - center
        sx = rel @ right * scale
        sy = -(rel @ up) * scale
        sz = rel @ forward
        facing = fn @ (-forward)
        fn = fn * np.where(facing >= 0.0, 1.0, -1.0)[:, None]
        shade = np.full(len(pos), 0.36, np.float32)
        for d, g in lights:
            shade += g * np.maximum(fn @ d, 0.0)
        shade += 0.10 * (0.5 + 0.5 * fn[:, 2])
        shade = np.clip(shade, 0.22, 1.15) * gain

        for i in range(len(pos)):
            xs = sx[i] + W * 0.5
            ys = sy[i] + H * 0.5
            zs = sz[i]
            x0 = int(max(0, math.floor(xs.min())))
            x1 = int(min(W - 1, math.ceil(xs.max())))
            y0 = int(max(0, math.floor(ys.min())))
            y1 = int(min(H - 1, math.ceil(ys.max())))
            if x1 < x0 or y1 < y0:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1 + 1) + 0.5,
                                 np.arange(y0, y1 + 1) + 0.5)
            det = ((ys[1] - ys[2]) * (xs[0] - xs[2])
                   + (xs[2] - xs[1]) * (ys[0] - ys[2]))
            if abs(det) < 1e-12:
                continue
            w0 = ((ys[1] - ys[2]) * (gx - xs[2]) + (xs[2] - xs[1]) * (gy - ys[2])) / det
            w1 = ((ys[2] - ys[0]) * (gx - xs[2]) + (xs[0] - xs[2]) * (gy - ys[2])) / det
            w2 = 1.0 - w0 - w1
            eps = -1e-6
            inside = (w0 >= eps) & (w1 >= eps) & (w2 >= eps)
            if not inside.any():
                continue
            zz = w0 * zs[0] + w1 * zs[1] + w2 * zs[2]
            sub_z = zbuf[y0:y1 + 1, x0:x1 + 1]
            m = inside & (zz < sub_z)
            if not m.any():
                continue
            mat = mats[i]
            tex = textures.get(mat)
            if tex is None:
                col = np.asarray(fallback.get(mat, (120, 120, 120)), np.float32)
                c = np.clip(col * shade[i], 0, 255)
                pix = np.broadcast_to(c, (int(m.sum()), 3))
                sub_z[m] = zz[m]
                buf[y0:y1 + 1, x0:x1 + 1][m] = pix
                continue
            u = w0 * uv[i, 0, 0] + w1 * uv[i, 1, 0] + w2 * uv[i, 2, 0]
            v = w0 * uv[i, 0, 1] + w1 * uv[i, 1, 1] + w2 * uv[i, 2, 1]
            col, a = sample(tex, u[m], v[m])
            col = np.clip(col * shade[i], 0, 255)
            sub_c = buf[y0:y1 + 1, x0:x1 + 1]
            sub_z[m] = zz[m]
            if a is None:
                sub_c[m] = col
            else:
                sub_c[m] = sub_c[m] * (1.0 - a[:, None]) + col * a[:, None]

    img = Image.fromarray(np.clip(buf, 0, 255).astype(np.uint8), "RGB")
    if ss != 1:
        img = img.resize((width, height), Image.LANCZOS)
    Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    img.save(out_path)
    return img


def load_model(pack: Path, name: str):
    meshes = []
    for p in sorted((pack / name).glob("*.smd")):
        if p.name.endswith(SKIP):
            continue
        meshes.append(read_smd_uv(p))
    return meshes


def bbox_of(meshes):
    pts = np.concatenate([m[0].reshape(-1, 3) for m in meshes if len(m[0])])
    return pts.min(axis=0), pts.max(axis=0)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True, type=Path)
    ap.add_argument("--model", required=True)
    ap.add_argument("--out", required=True, type=Path)
    ap.add_argument("--size", type=int, default=720)
    ap.add_argument("--azimuth", type=float, default=92.0)
    ap.add_argument("--elevation", type=float, default=6.0)
    ap.add_argument("--span", type=float, default=None)
    a = ap.parse_args()
    pack = a.pack if (a.pack / a.model).is_dir() else a.pack / "modelsrc" / "gr" / "props"
    meshes = load_model(pack, a.model)
    lo, hi = bbox_of(meshes)
    center = (lo + hi) / 2
    span = a.span or float(np.linalg.norm(hi - lo)) * 0.62
    tex = load_textures(pack.parent.parent.parent if (pack.parent.parent.parent / "materials").is_dir() else pack.parent)
    render_textured(meshes, tex, a.out, center, span, width=a.size, height=a.size,
                    azimuth=a.azimuth, elevation=a.elevation)
    print(f"[textured] {a.model} -> {a.out}  ({len(meshes)} smd)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
