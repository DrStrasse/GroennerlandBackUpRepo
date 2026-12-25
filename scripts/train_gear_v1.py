#!/usr/bin/env python3
"""Тренировка: отдельные (вне моделей) наколенник, налокотник, кобура и поясной ремень.

Строятся процедурно из замкнутых поверхностей: ремень = замкнутая лента по обхвату тела,
наколенник/налокотник = чашка-купол с подложкой и двумя опоясывающими стропами,
кобура = корпус с клапаном и двумя петлями на ремень.
Каждый компонент проверяется: замкнутость (каждое ребро ровно 2 раза), положительный объём
(нормали наружу), отсутствие вырожденных треугольников.

  python scripts/train_gear_v1.py --body compile/v16/modelsrc/humans/male_04/army/field/body.smd \
         --out training_v1 [--render training_v1/previews]
"""
import argparse, json, math, os, sys
import numpy as np

CM = 1.905          # 1 unit = 1.905 cm (Source)
TAU = 2 * math.pi


# ------------------------------------------------------------------ SMD io
def read_smd(path):
    """Устойчивый парсер SMD: пропускает материалы/пустые строки, читает по 3 вершины на треугольник."""
    L = open(path, errors="replace").read().split("\n")
    i = L.index("nodes") + 1
    nodes = []
    while L[i].strip() != "end":
        a, rest = L[i].split(None, 1)
        nodes.append((rest.split('"')[1], int(rest.split('"')[2])))
        i += 1
    pos, w = [], []
    start = next(k for k, s in enumerate(L) if s.strip() == "triangles") + 1
    k = start
    while k < len(L):
        t = L[k].split()
        if t and t[0].lstrip("-").isdigit() and len(t) >= 9:
            for j in (0, 1, 2):
                v = L[k + j].split()
                pos.append([float(x) for x in v[1:4]])
                ws = {}
                if len(v) > 9:
                    for q in range(int(v[9])):
                        ws[nodes[int(v[10 + 2 * q])][0]] = float(v[11 + 2 * q])
                w.append(ws)
            k += 3
        else:
            k += 1
    return np.array(pos, float), w, nodes


def write_smd(path, verts, faces, mats, nodes, weights=None, uvs=None):
    """verts (n,3), faces (m,3), mats per face, nodes [(name,parent)]"""
    names = {n: i for i, (n, _) in enumerate(nodes)}
    lines = ["version 1", "nodes"] + ['%d "%s" %d' % (i, n, p) for i, (n, p) in enumerate(nodes)] + ["end",
             "skeleton", "time 0"] + ['%d %.6f %.6f %.6f 0 0 0' % (i, 0, 0, 0) for i in range(len(nodes))] + ["end",
             "triangles"]
    dflt = nodes[0][0]
    for f, m in zip(faces, mats):
        lines.append(m)
        for k in f:
            p = verts[k]
            n = _vnorm(verts, faces, k)
            uv = uvs[k] if uvs is not None else (0.0, 0.0)
            ww = (weights or {}).get(k, {dflt: 1.0})
            ws = sorted(((b, x) for b, x in ww.items() if b in names), key=lambda t: -t[1])[:3]
            if not ws:
                ws = [(dflt, 1.0)]
            tot = sum(x for _, x in ws)
            lines.append(" ".join(["0"] + ["%.6f" % c for c in p] + ["%.6f" % c for c in n]
                                  + ["%.6f" % uv[0], "%.6f" % uv[1]] + [str(len(ws))]
                                  + sum(([str(names[b]), "%.6f" % (x / tot)] for b, x in ws), [])))
    lines.append("end")
    os.makedirs(os.path.dirname(path) or ".", exist_ok=True)
    open(path, "w").write("\n".join(lines))


def _vnorm(verts, faces, k):
    acc = np.zeros(3)
    for f in faces:
        if k in f:
            a, b, c = verts[f[0]], verts[f[1]], verts[f[2]]
            acc += np.cross(b - a, c - a)
    n = np.linalg.norm(acc)
    return acc / n if n > 1e-12 else np.array([0, 0, 1.0])


# ------------------------------------------------------------- primitives
def frame(tangent, up):
    t = tangent / np.linalg.norm(tangent)
    u = up - t * float(up @ t)
    if np.linalg.norm(u) < 1e-9:
        u = np.array([1.0, 0, 0]) - t * t[0]
    u /= np.linalg.norm(u)
    return t, u, np.cross(t, u)


def tube(path, section, closed=True, up=np.array([0, 0, 1.0]), scale=None):
    """path: (N,3) centre line; section: (K,2) points in (u,v) plane -> замкнутая лента/стропа."""
    N, K = len(path), len(section)
    verts, faces = [], []
    for i in range(N):
        t, u, v = frame(path[(i + 1) % N] - path[i - 1], up)
        s = scale[i] if scale is not None else 1.0
        for (a, b) in section:
            verts.append(path[i] + u * a * s + v * b * s)
    rings = N if closed else N - 1
    for i in range(rings):
        j = (i + 1) % N
        for k in range(K):
            k2 = (k + 1) % K
            faces.append([i * K + k, j * K + k, j * K + k2])
            faces.append([i * K + k, j * K + k2, i * K + k2])
    return np.array(verts), faces


def rounded_section(w, h, r, n=3):
    """сечение стропы: скруглённый прямоугольник (w по радиусу, h по высоте), CCW."""
    pts = []
    for cx, cy, a0 in ((w / 2 - r, h / 2 - r, 0), (-w / 2 + r, h / 2 - r, 90),
                       (-w / 2 + r, -h / 2 + r, 180), (w / 2 - r, -h / 2 + r, 270)):
        for k in range(n + 1):
            a = math.radians(a0 + 90 * k / n)
            pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def dome(center, axis, R, H, thick, nu=20, nv=10, anno=(1.0, 0.0, 0.0)):
    """Чашка: внешняя сфера-сегмент + внутренняя + кромка. Замкнутая, нормали наружу."""
    axis = np.array(axis, float); axis /= np.linalg.norm(axis)
    e1 = np.array(anno, float); e1 -= axis * (e1 @ axis)
    if np.linalg.norm(e1) < 1e-8:
        e1 = np.array([0, 1.0, 0]) - axis * axis[1]
    e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    alpha = math.atan2(R, H)          # угол кромки
    verts, faces = [], []

    def P(a, th, rad, off):
        return center + axis * (H * math.cos(a) + off) + (e1 * math.cos(th) + e2 * math.sin(th)) * (rad * math.sin(a))

    # внешняя поверхность (полюс + кольца)
    outer0 = len(verts); verts.append(P(0, 0, R, 0))
    for i in range(1, nv + 1):
        a = alpha * i / nv
        for j in range(nu):
            verts.append(P(a, TAU * j / nu, R, 0))
    o_ring = lambda i, j: outer0 + 1 + (i - 1) * nu + (j % nu)
    for j in range(nu):
        faces.append([outer0, o_ring(1, j), o_ring(1, j + 1)])
    for i in range(1, nv):
        for j in range(nu):
            faces.append([o_ring(i, j), o_ring(i + 1, j), o_ring(i + 1, j + 1)])
            faces.append([o_ring(i, j), o_ring(i + 1, j + 1), o_ring(i, j + 1)])
    # внутренняя поверхность (та же геометрия, сдвиг внутрь, обратный обход)
    inner0 = len(verts); verts.append(P(0, 0, R, -thick))
    for i in range(1, nv + 1):
        a = alpha * i / nv
        for j in range(nu):
            verts.append(P(a, TAU * j / nu, R, -thick))
    i_ring = lambda i, j: inner0 + 1 + (i - 1) * nu + (j % nu)
    for j in range(nu):
        faces.append([inner0, i_ring(1, j + 1), i_ring(1, j)])
    for i in range(1, nv):
        for j in range(nu):
            faces.append([i_ring(i, j), i_ring(i + 1, j + 1), i_ring(i + 1, j)])
            faces.append([i_ring(i, j), i_ring(i, j + 1), i_ring(i + 1, j + 1)])
    # кромка
    for j in range(nu):
        faces.append([o_ring(nv, j), i_ring(nv, j), i_ring(nv, j + 1)])
        faces.append([o_ring(nv, j), i_ring(nv, j + 1), o_ring(nv, j + 1)])
    return np.array(verts), faces


def superellipsoid(center, size, e=0.35, nu=24, nv=16, rot=None):
    """Скруглённый «короб»: кольца без полюсных дублей + две вершины-полюса (замкнуто, без вырожденных)."""
    cx = np.array(center, float); s = np.array(size, float) / 2
    verts, faces = [], []

    def f(a, e):
        return math.copysign(abs(a) ** e, a)

    def pt(v, u):
        p = np.array([f(math.cos(v), e) * f(math.cos(u), e),
                      f(math.cos(v), e) * f(math.sin(u), e),
                      f(math.sin(v), e)])
        if rot is not None:
            p = rot @ p
        return cx + p * s

    for i in range(1, nv):
        v = -math.pi / 2 + math.pi * i / nv
        for j in range(nu):
            verts.append(pt(v, TAU * j / nu))
    south = len(verts); verts.append(pt(-math.pi / 2, 0.0))
    north = len(verts); verts.append(pt(math.pi / 2, 0.0))
    R = lambda i, j: (i - 1) * nu + (j % nu)
    for j in range(nu):
        faces.append([south, R(1, j + 1), R(1, j)])
        faces.append([north, R(nv - 1, j), R(nv - 1, j + 1)])
    for i in range(1, nv - 1):
        for j in range(nu):
            faces.append([R(i, j), R(i + 1, j), R(i + 1, j + 1)])
            faces.append([R(i, j), R(i + 1, j + 1), R(i, j + 1)])
    return orient(np.array(verts), faces)


def volume(v, f):
    vol = 0.0
    for t in f:
        a, b, c = v[t[0]], v[t[1]], v[t[2]]
        vol += float(a @ np.cross(b, c)) / 6.0
    return vol


def orient(v, f):
    """Гарантирует нормали наружу (положительный объём)."""
    if volume(v, f) < 0:
        f = [[t[0], t[2], t[1]] for t in f]
    return v, f


def arc_tube(path, section, up=np.array([0, 0, 1.0])):
    """Лента по незамкнутой дуге с торцевыми крышками — замкнутая поверхность."""
    N, K = len(path), len(section)
    verts, faces = [], []
    for i in range(N):
        t = path[min(i + 1, N - 1)] - path[max(i - 1, 0)]
        _, u, v = frame(t, up)
        for (a, b) in section:
            verts.append(path[i] + u * a + v * b)
    for i in range(N - 1):
        for k in range(K):
            k2 = (k + 1) % K
            faces.append([i * K + k, (i + 1) * K + k, (i + 1) * K + k2])
            faces.append([i * K + k, (i + 1) * K + k2, i * K + k2])
    c0 = len(verts); verts.append(np.mean(verts[:K], axis=0))
    c1 = len(verts); verts.append(np.mean(verts[-K:], axis=0))
    for k in range(K):
        k2 = (k + 1) % K
        faces.append([c0, k2, k])
        faces.append([c1, (N - 1) * K + k, (N - 1) * K + k2])
    return orient(np.array(verts), faces)


def merge(parts):
    V, F, off = [], [], 0
    for v, f in parts:
        v, f = orient(v, f)
        V.append(v)
        F += [[i + off for i in t] for t in f]
        off += len(v)
    return np.vstack(V), F


# ---------------------------------------------------------------- quality
def check(verts, faces):
    import collections
    ec = collections.Counter()
    for t in faces:
        for a, b in ((t[0], t[1]), (t[1], t[2]), (t[2], t[0])):
            ec[(min(a, b), max(a, b))] += 1
    bad = [e for e, c in ec.items() if c != 2]
    vol = 0.0
    area_bad = 0
    v = verts
    for t in faces:
        a, b, c = v[t[0]], v[t[1]], v[t[2]]
        vol += float(a @ np.cross(b, c)) / 6.0
        if np.linalg.norm(np.cross(b - a, c - a)) < 1e-10:
            area_bad += 1
    return {"tris": len(faces), "verts": len(verts), "non_manifold_edges": len(bad),
            "degenerate_tris": area_bad, "volume_cm3": round(vol * CM ** 3, 1),
            "normals_outward": vol > 0}


# ---------------------------------------------------------------- fitting
def bone_cloud(verts, weights, name):
    return np.array([p for p, w in zip(verts, weights) if name in w and w[name] > 0.25])


def waist_profile(body_verts, z, nb=96, pct=88, half=3.0):
    band = body_verts[np.abs(body_verts[:, 2] - z) < half / CM]
    band = band[np.abs(band[:, 0]) < 11.0]
    cx, cy = np.median(band[:, 0]), np.median(band[:, 1])
    th = np.arctan2(band[:, 1] - cy, band[:, 0] - cx)
    r = np.hypot(band[:, 0] - cx, band[:, 1] - cy)
    b = ((th + np.pi) / TAU * nb).astype(int) % nb
    prof = np.array([np.percentile(r[b == k], pct) if (b == k).any() else np.nan for k in range(nb)])
    idx = np.arange(nb); have = ~np.isnan(prof)
    prof = np.interp(idx, idx[have], prof[have], period=nb)
    pad = 6
    prof = np.convolve(np.r_[prof[-pad:], prof, prof[:pad]], np.ones(2 * pad + 1) / (2 * pad + 1), "same")[pad:-pad]
    return cx, cy, prof


def limb_profile(pts, axis, nb=64, pct=90):
    """сечение конечности вокруг оси: (центр, радиусы по углам)"""
    axis = axis / np.linalg.norm(axis)
    c = pts.mean(0)
    e1 = np.array([1.0, 0, 0]); e1 -= axis * (e1 @ axis); e1 /= np.linalg.norm(e1)
    e2 = np.cross(axis, e1)
    d = pts - c
    th = np.arctan2(d @ e2, d @ e1)
    r = np.linalg.norm(d, axis=1)
    b = ((th + np.pi) / TAU * nb).astype(int) % nb
    prof = np.array([np.percentile(r[b == k], pct) if (b == k).any() else np.nan for k in range(nb)])
    idx = np.arange(nb); have = ~np.isnan(prof)
    prof = np.interp(idx, idx[have], prof[have], period=nb)
    pad = 5
    prof = np.convolve(np.r_[prof[-pad:], prof, prof[:pad]], np.ones(2 * pad + 1) / (2 * pad + 1), "same")[pad:-pad]
    return c, e1, e2, prof


# ---------------------------------------------------------------- assets
def make_belt(prof_fun, zline, cx, cy, gap_cm=0.90, height_cm=5.0, thick_cm=1.1, n=192):
    """Ремень: замкнутая лента по обхвату; пряжка и два шлёвки сверху."""
    ang = TAU * np.arange(n) / n
    r = prof_fun(ang) + gap_cm / CM
    path = np.stack([cx + np.cos(ang) * r, cy + np.sin(ang) * r, np.full(n, zline)], 1)
    sec = rounded_section(height_cm / CM, thick_cm / CM, 0.18 / CM, n=3)
    belt = tube(path, sec, up=np.array([0, 0, 1.0]))
    parts = [belt]
    # пряжка: спереди (угол 0), плоская пластина на внешней стороне ремня
    i0 = 0
    front = path[i0]; out = np.array([np.cos(ang[i0]), np.sin(ang[i0]), 0.0])
    rot = np.stack([out, np.cross([0, 0, 1.0], out), [0, 0, 1.0]], 1)
    parts.append(superellipsoid(front + out * (thick_cm / 2 + 0.35) / CM, (1.2 / CM, 4.6 / CM, 4.4 / CM),
                                e=0.35, nu=28, nv=16, rot=rot))
    # две шлёвки по бокам от пряжки
    for a in (28, -28):
        j = int((a % 360) / 360 * n)
        p = path[j]; o = np.array([np.cos(ang[j]), np.sin(ang[j]), 0.0])
        rot2 = np.stack([o, np.cross([0, 0, 1.0], o), [0, 0, 1.0]], 1)
        parts.append(superellipsoid(p + o * (thick_cm / 2 + 0.10) / CM, (0.7 / CM, 1.4 / CM, height_cm / CM + 0.6 / CM),
                                    e=0.3, nu=20, nv=12, rot=rot2))
    return merge(parts), {"belt_length_cm": round(float(2 * np.pi * r.mean() * CM), 1),
                          "girth_cm": round(float(2 * np.pi * r.mean() * CM - 2 * np.pi * gap_cm), 1),
                          "gap_cm": gap_cm, "height_cm": height_cm, "thick_cm": thick_cm}


def make_pad(knee_pts, side_sign, forward, joint_z, name, R_cm=5.2, H_cm=3.4, w_cm=7.0, strap_z=(3.4, -3.4),
             strap_w_cm=3.0, gap_cm=0.35):
    """Наколенник/налокотник: чашка + подложка + две опоясывающие стропы."""
    axis = np.array([0, 0, 1.0])                      # ось конечности (вертикально)
    c, e1, e2, prof = limb_profile(knee_pts, axis)
    fwd = np.array(forward, float); fwd -= axis * (fwd @ axis); fwd /= np.linalg.norm(fwd)
    # радиус по направлению fwd
    th = math.atan2(fwd @ e2, fwd @ e1)
    k = int(((th + np.pi) / TAU) * len(prof)) % len(prof)
    r_front = prof[k] + gap_cm / CM
    centre = c + fwd * r_front - axis * 0  # точка на поверхности
    centre = np.array([centre[0], centre[1], joint_z])
    parts = []
    parts.append(dome(centre, fwd, R_cm / CM, H_cm / CM, 0.45 / CM, nu=24, nv=10, anno=np.array([0, 0, 1.0])))
    # подложка под чашкой (мягкая прокладка)
    parts.append(superellipsoid(centre - fwd * 0.30 / CM, (0.6 / CM, w_cm / CM, 3.0 / CM),
                                e=0.3, nu=24, nv=14,
                                rot=np.stack([fwd, np.cross(axis, fwd), axis], 1)))
    # две стропы вокруг конечности
    for dz in strap_z:
        zz = joint_z + dz / CM
        ang = TAU * np.arange(96) / 96
        rr = np.interp(ang, np.linspace(-np.pi, np.pi, len(prof), endpoint=False), prof, period=TAU) \
            if False else prof[(((ang + np.pi) / TAU) * len(prof)).astype(int) % len(prof)] + gap_cm / CM
        path = np.stack([c[0] + np.cos(ang) * rr, c[1] + np.sin(ang) * rr, np.full(len(ang), zz)], 1)
        parts.append(tube(path, rounded_section(strap_w_cm / CM, 0.5 / CM, 0.15 / CM, n=2),
                          up=np.array([0, 0, 1.0])))
    return merge(parts), {"cup_R_cm": R_cm, "cup_H_cm": H_cm, "gap_cm": gap_cm,
                          "limb_r_front_cm": round(float(r_front * CM), 2),
                          "straps": [round(joint_z * CM + dz, 1) for dz in strap_z]}


def make_holster(belt_r_fun, cx, cy, zline, angle_deg, belt_thick_cm, drop_cm=15.0):
    """Кобура: корпус + клапан + две петли на ремень + страховочная стропа."""
    a = math.radians(angle_deg)
    out = np.array([math.cos(a), math.sin(a), 0.0])
    r = belt_r_fun(np.array([a]))[0] + belt_thick_cm / CM
    base = np.array([cx, cy, zline]) + out * r
    up = np.array([0, 0, 1.0]); side = np.cross(up, out)
    rot = np.stack([out, side, up], 1)
    parts = []
    # корпус, свисает вдоль бедра
    parts.append(superellipsoid(base - up * (drop_cm / 2 - 1.0) / CM + out * 0.8 / CM,
                                (3.4 / CM, 4.6 / CM, drop_cm / CM), e=0.55, nu=28, nv=20, rot=rot))
    # клапан
    parts.append(superellipsoid(base + up * 1.4 / CM + out * 1.6 / CM,
                                (1.3 / CM, 4.9 / CM, 4.6 / CM), e=0.35, nu=24, nv=14, rot=rot))
    # две петли, охватывающие ремень в месте кобуры (дуга с торцевыми крышками)
    for dz in (1.2, -1.6):
        zz = zline + dz / CM
        span = np.radians(np.linspace(-46, 46, 25)) + a
        rr = belt_r_fun(span) + 0.06 / CM
        path = np.stack([cx + np.cos(span) * rr, cy + np.sin(span) * rr, np.full(len(span), zz)], 1)
        parts.append(arc_tube(path, rounded_section(2.2 / CM, 0.5 / CM, 0.12 / CM, n=2), up=up))
    # страховочная стропа через клапан
    parts.append(superellipsoid(base + up * 1.2 / CM + out * 2.3 / CM, (0.5 / CM, 1.6 / CM, 2.2 / CM),
                                e=0.3, nu=16, nv=10, rot=rot))
    return merge(parts), {"angle_deg": angle_deg, "drop_cm": drop_cm,
                          "belt_r_cm": round(float(r * CM), 2)}


# ------------------------------------------------------------- манекен
def mannequin():
    """Простой манекен для примерки: таз + торс + две ноги + две руки (всё замкнутое)."""
    parts = []
    # торс: суперэллипсоид, слегка суженный к поясу
    zs = np.linspace(70 / CM, 118 / CM, 26)
    rings = []
    NU = 40
    for z in zs:
        t = (z * CM - 70) / 48.0                     # 0..1
        a = (13.5 - 3.0 * math.sin(math.pi * t)) / CM   # полуглубина (вперёд-назад, ось Y)
        b = (18.0 - 3.5 * math.sin(math.pi * t)) / CM   # полуширина (влево-вправо, ось X)
        r = [(math.cos(TAU * j / NU) * b, math.sin(TAU * j / NU) * a) for j in range(NU)]
        rings.append(np.array([[p[0], p[1], z] for p in r]))   # X=ширина, Y=глубина
    V, F = [], []
    for i, ring in enumerate(rings):
        V.extend(ring)
    for i in range(len(rings) - 1):
        for j in range(NU):
            a = i * NU + j; b = i * NU + (j + 1) % NU
            c = (i + 1) * NU + (j + 1) % NU; d = (i + 1) * NU + j
            F.append([a, b, c]); F.append([a, c, d])
    # крышки
    top = len(V); V.append([0, 0, rings[-1][0, 2]])
    bot = len(V); V.append([0, 0, rings[0][0, 2]])
    for j in range(NU):
        F.append([top, (len(rings) - 1) * NU + (j + 1) % NU, (len(rings) - 1) * NU + j])
        F.append([bot, j, (j + 1) % NU])
    parts.append((np.array(V, float), F))
    # ноги и руки: конусы
    def cone(p0, p1, r0, r1, nu=24):
        p0, p1 = np.array(p0, float), np.array(p1, float)
        ax = p1 - p0; L = np.linalg.norm(ax); ax /= L
        e1 = np.array([1.0, 0, 0]); e1 -= ax * (e1 @ ax)
        if np.linalg.norm(e1) < 1e-6:
            e1 = np.array([0, 1.0, 0]) - ax * ax[1]
        e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
        V, F = [], []
        for i, (p, r) in enumerate(((p0, r0), (p1, r1))):
            for j in range(nu):
                th = TAU * j / nu
                V.append(p + (e1 * math.cos(th) + e2 * math.sin(th)) * r)
        c0 = len(V); V.append(list(p0)); c1 = len(V); V.append(list(p1))
        for j in range(nu):
            a = j; b = (j + 1) % nu; c = nu + (j + 1) % nu; d = nu + j
            F.append([a, b, c]); F.append([a, c, d])
            F.append([c0, b, a]); F.append([c1, d, c])
        return np.array(V), F
    for sgn in (+1, -1):     # ноги
        parts.append(cone((0, sgn * 8.2 / CM, 74 / CM), (0, sgn * 9.0 / CM, 4 / CM), 8.6 / CM, 6.4 / CM))
    for sgn in (+1, -1):     # руки
        parts.append(cone((0, sgn * 17.0 / CM, 110 / CM), (0.5 / CM, sgn * 30.0 / CM, 76 / CM), 5.2 / CM, 4.0 / CM))
    return merge(parts)


def torso_profile_fun(zline):
    """профиль обхвата торса манекена на высоте z (аналитически, с учётом сужения)."""
    t = (zline * CM - 70) / 48.0
    a = (13.5 - 3.0 * math.sin(math.pi * t)) / CM     # глубина (ось Y)
    b = (18.0 - 3.5 * math.sin(math.pi * t)) / CM     # ширина (ось X)
    def f(ang):
        ang = np.asarray(ang, float)
        return 1.0 / np.sqrt((np.cos(ang) / b) ** 2 + (np.sin(ang) / a) ** 2)
    return f, a, b


# --------------------------------------------------- примерка на манекен
def pad_on_cylinder(cx, cy, z, rad_cm, toward, cup_R=5.2, cup_H=3.4, thick=0.45,
                    straps=(-4.0, 4.0), strap_w=3.0, gap=0.35, width_cm=7.0):
    """Чашка на цилиндрической конечности + две опоясывающие стропы (аналитически)."""
    tw = np.array(toward, float); tw /= np.linalg.norm(tw)
    centre = np.array([cx, cy, z]) + tw * (rad_cm + gap) / CM
    up = np.array([0, 0, 1.0])
    parts = [dome(centre, tw, cup_R / CM, cup_H / CM, thick / CM, nu=28, nv=12, anno=up)]
    parts.append(superellipsoid(centre - tw * 0.25 / CM, (0.7 / CM, width_cm / CM, 2.9 / CM),
                                e=0.3, nu=26, nv=14, rot=np.stack([tw, np.cross(up, tw), up], 1)))
    for dz in straps:
        ang = TAU * np.arange(96) / 96
        rr = np.full(len(ang), (rad_cm + gap) / CM)
        path = np.stack([cx + np.cos(ang) * rr, cy + np.sin(ang) * rr,
                         np.full(len(ang), z + dz / CM)], 1)
        parts.append(tube(path, rounded_section(strap_w / CM, 0.5 / CM, 0.15 / CM, n=2), up=up))
    return merge(parts), {"centre_cm": [round(float(x) * CM, 1) for x in centre],
                          "limb_r_cm": rad_cm, "gap_cm": gap,
                          "cup_R_cm": cup_R, "cup_H_cm": cup_H, "strap_width_cm": strap_w}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="training_v1")
    ap.add_argument("--render", default=None)
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    nodes = [("ValveBiped.Bip01_Pelvis", -1)]
    rep = {}

    man_v, man_f = mannequin()
    rep["mannequin"] = check(man_v, man_f)

    # ---------- ремень на поясе (обхват 90 см)
    zb = 90.0 / CM
    prof, A, B = torso_profile_fun(zb)
    (belt_v, belt_f), belt_meta = make_belt(prof, zb, 0.0, 0.0, gap_cm=0.90, height_cm=5.0, thick_cm=1.1)
    rep["belt"] = dict(check(belt_v, belt_f), **belt_meta,
                       torso_depth_cm=round(A * CM, 2), torso_width_cm=round(B * CM, 2))
    write_smd(os.path.join(a.out, "parts", "belt.smd"), belt_v, belt_f, ["belt"] * len(belt_f), nodes)

    # ---------- наколенник (правая нога, колено 40 см)
    leg_y = 8.6 / CM
    knee_r = 7.5
    (knee_v, knee_f), knee_meta = pad_on_cylinder(0.0, leg_y, 40.0 / CM, knee_r, (1, 0, 0),
                                                  cup_R=5.2, cup_H=3.4, straps=(-4.0, 4.0), strap_w=3.0)
    rep["knee_pad"] = dict(check(knee_v, knee_f), **knee_meta)
    write_smd(os.path.join(a.out, "parts", "knee_pad.smd"), knee_v, knee_f, ["pad"] * len(knee_f), nodes)

    # ---------- налокотник (левый локоть)
    (elb_v, elb_f), elb_meta = pad_on_cylinder(0.25 / CM, -23.5 / CM, 93.0 / CM, 4.6, (-1, 0, 0),
                                               cup_R=4.2, cup_H=2.8, straps=(-3.2, 3.2), strap_w=2.6,
                                               width_cm=6.0)
    rep["elbow_pad"] = dict(check(elb_v, elb_f), **elb_meta)
    write_smd(os.path.join(a.out, "parts", "elbow_pad.smd"), elb_v, elb_f, ["pad"] * len(elb_f), nodes)

    # ---------- кобура на правом бедре, подвешена к ремню
    (hol_v, hol_f), hol_meta = make_holster(prof, 0.0, 0.0, zb, -58.0, 1.1, drop_cm=15.0)
    rep["holster"] = dict(check(hol_v, hol_f), **hol_meta)
    write_smd(os.path.join(a.out, "parts", "holster.smd"), hol_v, hol_f, ["holster"] * len(hol_f), nodes)

    # ---------- проверки посадки: зазор ремня и строп к телу
    bth = np.arctan2(belt_v[:, 1], belt_v[:, 0])
    brr = np.hypot(belt_v[:, 0], belt_v[:, 1])
    r_body = prof(bth)
    rep["belt"]["clearance_min_cm"] = round(float((brr - r_body).min() * CM), 2)
    rep["belt"]["clearance_max_cm"] = round(float((brr - r_body).max() * CM), 2)
    json.dump(rep, open(os.path.join(a.out, "report.json"), "w"), indent=1, ensure_ascii=False)
    print(json.dumps({k: {kk: vv for kk, vv in v.items() if kk in
                         ("tris", "verts", "non_manifold_edges", "degenerate_tris", "volume_cm3", "normals_outward")}
                      for k, v in rep.items()}, indent=1, ensure_ascii=False))
    if a.render:
        render(a.out, a.render, man_v, man_f, belt_v, belt_f, knee_v, knee_f, elb_v, elb_f, hol_v, hol_f)


def render(out, dst, man_v, man_f, belt_v, belt_f, knee_v, knee_f, elb_v, elb_f, hol_v, hol_f):
    import render_split_parts as R
    os.makedirs(dst, exist_ok=True)
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    col = lambda n, c: np.tile(np.array(c, float), (n, 1))

    def mesh(v, f, c):
        tri = v[np.array(f)]
        nn = np.cross(tri[:, 1] - tri[:, 0], tri[:, 2] - tri[:, 0])
        nn /= np.maximum(np.linalg.norm(nn, axis=1, keepdims=True), 1e-9)
        return (tri, np.repeat(nn[:, None, :], 3, axis=1), col(len(tri), c))

    man = mesh(man_v, man_f, (192, 194, 188))
    M = {"belt": mesh(belt_v, belt_f, (98, 74, 48)),
         "knee": mesh(knee_v, knee_f, (56, 58, 62)),
         "elbow": mesh(elb_v, elb_f, (56, 58, 62)),
         "holster": mesh(hol_v, hol_f, (52, 40, 30))}
    CMu = CM
    body_ctr = np.array([0, 0, 92 / CMu])
    rows = [
        ("манекен", [(az, [man], (body_ctr, 105), 6) for az in (0, 90, 270)]),
        ("ремень на поясе", [(az, [man, M["belt"]], (body_ctr, 70), 12) for az in (0, 90, 270)]),
        ("наколенник на колене", [(az, [man, M["knee"]], (np.array([0, 8.6 / CMu, 40 / CMu]), 26), 8) for az in (0, 90, 270)]),
        ("налокотник на локте", [(az, [man, M["elbow"]], (np.array([0.25 / CMu, -23.5 / CMu, 93 / CMu]), 24), 8) for az in (0, 90, 270)]),
        ("кобура на бедре", [(az, [man, M["belt"], M["holster"]], (np.array([6 / CMu, -13 / CMu, 80 / CMu]), 50), 8) for az in (0, 90, 270)]),
        ("весь комплект", [(az, [man, M["belt"], M["knee"], M["elbow"], M["holster"]], (body_ctr, 105), 6)
                           for az in (0, 60, 120, 180, 300)]),
    ]
    cells = []
    for title, items in rows:
        cells.append([("%s az%d" % (title, az), R.render(ms, az, (460, 460), tgt, el=el)) for az, ms, tgt, el in items])
    R.sheet("training gear v1 — ремень, наколенник, налокотник, кобура", cells,
            os.path.join(dst, "training_gear_v1.jpg"))
    print("->", os.path.join(dst, "training_gear_v1.jpg"))


if __name__ == "__main__":
    main()
