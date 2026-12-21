#!/usr/bin/env python3
"""Build static Source props (.smd/.qc) plus their materials (.vmt/.vtf).

Geometry is generated here from a JSON spec - boxes, plates, cylinders,
mouldings and wavy cloth - so every prop in a pack can be rebuilt from scratch
and re-textured by swapping the art files.

Output layout (a normal modelsrc / materials tree):

    <out>/<pack>/modelsrc/gr/props/<prop>/<prop>.qc, *.smd
    <out>/<pack>/materials/models/gr/props/<lib>/<mat>.vmt, *.vtf, *.png

Nothing is compiled here: the tree is meant for a local StudioMDL run.

    python3 scripts/build_props.py --spec props/congress/props.json --out /tmp/props
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import sys

# --------------------------------------------------------------------------- #
# geometry primitives (Source units: 1 unit = 1 inch, Z up, +X forward)
# --------------------------------------------------------------------------- #


def _normal(a, b, c):
    ux, uy, uz = b[0] - a[0], b[1] - a[1], b[2] - a[2]
    vx, vy, vz = c[0] - a[0], c[1] - a[1], c[2] - a[2]
    nx, ny, nz = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
    n = math.sqrt(nx * nx + ny * ny + nz * nz) or 1.0
    return (nx / n, ny / n, nz / n)


def quad(a, b, c, d, uvs, flip=False):
    """Two triangles sharing one flat normal; uvs = (uv_a, uv_b, uv_c, uv_d)."""
    if flip:
        a, b, c, d = d, c, b, a
        uvs = (uvs[3], uvs[2], uvs[1], uvs[0])
    n = _normal(a, b, c)
    ua, ub, uc, ud = uvs
    return [(a, b, c, ua, ub, uc, n), (a, c, d, ua, uc, ud, n)]


def tri(a, b, c, uvs):
    """One triangle with a flat normal."""
    n = _normal(a, b, c)
    ua, ub, uc = uvs
    return [(a, b, c, ua, ub, uc, n)]


def _vkey(p, nd=5):
    return (round(p[0], nd), round(p[1], nd), round(p[2], nd))


def smooth_normals(tris, angle_deg=40.0):
    """Average normals per vertex — Blender's "shade smooth" with auto-smooth.

    Vertices on the same position share one normal, but only faces whose normals
    are within `angle_deg` of each other are blended; anything sharper keeps its
    own flat normal, so boxes and chamfers stay crisp while cylinders, spheres,
    turned (lathe) profiles and tubes lose their facets.
    """
    if not tris:
        return tris
    cos_t = math.cos(math.radians(angle_deg))
    fns = [_normal(t[0], t[1], t[2]) for t in tris]
    shared = {}
    for i, t in enumerate(tris):
        for p in t[:3]:
            shared.setdefault(_vkey(p), []).append(i)

    out = []
    for i, (a, b, c, ua, ub, uc, n) in enumerate(tris):
        fn = fns[i]
        corners = []
        for p in (a, b, c):
            acc = [0.0, 0.0, 0.0]
            for j in shared[_vkey(p)]:
                other = fns[j]
                if other[0] * fn[0] + other[1] * fn[1] + other[2] * fn[2] >= cos_t - 1e-9:
                    acc[0] += other[0]
                    acc[1] += other[1]
                    acc[2] += other[2]
            ln = math.sqrt(acc[0] ** 2 + acc[1] ** 2 + acc[2] ** 2)
            corners.append((acc[0] / ln, acc[1] / ln, acc[2] / ln) if ln > 1e-9 else fn)
        out.append((a, b, c, ua, ub, uc, (corners[0], corners[1], corners[2])))
    return out


def _face_uvs(art, w, h, scale):
    if art:
        return ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
    u, v = w / scale, h / scale
    return ((0.0, 0.0), (u, 0.0), (u, v), (0.0, v))


def _chamfer_box(size, center, uv, scale, art_faces, c):
    """Box with 45-degree bevels on all 12 edges and 8 corners.

    The bevels are just flat strips, but they give metal frames, racks and
    consoles a highlight along every edge instead of the raw CG-box look.  The
    winding of every polygon is fixed afterwards by comparing its normal with
    the direction away from the box centre, so nothing can end up inside-out.
    """
    sx, sy, sz = size
    hx, hy, hz = sx / 2.0, sy / 2.0, sz / 2.0
    ix, iy, iz = hx - c, hy - c, hz - c
    half = (hx, hy, hz)
    inner = (ix, iy, iz)
    cx, cy, cz = center
    strip = max(c / scale, 0.02)

    def V(signs, kind):
        out = []
        for i, ax in enumerate("xyz"):
            s = signs[ax]
            ext = inner[i] if ax == kind else half[i]
            out.append(center[i] + s * ext)
        return tuple(out)

    polys = []
    # 6 inset faces
    for name in "xyz":
        a1, a2 = [ax for ax in "xyz" if ax != name]
        for sgn in (1, -1):
            w, h = {"x": (sy, sz), "y": (sx, sz), "z": (sx, sy)}[name]
            uvq = _face_uvs((sgn > 0 and "+" + name in art_faces) or uv == "art"
                            or ("-" + name in art_faces), w, h, scale)
            pts = [V({name: sgn, a1: b, a2: d}, name)
                   for b, d in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
            polys.append((pts, uvq))
    # 12 bevel strips (edge between axes ai/aj, running along ak)
    for i in range(3):
        for j in range(i + 1, 3):
            ai, aj = "xyz"[i], "xyz"[j]
            ak = [ax for ax in "xyz" if ax not in (ai, aj)][0]
            for si in (1, -1):
                for sj in (1, -1):
                    pts = [V({ai: si, aj: sj, ak: t}, ai) for t in (1, -1)]
                    pts += [V({ai: si, aj: sj, ak: t}, aj) for t in (-1, 1)]
                    polys.append((pts, ((0.0, 0.0), (strip, 0.0),
                                        (strip, strip), (0.0, strip))))
    # 8 corner facets
    for sa in (1, -1):
        for sb in (1, -1):
            for sd in (1, -1):
                base = {"x": sa, "y": sb, "z": sd}
                pts = [V(base, "x"), V(base, "y"), V(base, "z")]
                polys.append((pts, ((0.0, 0.0), (strip, 0.0), (strip, strip))))

    centre = (cx, cy, cz)
    out = []
    for pts, uvs in polys:
        if len(pts) == 4:
            out += _orient_quad(pts, uvs, centre)
        else:
            out += _orient_tri(pts, uvs, centre)
    return out


def _orient_tri(pts, uvs, centre):
    a, b, c = pts
    n = _normal(a, b, c)
    ref = ([(a[i] + b[i] + c[i]) / 3.0 - centre[i] for i in range(3)])[0:3]
    if n[0] * ref[0] + n[1] * ref[1] + n[2] * ref[2] < 0:
        b, c = c, b
        uvs = (uvs[0], uvs[2], uvs[1])
    return tri(a, b, c, uvs)


def _orient_quad(pts, uvs, centre):
    a, b, c, d = pts
    n = _normal(a, b, c)
    ref = [(a[i] + b[i] + c[i] + d[i]) / 4.0 - centre[i] for i in range(3)]
    if n[0] * ref[0] + n[1] * ref[1] + n[2] * ref[2] < 0:
        a, b, c, d = d, c, b, a
        uvs = (uvs[3], uvs[2], uvs[1], uvs[0])
    return quad(a, b, c, d, uvs)


def box(size, center=(0.0, 0.0, 0.0), uv="box", scale=16.0, art_faces=("+x",),
        chamfer=0.0):
    """Axis-aligned box; the faces listed in `art_faces` take the full artwork.

    `chamfer` > 0 replaces the 12 hard edges with 45° bevel strips (and the 8
    corners with small facets), which is what makes metal frames and racks catch
    a highlight instead of reading as raw boxes.  The bevel angle (45°) is above
    the 40° auto-smooth threshold, so the strips stay crisp.
    """
    sx, sy, sz = size
    cx, cy, cz = center
    x0, x1 = cx - sx / 2, cx + sx / 2
    y0, y1 = cy - sy / 2, cy + sy / 2
    z0, z1 = cz - sz / 2, cz + sz / 2

    if chamfer and min(sx, sy, sz) > 2.2 * chamfer:
        return _chamfer_box(size, center, uv, scale, art_faces, chamfer)

    def m(face, w, h):
        return _face_uvs(face in art_faces or uv == "art", w, h, scale)

    tris = []
    tris += quad((x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1), m("+x", sy, sz))
    tris += quad((x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1), m("-x", sy, sz))
    tris += quad((x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1), m("+y", sx, sz))
    tris += quad((x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1), m("-y", sx, sz))
    tris += quad((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), m("+z", sx, sy))
    tris += quad((x1, y0, z0), (x0, y0, z0), (x0, y1, z0), (x1, y1, z0), m("-z", sx, sy))
    return tris


def plate(size, center=(0.0, 0.0, 0.0), scale=16.0):
    """Thin box; the +X face carries the whole artwork."""
    return box(size, center, uv="box", scale=scale, art_faces=("+x",))


def cylinder(radius, height, center=(0.0, 0.0, 0.0), segments=16, scale=16.0,
             caps=True, radius_top=None, art_side=False, art_cap=False):
    """Z-aligned (optionally conical) cylinder."""
    r0 = radius
    r1 = radius if radius_top is None else radius_top
    cx, cy, cz = center
    z0, z1 = cz - height / 2, cz + height / 2
    tris, ring = [], []
    for i in range(segments):
        a = 2 * math.pi * i / segments
        ring.append((math.cos(a), math.sin(a)))
    circ = 2 * math.pi * max(r0, r1)
    for i in range(segments):
        ux, uy = ring[i]
        vx, vy = ring[(i + 1) % segments]
        u0 = (i / segments) if art_side else circ * i / segments / scale
        u1 = ((i + 1) / segments) if art_side else circ * (i + 1) / segments / scale
        v1 = 1.0 if art_side else height / scale
        tris += quad((cx + r0 * ux, cy + r0 * uy, z0), (cx + r0 * vx, cy + r0 * vy, z0),
                     (cx + r1 * vx, cy + r1 * vy, z1), (cx + r1 * ux, cy + r1 * uy, z1),
                     ((u0, 0.0), (u1, 0.0), (u1, v1), (u0, v1)))
    if caps:
        for sign, zz, rr in ((1.0, z1, r1), (-1.0, z0, r0)):
            ctr = (cx, cy, zz)
            for i in range(segments):
                a0 = 2 * math.pi * i / segments
                a1 = 2 * math.pi * (i + 1) / segments
                p0 = (cx + rr * math.cos(a0), cy + rr * math.sin(a0), zz)
                p1 = (cx + rr * math.cos(a1), cy + rr * math.sin(a1), zz)
                uv0 = (0.5 + 0.5 * math.cos(a0), 0.5 + 0.5 * math.sin(a0))
                uv1 = (0.5 + 0.5 * math.cos(a1), 0.5 + 0.5 * math.sin(a1))
                if not art_cap:
                    uv0 = (0.5, 0.5)
                    uv1 = (0.5, 0.5)
                n = (0.0, 0.0, sign)
                if sign > 0:
                    tris.append((ctr, p0, p1, (0.5, 0.5), uv0, uv1, n))
                else:
                    tris.append((ctr, p1, p0, (0.5, 0.5), uv1, uv0, n))
    return tris


def sphere(radius, center=(0.0, 0.0, 0.0), segments=20, rings=10, scale=(1.0, 1.0, 1.0),
           scale_bottom=1.0, uv_scale=1.0):
    """UV sphere; `scale` squashes it, `scale_bottom` is the polar scale at z-min."""
    cx, cy, cz = center
    sx, sy, sz = scale

    def pt(ri, si):
        v = ri / rings
        phi = math.pi * v                       # 0 at +Z
        r = radius * math.sin(phi)
        z = radius * math.cos(phi)
        a = 2 * math.pi * si / segments
        k = 1.0 - (1.0 - scale_bottom) * v
        return (cx + r * k * math.cos(a) * sx, cy + r * k * math.sin(a) * sy, cz + z * sz)

    tris = []
    for ri in range(rings):
        for si in range(segments):
            a = pt(ri, si); b = pt(ri, si + 1); c = pt(ri + 1, si + 1); d = pt(ri + 1, si)
            u0, u1 = si / segments * uv_scale, (si + 1) / segments * uv_scale
            v0, v1 = ri / rings * uv_scale, (ri + 1) / rings * uv_scale
            uvs = ((u0, 1 - v0), (u1, 1 - v0), (u1, 1 - v1), (u0, 1 - v1))
            if ri == 0:                        # top cap: a == b == north pole
                tris += tri(a, c, d, (uvs[0], uvs[2], uvs[3]))
            elif ri == rings - 1:              # bottom cap: c == d == south pole
                tris += tri(a, b, c, (uvs[0], uvs[1], uvs[2]))
            else:
                tris += quad(a, b, c, d, uvs)
    return tris


def lathe(profile, segments=24, center=(0.0, 0.0, 0.0), caps=True, smooth=True):
    """Revolve a (radius, z) profile around Z - turned finials, cast bases, mouldings.

    The profile runs bottom to top; radius 0 collapses the ring into a point, which
    is how a ball finial or a cone tip is closed. Vertex normals come from the
    profile tangent, so turned parts shade smoothly instead of faceted.
    """
    cx, cy, cz = center
    pts = [(float(r), float(z)) for r, z in profile]
    if len(pts) < 2:
        return []
    seg_n = []
    for i in range(len(pts) - 1):
        (r0, z0), (r1, z1) = pts[i], pts[i + 1]
        dr, dz = r1 - r0, z1 - z0
        ln = math.hypot(dr, dz) or 1.0
        seg_n.append((dz / ln, -dr / ln))          # outward in the (r, z) plane

    def vert(i, a):
        r, z = pts[i]
        na = seg_n[min(i, len(seg_n) - 1)] if i == 0 else (
             seg_n[i] if i < len(seg_n) else seg_n[-1])
        if 0 < i < len(seg_n):
            n0, n1 = seg_n[i - 1], seg_n[i]
            n = ((n0[0] + n1[0]) / 2, (n0[1] + n1[1]) / 2)
            ln = math.hypot(*n) or 1.0
            na = (n[0] / ln, n[1] / ln)
        ca, sa = math.cos(a), math.sin(a)
        p = (cx + r * ca, cy + r * sa, cz + z)
        n = (na[0] * ca, na[0] * sa, na[1]) if smooth else None
        return p, n

    tris = []
    for i in range(len(pts) - 1):
        (r0, z0), (r1, z1) = pts[i], pts[i + 1]
        for si in range(segments):
            a0 = 2 * math.pi * si / segments
            a1 = 2 * math.pi * (si + 1) / segments
            p0, n0 = vert(i, a0)
            p1, n1 = vert(i, a1)
            p2, n2 = vert(i + 1, a1)
            p3, n3 = vert(i + 1, a0)
            v0, v1 = z0 / 8.0, z1 / 8.0
            u0, u1 = si / segments, (si + 1) / segments
            uvs = ((u0, v0), (u1, v0), (u1, v1), (u0, v1))
            if r0 < 1e-9 and r1 < 1e-9:
                continue
            if r0 < 1e-9:                          # bottom point -> fan
                tris.append((p0, p2, p3, uvs[0], uvs[2], uvs[3], (n0, n2, n3)))
            elif r1 < 1e-9:                        # top point -> fan
                tris.append((p0, p1, p2, uvs[0], uvs[1], uvs[2], (n0, n1, n2)))
            else:
                tris.append((p0, p1, p2, uvs[0], uvs[1], uvs[2], (n0, n1, n2)))
                tris.append((p0, p2, p3, uvs[0], uvs[2], uvs[3], (n0, n2, n3)))
    if caps:
        for idx, zz in ((0, pts[0][1]), (len(pts) - 1, pts[-1][1])):
            r = pts[idx][0]
            if r < 1e-9 or not (idx == 0 or idx == len(pts) - 1):
                continue
            sign = -1.0 if idx == 0 else 1.0
            ctr = (cx, cy, cz + zz)
            for si in range(segments):
                a0 = 2 * math.pi * si / segments
                a1 = 2 * math.pi * (si + 1) / segments
                q0 = (cx + r * math.cos(a0), cy + r * math.sin(a0), cz + zz)
                q1 = (cx + r * math.cos(a1), cy + r * math.sin(a1), cz + zz)
                uvw = ((0.5, 0.5), (0.5, 0.5), (0.5, 0.5))
                n = (0.0, 0.0, sign)
                if sign > 0:
                    tris.append((ctr, q0, q1, uvw[0], uvw[1], uvw[2], n))
                else:
                    tris.append((ctr, q1, q0, uvw[0], uvw[1], uvw[2], n))
    return tris


def _unit(v):
    ln = math.sqrt(sum(c * c for c in v)) or 1.0
    return [c / ln for c in v]


def _rotate_between(a, b, vec):
    """Повернуть `vec` тем же минимальным поворотом, что переводит a → b.

    Нужен для параллельного переноса кадра при свипе трубы: наивный выбор
    опорной оси «перещёлкивал» кадр на ±90° в точках, где касательная совпадала
    с осью, и на кольцах (люверсы, обручи) появлялся разрыв-«зажим».
    """
    ax = [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
    sina = math.sqrt(sum(c * c for c in ax))
    cosa = sum(a[k] * b[k] for k in range(3))
    if sina < 1e-9:
        return list(vec)
    k = [c / sina for c in ax]
    kv = [k[1] * vec[2] - k[2] * vec[1], k[2] * vec[0] - k[0] * vec[2],
          k[0] * vec[1] - k[1] * vec[0]]
    kd = sum(k[i] * vec[i] for i in range(3))
    return [vec[i] * cosa + kv[i] * sina + k[i] * kd * (1.0 - cosa) for i in range(3)]


def tube(points, radius, segments=8, caps=True, taper=1.0):
    """Round tube swept along a polyline (cables, gooseneck, rim rods).

    Кадр сечения переносится параллельно вдоль пути (см. `_rotate_between`),
    поэтому кольца и дуги смыкаются без разрывов и без скрутки.
    """
    pts = [tuple(p) for p in points]
    tans = []
    for i, p in enumerate(pts):
        if i == 0:
            t = [pts[1][k] - p[k] for k in range(3)]
        elif i == len(pts) - 1:
            t = [p[k] - pts[-2][k] for k in range(3)]
        else:
            t = [pts[i + 1][k] - pts[i - 1][k] for k in range(3)]
        tans.append(_unit(t))
    t0 = tans[0]
    ref = (0.0, 0.0, 1.0) if abs(t0[2]) < 0.92 else (1.0, 0.0, 0.0)
    u = _unit([t0[1] * ref[2] - t0[2] * ref[1], t0[2] * ref[0] - t0[0] * ref[2],
               t0[0] * ref[1] - t0[1] * ref[0]])
    rings = []
    for i, p in enumerate(pts):
        t = tans[i]
        if i:
            u = _rotate_between(tans[i - 1], t, u)
            d = sum(u[k] * t[k] for k in range(3))
            u = _unit([u[k] - t[k] * d for k in range(3)])
        v = [t[1] * u[2] - t[2] * u[1], t[2] * u[0] - t[0] * u[2], t[0] * u[1] - t[1] * u[0]]
        rr = radius * (1.0 + (taper - 1.0) * i / max(1, len(pts) - 1))
        ring = []
        for si in range(segments):
            a = 2 * math.pi * si / segments
            ca, sa = math.cos(a), math.sin(a)
            ring.append((p[0] + rr * (ca * u[0] + sa * v[0]),
                         p[1] + rr * (ca * u[1] + sa * v[1]),
                         p[2] + rr * (ca * u[2] + sa * v[2])))
        rings.append(ring)

    tris = []
    total = 0.0
    for i in range(len(rings) - 1):
        seg = math.dist(pts[i], pts[i + 1])
        for si in range(segments):
            a = rings[i][si]; b = rings[i][(si + 1) % segments]
            c = rings[i + 1][(si + 1) % segments]; d = rings[i + 1][si]
            u0, u1 = si / segments, (si + 1) / segments
            v0, v1 = total, total + seg
            tris += quad(a, b, c, d, ((u0, v0), (u1, v0), (u1, v1), (u0, v1)))
        total += seg
    if caps:
        for ring, flip in ((rings[0], True), (rings[-1], False)):
            cx = sum(p[0] for p in ring) / segments
            cy = sum(p[1] for p in ring) / segments
            cz = sum(p[2] for p in ring) / segments
            for si in range(segments):
                a = ring[si]; b = ring[(si + 1) % segments]
                uvw = ((0.5, 0.5), (0.5, 0.5), (0.5, 0.5))
                if flip:
                    tris += tri((cx, cy, cz), b, a, uvw)
                else:
                    tris += tri((cx, cy, cz), a, b, uvw)
    return tris


def lathe(profile, segments=24, center=(0.0, 0.0, 0.0), scale=1.0, uv_scale=12.0):
    """Revolve a (radius, z) profile around Z — turned poles, bases, mouldings.

    `profile` runs bottom to top; a first/last point with radius 0 closes the
    surface into a point (ball finials, spikes).
    """
    cx, cy, cz = center
    prof = [(float(r) * scale, float(z) * scale) for r, z in profile]
    rings = []
    for (r, z) in prof:
        ring = []
        for si in range(segments):
            a = 2 * math.pi * si / segments
            ring.append((cx + r * math.cos(a), cy + r * math.sin(a), cz + z))
        rings.append(ring)

    # cumulative profile length drives V, circumference drives U
    lens = [0.0]
    for i in range(1, len(prof)):
        dr = prof[i][0] - prof[i - 1][0]
        dz = prof[i][1] - prof[i - 1][1]
        lens.append(lens[-1] + math.hypot(dr, dz))

    tris = []
    for i in range(len(prof) - 1):
        r0, z0 = prof[i]
        r1, z1 = prof[i + 1]
        dr, dz = r1 - r0, z1 - z0
        ln = math.hypot(dr, dz) or 1.0
        nr, nz = dz / ln, -dr / ln             # outward normal in the (r, z) plane
        if r0 == 0.0 and r1 == 0.0:
            continue
        for si in range(segments):
            a0 = 2 * math.pi * si / segments
            a1 = 2 * math.pi * (si + 1) / segments
            p00 = (cx + r0 * math.cos(a0), cy + r0 * math.sin(a0), cz + z0)
            p01 = (cx + r0 * math.cos(a1), cy + r0 * math.sin(a1), cz + z0)
            p11 = (cx + r1 * math.cos(a1), cy + r1 * math.sin(a1), cz + z1)
            p10 = (cx + r1 * math.cos(a0), cy + r1 * math.sin(a0), cz + z1)
            n0 = (nr * math.cos(a0), nr * math.sin(a0), nz)
            n1 = (nr * math.cos(a1), nr * math.sin(a1), nz)
            u0 = 2 * math.pi * r0 * si / segments / uv_scale
            u1 = 2 * math.pi * r1 * si / segments / uv_scale
            u0b = 2 * math.pi * r0 * (si + 1) / segments / uv_scale
            u1b = 2 * math.pi * r1 * (si + 1) / segments / uv_scale
            v0, v1 = lens[i] / uv_scale, lens[i + 1] / uv_scale
            if r0 == 0.0:
                tris.append((p00, p11, p10, (0.0, v0), (u1b, v1), (u1, v1), (n0, n1, n1)))
            elif r1 == 0.0:
                tris.append((p00, p01, p10, (u0, v0), (u0b, v0), (0.0, v1), (n0, n0, n1)))
            else:
                tris.append((p00, p01, p11, (u0, v0), (u0b, v0), (u1b, v1), (n0, n0, n1)))
                tris.append((p00, p11, p10, (u0, v0), (u1b, v1), (u1, v1), (n0, n1, n1)))
    # flat caps when the profile starts/ends with a positive radius
    for idx, flip in ((0, True), (len(prof) - 1, False)):
        r, z = prof[idx]
        if r <= 0.0:
            continue
        ctr = (cx, cy, cz + z)
        n = (0.0, 0.0, -1.0 if flip else 1.0)
        for si in range(segments):
            a0 = 2 * math.pi * si / segments
            a1 = 2 * math.pi * (si + 1) / segments
            p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0), cz + z)
            p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1), cz + z)
            uvw = ((0.5, 0.5), (0.5, 0.5), (0.5, 0.5))
            if flip:
                tris += tri(ctr, p1, p0, uvw)
            else:
                tris += tri(ctr, p0, p1, uvw)
    return tris


def frame(size, bar=2.0, depth=2.0, out=0.0, center=(0.0, 0.0, 0.0), scale=16.0):
    """Rectangular moulding around the +X face of a plate.

    `size` is (thickness X, width Y, height Z) - the same convention as `plate`.
    """
    sx, sy, sz = size
    cx, cy, cz = center
    dx = sx + out
    tris = []
    tris += box((dx, sy + 2 * out, bar), (cx, cy, cz + sz / 2 + bar / 2), scale=scale)
    tris += box((dx, sy + 2 * out, bar), (cx, cy, cz - sz / 2 - bar / 2), scale=scale)
    tris += box((dx, bar, sz), (cx, cy - sy / 2 - bar / 2, cz), scale=scale)
    tris += box((dx, bar, sz), (cx, cy + sy / 2 + bar / 2, cz), scale=scale)
    return tris


def grid_surface(fn, nu, nv):
    """Triangulate a parametric patch; fn(u, v) -> (point, uv)."""
    pts = [[fn(i / nu, j / nv) for j in range(nv + 1)] for i in range(nu + 1)]
    tris = []
    for i in range(nu):
        for j in range(nv):
            a, ua = pts[i][j]
            b, ub = pts[i + 1][j]
            c, uc = pts[i + 1][j + 1]
            d, ud = pts[i][j + 1]
            tris += quad(a, b, c, d, (ua, ub, uc, ud))
    return tris


def grid_surface_smooth(fn, nu, nv):
    """Like grid_surface, but with analytic per-vertex normals (no faceting)."""
    eps = 1e-3
    tris = []
    for i in range(nu):
        for j in range(nv):
            corners = []
            for (u, v) in ((i / nu, j / nv), ((i + 1) / nu, j / nv),
                           ((i + 1) / nu, (j + 1) / nv), (i / nu, (j + 1) / nv)):
                p, uv = fn(u, v)
                u0, u1 = max(0.0, u - eps), min(1.0, u + eps)
                v0, v1 = max(0.0, v - eps), min(1.0, v + eps)
                du = [fn(u1, v)[0][k] - fn(u0, v)[0][k] for k in range(3)]
                dv = [fn(u, v1)[0][k] - fn(u, v0)[0][k] for k in range(3)]
                n = (dv[1] * du[2] - dv[2] * du[1],
                     dv[2] * du[0] - dv[0] * du[2],
                     dv[0] * du[1] - dv[1] * du[0])
                ln = math.sqrt(sum(c * c for c in n)) or 1.0
                corners.append((p, uv, (n[0] / ln, n[1] / ln, n[2] / ln)))
            a, b, c, d = corners
            # winding must agree with the analytic +X normals, otherwise Cycles
            # flips them as backfacing and the cloth renders black
            tris.append((a[0], d[0], c[0], a[1], d[1], c[1], (a[2], d[2], c[2])))
            tris.append((a[0], c[0], b[0], a[1], c[1], b[1], (a[2], c[2], b[2])))
    return tris


def cloth(width, height, origin=(0.0, 0.0, 0.0), folds=2.5, amp=1.5, taper=0.15,
          sag=0.0, nu=24, nv=10, tilt=0.0):
    """Waving cloth hung from `origin` (hoist-top corner), spreading along +Y/Z."""
    ox, oy, oz = origin

    def fn(u, v):
        wave = amp * math.sin(2 * math.pi * folds * u + 0.7) * (taper + (1 - taper) * u)
        wave *= math.sin(math.pi * (0.08 + 0.84 * v))     # pinned along the hoist
        x = ox + wave
        y = oy + width * u
        z = oz - height * v - sag * math.sin(math.pi * u) * 4 * v * (1 - v) - tilt * height * u * 0.0
        return ((x, y, z), (u, 1.0 - v))

    return grid_surface_smooth(fn, nu, nv)


def transform(tris, move=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0)):
    """Rotate (X then Y then Z, degrees) and translate a triangle list."""
    rx, ry, rz = (math.radians(a) for a in rot)
    cx, sx = math.cos(rx), math.sin(rx)
    cy, sy = math.cos(ry), math.sin(ry)
    cz, sz = math.cos(rz), math.sin(rz)

    def rotv(v):
        x, y, z = v
        y, z = y * cx - z * sx, y * sx + z * cx
        x, z = x * cy + z * sy, -x * sy + z * cy
        x, y = x * cz - y * sz, x * sz + y * cz
        return (x, y, z)

    mx, my, mz = move
    out = []
    for a, b, c, ua, ub, uc, n in tris:
        pts = []
        for p in (a, b, c):
            q = rotv(p)
            pts.append((q[0] + mx, q[1] + my, q[2] + mz))
        n2 = tuple(rotv(x) for x in n) if (n and isinstance(n[0], (tuple, list))) else rotv(n)
        out.append((pts[0], pts[1], pts[2], ua, ub, uc, n2))
    return out


SHAPES = {"box": box, "plate": plate, "cylinder": cylinder, "frame": frame,
          "cloth": cloth, "sphere": sphere, "tube": tube, "lathe": lathe}

# --------------------------------------------------------------------------- #
# writers
# --------------------------------------------------------------------------- #


def smd_text(tris, material, bone="root"):
    """SMD text.

    StudioMDL reads a material name *before every triangle* (one name line,
    then three vertex lines).  Writing the name once for the whole block makes
    the compiler treat vertex lines as material names and abort with
    "Too many materials used, max 64".
    """
    lines = ["version 1", "nodes", f'0 "{bone}" -1', "end", "skeleton", "time 0",
             "0 0 0 0 0 0 0", "end", "triangles"]
    for a, b, c, ua, ub, uc, n in tris:
        lines.append(material)
        ns = n if (n and isinstance(n[0], (tuple, list))) else (n, n, n)
        for p, uv, nn in ((a, ua, ns[0]), (b, ub, ns[1]), (c, uc, ns[2])):
            lines.append("0 %.6f %.6f %.6f %.6f %.6f %.6f %.6f %.6f"
                         % (p[0], p[1], p[2], nn[0], nn[1], nn[2], uv[0], uv[1]))
    lines.append("end")
    return "\n".join(lines) + "\n"


def qc_text(name, modelname, parts, cdmaterials, surfaceprop, mass=40,
            solid=True, collision=True, scale=1.0, extra=()):
    out = [f"// {name}: generated by scripts/build_props.py", ""]
    out.append(f'$modelname "{modelname}"')
    out.append(f'$cdmaterials "{cdmaterials}"')
    out.append(f'$surfaceprop "{surfaceprop}"')
    out.append("$staticprop")
    if solid:
        out.append('$contents "solid"')
    if scale != 1.0:
        out.append(f"$scale {scale}")
    out.append("")
    for part_name, smd in parts:
        out.append(f'$body "{part_name}" "{smd}"')
    out.append("")
    out.append('$sequence "idle" "idle.smd" fps 1')
    out.append("")
    for line in extra:
        out.append(line)
    if collision:
        out.append('$collisionmodel "phys.smd"')
        out.append("{")
        out.append(f"    $mass {mass}")
        out.append("    $concave")
        out.append("    $maxconvexpieces 8")
        out.append("    $remove2d")
        out.append("}")
        out.append("")
    return "\n".join(out)


def vmt_text(basetexture, surfaceprop="metal", phong=True, envmap=False, alphatest=False,
             vertexcolor=False, translucent=False, nocull=False, selfillum=False,
             selfillumtint=None, additive=False, halflambert=False, phongexponent=12,
             phongboost=1.3, envmaptint=(0.35, 0.35, 0.35), alpha_mode=None):
    if alpha_mode == "additive":
        additive, nocull = True, True
        alphatest = translucent = False
    elif alpha_mode == "translucent":
        translucent, nocull = True, True
        additive = alphatest = False
    elif alpha_mode == "alphatest":
        alphatest = True
    out = ['"VertexLitGeneric"', "{"]
    out.append(f'\t"$basetexture" "{basetexture}"')
    out.append(f'\t"$surfaceprop" "{surfaceprop}"')
    if phong:
        out.append('\t"$phong" "1"')
        out.append(f'\t"$phongexponent" "{phongexponent}"')
        out.append(f'\t"$phongboost" "{phongboost}"')
        out.append('\t"$phongfresnelranges" "[0.15 0.35 0.8]"')
    if envmap:
        out.append('\t"$envmap" "env_cubemap"')
        out.append('\t"$envmaptint" "[%.2f %.2f %.2f]"' % envmaptint)
    if alphatest:
        out.append('\t"$alphatest" "1"')
    if vertexcolor:
        out.append('\t"$vertexcolor" "1"')
        out.append('\t"$vertexalpha" "1"')
    if translucent:
        out.append('\t"$translucent" "1"')
    if nocull:
        out.append('\t"$nocull" "1"')
    if halflambert:
        out.append('\t"$halflambert" "1"')
    if selfillum:
        out.append('\t"$selfillum" "1"')
        if selfillumtint:
            out.append('\t"$selfillumtint" "[%.2f %.2f %.2f]"' % tuple(selfillumtint))
    if additive:
        out.append('\t"$additive" "1"')
    out.append("}")
    return "\n".join(out) + "\n"


def next_pow2(n):
    p = 1
    while p < n:
        p *= 2
    return p


def image_to_vtf(src, dst, max_size=2048):
    """Convert any PIL-readable image to an uncompressed VTF (no external tools)."""
    from PIL import Image
    from srctools.vtf import VTF, ImageFormats

    img = Image.open(src).convert("RGBA")
    w, h = img.size
    if max(w, h) > max_size:
        s = max_size / max(w, h)
        img = img.resize((max(1, int(w * s)), max(1, int(h * s))), Image.LANCZOS)
        w, h = img.size
    W, H = next_pow2(w), next_pow2(h)
    if (W, H) != (w, h):
        canvas = Image.new("RGBA", (W, H), (0, 0, 0, 255))
        canvas.paste(img, (0, H - h))          # Source textures grow upwards
        img = canvas
    vtf = VTF(W, H, fmt=ImageFormats.BGRA8888, thumb_fmt=ImageFormats.BGRA8888)
    vtf.get().copy_from(img.tobytes("raw", "RGBA"), ImageFormats.RGBA8888)
    try:
        vtf.compute_mipmaps()
    except Exception:
        pass
    with open(dst, "wb") as fh:
        vtf.save(fh)
    img.save(os.path.splitext(dst)[0] + ".png")     # preview copy, same pixels
    return {"width": W, "height": H, "format": "BGRA8888"}


# --------------------------------------------------------------------------- #
# build
# --------------------------------------------------------------------------- #


def build_materials(lib, libdir, art_root, out_root):
    matdir = os.path.join(out_root, "materials", "models", "gr", "props", libdir)
    os.makedirs(matdir, exist_ok=True)
    info = {}
    for name, spec in lib.items():
        art = spec.get("art")
        path = art
        if art and not os.path.isabs(path):
            path = os.path.join(art_root, art)
        vtf = None
        if path and os.path.exists(path):
            vtf = image_to_vtf(path, os.path.join(matdir, f"{name}.vtf"),
                               max_size=spec.get("max_size", 2048))
        else:
            print(f"[warn] material {name}: art {art!r} missing, VMT only", file=sys.stderr)
        with open(os.path.join(matdir, f"{name}.vmt"), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(vmt_text(f"models/gr/props/{libdir}/{name}",
                              spec.get("surfaceprop", "metal"),
                              phong=spec.get("phong", True),
                              envmap=spec.get("envmap", False),
                              alphatest=spec.get("alphatest", False),
                              translucent=spec.get("translucent", False),
                              nocull=spec.get("nocull", False),
                              selfillum=spec.get("selfillum", False),
                              selfillumtint=spec.get("selfillumtint"),
                              additive=spec.get("additive", False),
                              halflambert=spec.get("halflambert", False),
                              alpha_mode=spec.get("alpha_mode"),
                              phongexponent=spec.get("phongexponent", 12),
                              phongboost=spec.get("phongboost", 1.3),
                              envmaptint=spec.get("envmaptint", (0.35, 0.35, 0.35))))
        info[name] = {"vmt": f"materials/models/gr/props/{libdir}/{name}.vmt",
                      "vtf": vtf, "surfaceprop": spec.get("surfaceprop", "metal")}
    return matdir, info


ROUND_KINDS = {"cylinder", "sphere", "lathe", "tube", "cloth"}


def build_prop(spec, out_root, cdmaterials):
    """Build a prop, plus one model per entry of its `tilt_variants` list.

    Returns a list of info dicts (one per emitted model)."""
    base = spec["name"]
    axis = spec.get("tilt_axis", "y")
    variants = [{"suffix": "", "deg": 0.0, "axis": axis}]
    for var in spec.get("tilt_variants", []):
        deg = float(var["deg"])
        variants.append({"suffix": var.get("suffix", "_%d" % int(deg)),
                         "deg": deg, "axis": var.get("axis", axis)})
    return [_build_model(spec, out_root, cdmaterials, name=base + var["suffix"],
                         tilt_deg=var["deg"], tilt_axis=var["axis"])
            for var in variants]


def _build_model(spec, out_root, cdmaterials, name, tilt_deg=0.0, tilt_axis="y"):
    modelsrc = os.path.join(out_root, "modelsrc", "gr", "props", name)
    os.makedirs(modelsrc, exist_ok=True)

    groups = {}                 # material -> triangles
    for part in spec.get("parts", []):
        kind = part.get("type", "box")
        if kind not in SHAPES:
            raise SystemExit(f"unknown part type {kind!r} in {name}")
        mat = part.get("mat") or spec.get("mat") or "gr_steel"
        kwargs = {k: v for k, v in part.items()
                  if k not in ("type", "mat", "role", "move", "rot",
                               "smooth", "smooth_angle", "tilt")}
        kwargs.setdefault("center", (0.0, 0.0, 0.0))
        if kind in ("cloth", "tube"):
            kwargs.pop("center", None)
        rot = part.get("rot") or (0.0, 0.0, 0.0)
        move = part.get("move") or (0.0, 0.0, 0.0)
        if any(abs(a) > 1e-9 for a in rot):
            # rotate the primitive about its own origin, then place it
            if kind not in ("cloth", "tube"):
                kwargs["center"] = (0.0, 0.0, 0.0)
            base = part.get("center") or (0.0, 0.0, 0.0)
            move = tuple(base[i] + move[i] for i in range(3))
            tris = transform(SHAPES[kind](**kwargs), move, rot)
        else:
            tris = SHAPES[kind](**kwargs)
            if any(abs(a) > 1e-9 for a in move):
                tris = transform(tris, move, (0.0, 0.0, 0.0))
        if tilt_deg and part.get("tilt"):
            px, py, pz = spec.get("tilt_pivot", (0.0, 0.0, 0.0))
            r3 = {"x": (tilt_deg, 0.0, 0.0), "y": (0.0, tilt_deg, 0.0),
                  "z": (0.0, 0.0, tilt_deg)}[tilt_axis]
            tris = transform(tris, (-px, -py, -pz))          # pivot -> origin
            tris = transform(tris, (0.0, 0.0, 0.0), r3)       # rotate
            tris = transform(tris, (px, py, pz))              # origin -> pivot
        if part.get("smooth", kind in ROUND_KINDS):
            tris = smooth_normals(tris, float(part.get("smooth_angle", 40.0)))
        groups.setdefault(mat, []).extend(tris)

    if spec.get("ground", True):
        zmin = min(p[2] for tris in groups.values() for tri in tris for p in tri[:3])
        if abs(zmin) > 1e-6:
            for mat, tris in groups.items():
                groups[mat] = [((a[0], a[1], a[2] - zmin), (b[0], b[1], b[2] - zmin),
                                (c[0], c[1], c[2] - zmin), ua, ub, uc, n)
                               for a, b, c, ua, ub, uc, n in tris]

    parts, written = [], []
    for mat, tris in groups.items():
        if not tris:
            continue
        fname = f"{name}_{mat.replace('gr_', '')}.smd"
        with open(os.path.join(modelsrc, fname), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(smd_text(tris, mat))
        parts.append((mat, fname))
        written.append({"material": mat, "smd": fname, "triangles": len(tris)})

    allp = [p for tris in groups.values() for tri in tris for p in tri[:3]]
    lo = [min(p[i] for p in allp) for i in range(3)]
    hi = [max(p[i] for p in allp) for i in range(3)]
    centre = [(lo[i] + hi[i]) / 2 for i in range(3)]
    size = [hi[i] - lo[i] for i in range(3)]
    with open(os.path.join(modelsrc, "phys.smd"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(smd_text(box(size, centre, art_faces=()), f"{name}_phys"))
    with open(os.path.join(modelsrc, "idle.smd"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(smd_text([], f"{name}_idle"))

    modelname = spec.get("modelname") or f"gr/props/{name}/{name}.mdl"
    qc = qc_text(name, modelname, parts, cdmaterials, spec.get("surfaceprop", "metal"),
                 mass=spec.get("mass", 40), solid=spec.get("solid", True),
                 collision=spec.get("collision", True), scale=spec.get("scale", 1.0),
                 extra=spec.get("qc_extra", ()))
    qc_path = os.path.join(modelsrc, f"{name}.qc")
    with open(qc_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(qc)

    return {
        "name": name, "qc": qc_path, "modelname": modelname, "parts": written,
        "bbox_units": [round(size[0], 2), round(size[1], 2), round(size[2], 2)],
        "bbox_cm": [round(size[0] * 2.54, 1), round(size[1] * 2.54, 1),
                    round(size[2] * 2.54, 1)],
        "triangles": sum(w["triangles"] for w in written),
    }


def main(argv=None):
    ap = argparse.ArgumentParser(description="Build static Source props from a JSON spec")
    ap.add_argument("--spec", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--report")
    ap.add_argument("--skip-materials", action="store_true")
    args = ap.parse_args(argv)

    with open(args.spec, encoding="utf-8") as fh:
        spec = json.load(fh)
    spec_dir = os.path.dirname(os.path.abspath(args.spec))
    art_root = spec.get("art_root", ".")
    if not os.path.isabs(art_root):
        art_root = os.path.join(spec_dir, art_root)
    pack = spec.get("pack", "props")
    libdir = spec.get("material_dir", "congress")
    cdmaterials = f"models/gr/props/{libdir}/"
    out_root = os.path.join(args.out, pack)
    os.makedirs(out_root, exist_ok=True)

    report = {"pack": pack, "props": [], "materials": {}, "compiled": False}
    lib = spec.get("materials", {})
    if not lib and spec.get("materials_file"):
        mf = spec["materials_file"]
        if not os.path.isabs(mf):
            mf = os.path.join(spec_dir, mf)
        with open(mf, encoding="utf-8") as fh:
            lib = json.load(fh)
    if lib and not args.skip_materials:
        _, report["materials"] = build_materials(lib, libdir, art_root, out_root)
        print(f"[materials] {len(report['materials'])} vmt/vtf in {libdir}/")
    for prop in spec["props"]:
        for info in build_prop(prop, out_root, cdmaterials):
            report["props"].append(info)
            print(f"[prop] {info['name']}: {len(info['parts'])} smd, "
                  f"{info['triangles']} tris, bbox {info['bbox_units']} in")

    blob = json.dumps(report, indent=2, ensure_ascii=False)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            fh.write(blob + "\n")
    print(json.dumps({"pack": pack, "props": len(report["props"]),
                      "materials": len(report["materials"])}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
