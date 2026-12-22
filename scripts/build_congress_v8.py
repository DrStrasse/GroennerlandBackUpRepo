#!/usr/bin/env python3
"""Пропы съезда v8: флаги, баннеры, награды и символика — новая конструкция.

Что переделано по сравнению с v7:

* **Флаги и баннеры** — не «плоскость на палке». Полотнище строится как
  параметрическая поверхность с волной и провисом и аналитическими нормалями
  (`grid_surface_smooth`), кромки подшиты, низ и бока — бахрома из отдельных
  нитей, по верхнему краю — люверсы, полотнище висит на кольцах, у древка —
  наконечник, фал, кнехт и кисти. Древко точится (`lathe`), а не «цилиндр».
* **Символика** — герб (щит с шестернёй, мечом и глобусом, лавровый венец,
  подвес на двух кольцах), награды трёх степеней (колодка-пятиугольник,
  подвесное кольцо, диск с бортиком и рельефом), колодка на три ленты,
  орденская звезда на восемь лучей, кокарда, нагрудный знак.
* **Атрибутика** — штандарт с бахромой и кистями, вымпел на коротком древке.

Микрофоны, трибуна, алфавит и лозунг **перенесены из v7 без изменений**
(`--carry <v7 modelsrc>`): их геометрия принята, шарнир микрофона только что
переделан, и пересобирать его заново значило бы рисковать регрессом.
Материалы всей группы (включая микрофонные) собираются заново слоем
`scripts/congress_surface_v8.py`.

    python3 scripts/build_congress_v8.py --out /tmp/cgv8 --carry /tmp/v7/gr_congress_props_v7/modelsrc
"""
from __future__ import annotations

import argparse
import json
import math
import os
import shutil
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import build_props as bp                                        # noqa: E402
from build_props import (box, cylinder, frame, grid_surface_smooth,  # noqa: E402
                         lathe, plate, quad, sphere, transform, tri, tube)

PACK = "gr_congress_props_v9"
LIBDIR = "congress"
CDMAT = f"models/gr/props/{LIBDIR}/"
SMOOTH = 40.0


# --------------------------------------------------------------------------- #
# сборка
# --------------------------------------------------------------------------- #

def smooth(tris, angle=SMOOTH):
    return bp.smooth_normals(tris, angle)


def scale_all(groups, k):
    """Равномерно уменьшить/увеличить набор деталей (награды делаются «в размер»)."""
    out = {}
    for mat, tris in groups.items():
        new = []
        for a, b, c, ua, ub, uc, n in tris:
            new.append((tuple(v * k for v in a), tuple(v * k for v in b),
                        tuple(v * k for v in c), ua, ub, uc, n))
        out[mat] = new
    return out


def torus(r, minor, segments=24, arc=(0.0, 360.0), center=(0.0, 0.0, 0.0), plane="xy"):
    """Кольцо-тор в плоскости xy/xz/yz (люверсы, подвесы, обручи)."""
    a0, a1 = arc
    n = max(6, segments)
    pts = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        rr, zz = r * math.cos(a), r * math.sin(a)
        if plane == "xy":
            pts.append((center[0] + rr, center[1] + zz, center[2]))
        elif plane == "xz":
            pts.append((center[0] + rr, center[1], center[2] + zz))
        else:
            pts.append((center[0], center[1] + rr, center[2] + zz))
    closed = abs((a1 - a0) - 360.0) < 1e-6
    if closed:
        pts = pts[:-1]
        return smooth(tube(pts + [pts[0]], minor, segments=8, caps=False))
    return smooth(tube(pts, minor, segments=8, caps=False))


def tassel(height=2.2, r=0.42, center=(0.0, 0.0, 0.0), mat_gold="gr_gold"):
    """Кисть: головка, шейка, юбка из зубцов."""
    out = {}
    head = lathe([(0.0, height), (r * 0.55, height), (r * 0.75, height * 0.86),
                  (r * 0.7, height * 0.7), (0.0, height * 0.7)], segments=16,
                 center=center)
    out[mat_gold] = smooth(head)
    skirt = []
    for i in range(10):
        a = 360.0 * i / 10.0
        cx = center[0] + r * 0.55 * math.cos(math.radians(a))
        cy = center[1] + r * 0.55 * math.sin(math.radians(a))
        skirt += cylinder(0.055, height * 0.68, (cx, cy, center[2] + height * 0.36),
                          segments=5, caps=False)
    out["gr_cloth_deep"] = skirt
    return out


def fringe_line(a, b, n, length=0.62, r=0.035, mat="gr_fringe"):
    """Бахрома: ряд нитей от точки a к точке b, свисающих вниз."""
    tris = []
    for i in range(n):
        t = (i + 0.5) / n
        x = a[0] + (b[0] - a[0]) * t
        y = a[1] + (b[1] - a[1]) * t
        z = a[2] + (b[2] - a[2]) * t
        tris += cylinder(r, length, (x, y, z - length / 2), segments=4, caps=False)
    return tris


def hanging_cloth(width, height, origin, folds=2.0, amp=1.1, sag=0.0, droop=0.0,
                  nu=26, nv=12, phase=0.6, edge_wave=0.35, plane="yz"):
    """Полотнище: волна по ширине, провис, опущенный свободный край.

    `plane="yz"` — полотнище висит вдоль +Y и вниз (−Z), волна уходит в X
    (флаг на древке, баннер на стене). UV — по всему полотнищу.
    """
    ox, oy, oz = origin

    def fn(u, v):
        grow = 0.25 + 0.75 * u                      # у древка складок меньше
        wave = amp * math.sin(2 * math.pi * folds * u + phase) * grow
        wave *= 0.35 + 0.65 * math.sin(math.pi * (0.06 + 0.9 * v))
        x = ox + wave
        y = oy + width * u
        z = (oz - height * v
             - sag * math.sin(math.pi * u) * (0.35 + 0.65 * v)
             - droop * u * (1.0 - 0.25 * v))
        if u > 1.0 - 1e-6:                          # кромка чуть заворачивается
            x += edge_wave * amp
        return ((x, y, z), (u, 1.0 - v))

    if plane == "yz":
        return grid_surface_smooth(fn, nu, nv)
    raise SystemExit("поддерживается только plane='yz'")


# --------------------------------------------------------------------------- #
# модели
# --------------------------------------------------------------------------- #

def flag_desk():
    """Настольный флаг 44 см: точёная база, древко, наконечник, полотнище."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    # --- точёная база ----------------------------------------------------- #
    add("gr_wood_dark", smooth(lathe([(0.0, 0.0), (3.45, 0.0), (3.45, 0.22), (3.30, 0.30),
                                      (3.30, 0.75), (2.95, 0.95), (1.55, 1.05),
                                      (1.45, 1.35), (1.05, 1.45), (1.05, 1.70), (0.0, 1.70)],
                                     segments=32)))
    add("gr_brass", torus(3.34, 0.10, segments=40, center=(0.0, 0.0, 0.30)))
    add("gr_brass", torus(1.16, 0.075, segments=32, center=(0.0, 0.0, 1.48)))
    # три ножки-опоры, чтобы база читалась литой, а не «стакан»
    for i in range(3):
        a = 90.0 + 120.0 * i
        cx, cy = 2.5 * math.cos(math.radians(a)), 2.5 * math.sin(math.radians(a))
        add("gr_brass", smooth(cylinder(0.34, 0.5, (cx, cy, 0.25), segments=10)))
    # --- древко ----------------------------------------------------------- #
    add("gr_wood_dark", smooth(lathe([(0.0, 1.66), (0.34, 1.66), (0.34, 15.10),
                                      (0.30, 15.55), (0.0, 15.55)], segments=20)))
    add("gr_brass", smooth(cylinder(0.40, 0.55, (0.0, 0.0, 1.95), segments=20)))
    # наконечник-пика
    add("gr_gold", smooth(lathe([(0.0, 15.42), (0.30, 15.42), (0.42, 15.72), (0.30, 16.05),
                                 (0.16, 16.45), (0.06, 16.85), (0.0, 17.30)], segments=20)))
    add("gr_gold", smooth(sphere(0.36, (0.0, 0.0, 15.62), segments=16, rings=8)))
    # --- полотнище -------------------------------------------------------- #
    add("gr_flag", hanging_cloth(10.6, 7.1, (0.32, 0.0, 15.15), folds=1.8, amp=0.62,
                                 sag=0.30, droop=0.55, nu=26, nv=12))
    # подгиб по кромке (низ и свободный край) — тонкие валики
    add("gr_flag", smooth(tube([(0.32, 0.0, 8.05 - 0.55), (0.32, 10.6, 8.05 - 0.55)],
                              0.055, segments=6)))
    add("gr_flag", smooth(tube([(0.32, 10.6, 8.05 - 0.55), (0.32, 10.4, 15.15)],
                              0.055, segments=6)))
    # бахрома по низу и свободному краю
    add("gr_fringe", fringe_line((0.34, 0.15, 7.50), (0.34, 10.45, 7.50), 34, length=0.55))
    add("gr_fringe", fringe_line((0.34, 10.5, 7.6), (0.34, 10.5, 14.6), 22, length=0.5))
    # фал и кисть у наконечника
    add("gr_gold", smooth(tube([(0.0, 0.45, 15.45), (0.0, 1.10, 15.05), (0.0, 1.45, 14.35)],
                               0.055, segments=6)))
    for mat, tris in tassel(1.5, 0.32, (0.0, 1.45, 12.85)).items():
        add(mat, tris)
    return K


def flag_wall():
    """Настенный флаг 234 × 117 см: штанга на двух кронштейнах, полотнище на кольцах."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    W, H = 92.0, 46.0
    rod_z = 44.0
    # --- кронштейны и штанга ---------------------------------------------- #
    for sx in (-30.0, 30.0):
        add("gr_steel", box((2.2, 3.0, 4.4), (-1.1, sx, rod_z), art_faces=("+x",)))
        add("gr_steel", box((7.0, 1.6, 1.6), (-4.6, sx, rod_z)))
        add("gr_black", smooth(cylinder(0.55, 0.5, (-7.9, sx, rod_z), segments=14)))
    # штанга с шарами на концах (цилиндр повёрнут вдоль Y)
    add("gr_gold", smooth(transform(cylinder(0.62, W + 6.0, (0.0, 0.0, 0.0), segments=18),
                                    (-6.6, 0.0, rod_z), (90.0, 0.0, 0.0))))
    for sy in (-(W / 2 + 3.4), (W / 2 + 3.4)):
        add("gr_gold", smooth(sphere(1.05, (-6.6, sy, rod_z), segments=18, rings=9)))
    # --- полотнище -------------------------------------------------------- #
    add("gr_flag_wall", hanging_cloth(W, H, (-7.1, -W / 2, rod_z - 1.0), folds=2.4, amp=0.85,
                                 sag=1.15, droop=0.0, nu=40, nv=14))
    # кольца по верхнему краю
    for i in range(9):
        u = (i + 0.5) / 9.0
        y = -W / 2 + W * u
        add("gr_brass", torus(0.85, 0.12, segments=16, center=(-7.1, y, rod_z - 0.75),
                              plane="yz"))
    # подгибы по кромкам
    add("gr_flag", smooth(tube([(-7.1, -W / 2, rod_z - 1.0 - H), (-7.1, W / 2, rod_z - 1.0 - H)],
                               0.10, segments=6)))
    # бахрома по низу и бокам
    add("gr_fringe", fringe_line((-7.0, -W / 2 + 0.4, rod_z - 1.0 - H),
                                 (-7.0, W / 2 - 0.4, rod_z - 1.0 - H), 120, length=0.9))
    add("gr_fringe", fringe_line((-7.0, -W / 2, rod_z - 1.4), (-7.0, -W / 2, rod_z - 1.0 - H),
                                 50, length=0.8))
    add("gr_fringe", fringe_line((-7.0, W / 2, rod_z - 1.4), (-7.0, W / 2, rod_z - 1.0 - H),
                                 50, length=0.8))
    # кисти по углам
    for sy in (-W / 2 + 0.6, W / 2 - 0.6):
        for mat, tris in tassel(2.6, 0.5, (-7.0, sy, rod_z - 1.4 - H - 2.6)).items():
            add(mat, tris)
    # шнур по нижнему краю
    add("gr_gold", smooth(tube([(-7.0, -W / 2 + 0.6, rod_z - 1.2 - H + 0.2),
                                (-7.0, W / 2 - 0.6, rod_z - 1.2 - H + 0.2)], 0.08, segments=6)))
    return K


def flag_mast():
    """Мачта 6.2 м: литой пьедестал, точеное древко, шар, фал, кнехт, полотнище."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    # --- пьедестал -------------------------------------------------------- #
    add("gr_steel", smooth(lathe([(0.0, 0.0), (9.0, 0.0), (9.0, 0.6), (8.2, 0.9),
                                  (8.2, 2.2), (6.4, 3.0), (4.4, 3.2), (3.0, 3.6),
                                  (2.4, 4.1), (0.0, 4.1)], segments=36)))
    add("gr_brass", torus(8.3, 0.22, segments=48, center=(0.0, 0.0, 0.75)))
    add("gr_brass", smooth(lathe([(0.0, 4.0), (2.5, 4.0), (2.7, 4.5), (2.1, 4.9), (0.0, 4.9)],
                                 segments=28)))
    for i in range(12):
        a = 30.0 * i
        cx, cy = 7.3 * math.cos(math.radians(a)), 7.3 * math.sin(math.radians(a))
        add("gr_brass", smooth(cylinder(0.42, 0.28, (cx, cy, 0.75), segments=10)))
    # --- древко ----------------------------------------------------------- #
    add("gr_steel", smooth(lathe([(0.0, 4.6), (1.62, 4.6), (1.45, 14.0), (1.28, 120.0),
                                  (1.12, 226.0), (0.0, 226.0)], segments=24)))
    add("gr_brass", torus(1.5, 0.16, segments=32, center=(0.0, 0.0, 120.0)))
    add("gr_brass", smooth(cylinder(1.62, 1.2, (0.0, 0.0, 4.9), segments=24)))
    # шар с шипом
    add("gr_gold", smooth(sphere(2.3, (0.0, 0.0, 228.4), segments=22, rings=11)))
    add("gr_gold", smooth(lathe([(0.0, 230.5), (0.5, 230.5), (0.28, 234.0), (0.0, 236.5)],
                                segments=16)))
    # --- фал и кнехт ------------------------------------------------------ #
    add("gr_gold", smooth(tube([(1.5, 0.0, 225.0), (2.1, 0.0, 150.0), (1.9, 0.0, 60.0),
                                (2.0, 0.0, 22.0)], 0.07, segments=6)))
    for i in range(2):
        add("gr_brass", smooth(cylinder(0.30, 3.4, (1.9, 0.0, 20.0 - 1.2 * i), segments=10)))
    # --- полотнище -------------------------------------------------------- #
    add("gr_flag", hanging_cloth(84.0, 56.0, (1.95, 0.0, 222.0), folds=2.6, amp=2.6,
                                 sag=1.6, droop=3.5, nu=44, nv=16))
    add("gr_flag", smooth(tube([(1.95, 0.4, 166.0 - 3.4), (1.95, 83.4, 166.0 - 3.4)],
                               0.12, segments=6)))
    add("gr_fringe", fringe_line((2.0, 0.6, 166.6 - 3.4), (2.0, 83.2, 166.6 - 3.4), 150,
                                 length=1.0))
    return K


def banner_wall():
    """Стенной транспарант 163 × 320 см: штанга сверху, груз снизу, люверсы, кисти."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    W, H = 62.0, 118.0
    top = 126.0
    # штанга сверху + кронштейны
    add("gr_gold", smooth(transform(cylinder(0.55, W + 5.0, (0.0, 0.0, 0.0), segments=18),
                                    (0.0, 0.0, top), (90.0, 0.0, 0.0))))
    for sy in (-(W / 2 + 2.6), (W / 2 + 2.6)):
        add("gr_gold", smooth(sphere(0.95, (0.0, sy, top), segments=16, rings=8)))
    for sx in (-24.0, 24.0):
        add("gr_steel", box((2.0, 2.6, 4.0), (-1.0, sx, top), art_faces=("+x",)))
        add("gr_steel", box((6.0, 1.4, 1.4), (-4.0, sx, top)))
    # полотнище
    add("gr_banner_tall", hanging_cloth(W, H, (-0.9, -W / 2, top - 0.8), folds=1.6,
                                        amp=0.55, sag=0.9, droop=0.0, nu=28, nv=20))
    for i in range(7):
        u = (i + 0.5) / 7.0
        add("gr_brass", torus(0.7, 0.10, segments=14, center=(-0.9, -W / 2 + W * u, top - 0.6),
                              plane="yz"))
    # боковые подгибы
    for sy in (-W / 2 + 0.25, W / 2 - 0.25):
        add("gr_banner_tall", smooth(tube([(-0.9, sy, top - 1.0), (-0.9, sy, top - 1.0 - H)],
                                          0.09, segments=6)))
    # груз снизу
    add("gr_brass", smooth(transform(cylinder(0.32, W - 1.0, (0.0, 0.0, 0.0), segments=14),
                                     (-0.9, 0.0, top - 1.0 - H + 0.4), (90.0, 0.0, 0.0))))
    add("gr_fringe", fringe_line((-0.8, -W / 2 + 0.5, top - 1.0 - H),
                                 (-0.8, W / 2 - 0.5, top - 1.0 - H), 90, length=0.85))
    for sy in (-W / 2 + 0.8, W / 2 - 0.8):
        for mat, tris in tassel(2.4, 0.46, (-0.8, sy, top - 1.2 - H - 2.4)).items():
            add(mat, tris)
    return K


def banner_wide():
    """Растяжка 508 × 127 см: две штанги, люверсы через 40 см, провис 2 см."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    W, H = 200.0, 50.0
    top = 50.0
    for z, r in ((top, 0.62), (0.0, 0.5)):
        add("gr_gold", smooth(transform(cylinder(r, W + 6.0, (0.0, 0.0, 0.0), segments=18),
                                        (-1.0, 0.0, z), (90.0, 0.0, 0.0))))
        for sy in (-(W / 2 + 3.2), (W / 2 + 3.2)):
            add("gr_gold", smooth(sphere(0.9, (-1.0, sy, z), segments=16, rings=8)))
    for sx in (-60.0, 0.0, 60.0):
        add("gr_steel", box((2.0, 2.6, 4.0), (-1.4, sx, top), art_faces=("+x",)))
        add("gr_steel", box((6.0, 1.4, 1.4), (-4.4, sx, top)))
        add("gr_steel", box((6.0, 1.4, 1.4), (-4.4, sx, 0.0)))
    add("gr_banner_wide", hanging_cloth(W, H, (-1.2, -W / 2, top - 0.6), folds=1.2,
                                        amp=0.45, sag=1.2, droop=0.0, nu=64, nv=14))
    for i in range(11):
        u = (i + 0.5) / 11.0
        y = -W / 2 + W * u
        add("gr_brass", torus(0.62, 0.09, segments=12, center=(-1.2, y, top - 0.45), plane="yz"))
        add("gr_brass", torus(0.62, 0.09, segments=12, center=(-1.2, y, 0.45), plane="yz"))
    return K


# --- символика ------------------------------------------------------------- #

def _gear_ring(r_out, r_in, thick, teeth=20, center=(0.0, 0.0, 0.0), mat="gr_gold"):
    """Зубчатый венец: тело-тор + зубцы, размеры которых пропорциональны радиусу.

    Раньше зубцы были фиксированного размера 1.05 юнита и на мелких наградах
    (R≈0.8) превращались в «пилу» вокруг всей медали — теперь шаг и ширина
    зубца считаются от длины окружности, а вылет — от толщины венца.
    """
    mid = (r_out + r_in) / 2.0
    depth = max(0.30, min(1.20, mid * 0.20))          # глубина венца вдоль оси Y
    radial = max(0.16, (r_out - r_in) * 0.85)          # вылет зубца
    tangential = 2.0 * math.pi * r_out / teeth * 0.62  # ширина зубца по дуге
    tris = smooth(torus(mid, max(0.10, (r_out - r_in) * 0.55), segments=max(24, teeth * 2),
                        center=(center[0], center[1], center[2]), plane="xz"))
    for i in range(teeth):
        a = 360.0 * i / teeth
        rr = mid + radial * 0.5
        tris += transform(box((depth, radial, tangential), (0.0, 0.0, 0.0)),
                          (center[0] + rr * math.cos(math.radians(a)), center[1],
                           center[2] + rr * math.sin(math.radians(a))),
                          (0.0, -a, 0.0))
    return tris


def _blade(width, thick, z_base, z_taper, z_tip, y=0.0):
    """Клинок ромбического сечения: ровная часть, сужение, острие.

    Раньше клинок был стопкой из четырёх прямоугольных коробок разной ширины
    и читался как ступенчатый обелиск, а не как меч.
    """
    def ring(z, w):
        return [(w, y, z), (0.0, y - thick, z), (-w, y, z), (0.0, y + thick, z)]

    tris = []
    a, b = ring(z_base, width), ring(z_taper, width * 0.80)
    for i in range(4):
        j = (i + 1) % 4
        tris += quad(a[i], a[j], b[j], b[i], ((0, 0), (1, 0), (1, 1), (0, 1)))
    tip = (0.0, y, z_tip)
    for i in range(4):
        j = (i + 1) % 4
        tris += tri(b[i], b[j], tip, ((0, 0), (1, 0), (0.5, 1)))
    for i in range(4):
        j = (i + 1) % 4
        tris += tri(a[j], a[i], (0.0, y, z_base), ((0, 0), (1, 0), (0.5, 1)))
    return tris


def _laurel_branch(r, y, theta0, theta1, n, leaf_len, leaf_w, thick=0.30, tilt=46.0):
    """Ветвь лавра по дуге: стебель-трубка и листья «ёлочкой» в обе стороны.

    Лист — вытянутая коробка. Бокс вытянут по +Z; поворот вокруг Y на phi
    переводит +Z в полярное направление (90 - phi), поэтому phi = 90 - alpha.
    alpha берётся как касательная к дуге плюс-минус `tilt`, отчего листья
    расходятся от стебля, а не сливаются в сплошную зубчатую ленту.
    """
    pts = []
    for i in range(n + 1):
        t = i / n
        th = math.radians(theta0 + (theta1 - theta0) * t)
        pts.append((r * math.cos(th), y, r * math.sin(th)))
    tris = tube(pts, 0.16, segments=8)
    for i in range(n):
        t = i / max(1, n - 1)
        th = math.radians(theta0 + (theta1 - theta0) * t)
        px, pz = r * math.cos(th), r * math.sin(th)
        k = 1.0 - 0.30 * t
        for sign in (1.0, -1.0):
            alpha = math.degrees(th) + 90.0 + tilt * sign
            half = leaf_len * k * 0.5
            cx = px + half * math.cos(math.radians(alpha))
            cz = pz + half * math.sin(math.radians(alpha))
            tris += transform(box((leaf_w * k, thick, leaf_len * k), (0.0, 0.0, 0.0)),
                              (cx, y, cz), (0.0, 90.0 - alpha, 0.0))
    return tris


def gr_state_emblem():
    """Герб: круглый щит, шестерня, глобус, меч, лавровый венец, подвес.

    Щит стоит в плоскости XZ лицом в −Y (как и вся символика v8), низ — на нуле.
    Композиция и палитра — как в исходном логотипе, а не «золото с лавром»:
    чёрная плита → красная эмаль → белый бортик → **чёрная** шестерня (16 зубьев)
    с белым обводом → белый глобус → **чёрный** меч с навершием вверху.
    Лаврового венца в исходнике нет — он убран.
    """
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    R = 19.0
    # плита и эмалевое поле (профильная z после поворота на +90 уходит в −y)
    add("gr_black", smooth(transform(lathe([(0.0, -1.0), (R, -1.0), (R, 0.0), (0.0, 0.0)],
                                          segments=56), (0.0, 0.0, 0.0), (90.0, 0.0, 0.0))))
    add("gr_enamel_red", smooth(transform(lathe([(0.0, 0.0), (R, 0.0), (R, 0.55),
                                                 (R - 0.9, 0.85), (0.0, 0.85)], segments=56),
                                          (0.0, 0.0, 0.0), (90.0, 0.0, 0.0))))
    add("gr_silver", smooth(torus(R - 0.32, 0.55, segments=56, center=(0.0, -0.30, 0.0),
                                  plane="xz")))
    # белый обвод под шестернёй: в исходнике чёрная шестерня отделена от поля
    # светлой линией, без неё рельеф сливается с эмалью
    add("gr_silver", smooth(torus(13.18, 0.22, segments=54, center=(0.0, -1.05, 0.0),
                                  plane="xz")))
    # шестерня: чёрное тело-обод + 16 зубьев, как в исходнике
    add("gr_black", smooth(torus(11.60, 1.45, segments=48, center=(0.0, -1.15, 0.0),
                                 plane="xz")))
    for i in range(16):
        a = 360.0 * i / 16.0
        # зуб: длинная сторона бокса — радиальная (локальный X после поворота)
        add("gr_silver", smooth(transform(box((3.35, 0.70, 2.10), (0.0, 0.0, 0.0)),
                                         (13.00 * math.cos(math.radians(a)), -0.85,
                                          13.00 * math.sin(math.radians(a))),
                                         (0.0, -a, 0.0))))
        add("gr_black", smooth(transform(box((3.10, 1.30, 1.70), (0.0, 0.0, 0.0)),
                                         (13.00 * math.cos(math.radians(a)), -1.15,
                                          13.00 * math.sin(math.radians(a))),
                                         (0.0, -a, 0.0))))
    # глобус в шестерне: белый, обручи чёрные (в исходнике — белый шар с чёрными
    # материками; континенты в рельефе не воспроизводятся, честно сказано в отчёте)
    add("gr_silver", smooth(sphere(5.60, (0.0, -1.20, 0.0), segments=26, rings=13)))
    for plane in ("xy", "yz", "xz"):
        add("gr_black", smooth(torus(5.64, 0.18, segments=30, center=(0.0, -1.20, 0.0),
                                     plane=plane)))
    # меч: в исходнике навершие сверху, клинок-полоса идёт вниз через глобус
    # и заканчивается шариком у нижней кромки шестерни. Собираем как в логотипе.
    sw_y = -7.40            # плоскость меча перед глобусом, как в логотипе
    sword = {}
    def sw(mat, tris):
        sword.setdefault(mat, []).extend(tris)
    # белый обвод ставится позади каждой чёрной части: в исходнике меч чёрный
    # с белой окантовкой, иначе на чёрной шестерне он не читается
    sw("gr_silver", smooth(sphere(1.62, (0.0, sw_y + 0.30, 15.90), segments=16, rings=8)))
    sw("gr_black", smooth(sphere(1.35, (0.0, sw_y, 15.90), segments=16, rings=8)))   # навершие
    sw("gr_silver", smooth(cylinder(0.84, 3.30, (0.0, sw_y + 0.30, 13.55), segments=14)))
    sw("gr_black", smooth(cylinder(0.62, 3.30, (0.0, sw_y, 13.55), segments=14)))    # рукоять
    sw("gr_silver", smooth(box((7.90, 0.60, 1.55), (0.0, sw_y + 0.30, 10.40))))
    sw("gr_black", smooth(box((7.40, 1.10, 1.05), (0.0, sw_y, 10.40))))             # перекрестье
    sw("gr_black", smooth(box((1.90, 1.05, 22.90), (0.0, sw_y, -1.90))))             # клинок-полоса
    for sx in (-1.02, 1.02):
        sw("gr_silver", smooth(box((0.22, 0.55, 22.90), (sx, sw_y + 0.28, -1.90))))
    sw("gr_silver", smooth(sphere(1.58, (0.0, sw_y + 0.26, -9.70), segments=16, rings=8)))
    sw("gr_black", smooth(sphere(1.30, (0.0, sw_y, -9.70), segments=16, rings=8)))   # шарик внизу
    sw("gr_black", smooth(sphere(1.30, (0.0, sw_y, -13.45), segments=16, rings=8)))  # шарик внизу
    for mat, tris in sword.items():
        add(mat, tris)
    return K


def _print_disc(r, y, segments=44):
    """Плоский диск лицом в −Y с планарной UV-развёрткой 0..1.

    Нужен, чтобы напечатать на эмали награды исходную эмблему логотипа
    (текстуры `gr_award_face_red` / `gr_award_face_black`), а не собирать её
    заново из шестерни, глобуса и меча: чем ближе к исходнику, тем лучше.
    """
    tris = []
    for i in range(segments):
        a0 = 2.0 * math.pi * i / segments
        a1 = 2.0 * math.pi * (i + 1) / segments
        x0, z0 = r * math.cos(a0), r * math.sin(a0)
        x1, z1 = r * math.cos(a1), r * math.sin(a1)
        tris += tri((0.0, y, 0.0), (x0, y, z0), (x1, y, z1),
                    ((0.5, 0.5),
                     (0.5 + x0 / (2.0 * r), 0.5 - z0 / (2.0 * r)),
                     (0.5 + x1 / (2.0 * r), 0.5 - z1 / (2.0 * r))))
    return tris


def _gear_disc(r, y_face, mat_field, mat_relief, mat_print, teeth=14):
    """Диск награды лицом в −Y: тело из эмали, бортик с зернью, печать эмблемы.

    Конвенция та же, что у герба: профильная z после поворота на +90 вокруг X
    уходит в −y, поэтому рельеф ставится на `y_face - смещение`.
    """
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    add(mat_field, smooth(transform(lathe([(0.0, 0.0), (r, 0.0), (r, 0.34),
                                           (r - 0.42, 0.52), (0.0, 0.52)], segments=40),
                                    (0.0, y_face, 0.0), (90.0, 0.0, 0.0))))
    # лицо награды — исходная эмблема логотипа, напечатанная на эмали.
    # Профиль эмали уходит вперёд до 0.52, поэтому печать ставится перед ним,
    # а не «на плоскость»: иначе она оказывается внутри тела диска.
    add(mat_print, _print_disc(r - 0.45, y_face - 0.53, segments=44))
    # ободок и зернь по бортику: единственный рельеф на лице, рамка для печати
    add(mat_relief, smooth(torus(r - 0.20, 0.10, segments=40,
                                 center=(0.0, y_face - 0.12, 0.0), plane="xz")))
    for i in range(28):
        a = math.radians(360.0 * i / 28.0)
        add(mat_relief, smooth(sphere(r * 0.055,
                                      (r * 0.955 * math.cos(a), y_face - 0.10,
                                       r * 0.955 * math.sin(a)),
                                      segments=8, rings=4)))
    return K


def _medal(mat_field, mat_relief, mat_metal, mat_print="gr_award_face_red"):
    """Награда: колодка-пятиугольник, подвесное кольцо, диск. Лицом в −Y."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    w, th, top = 1.95, 0.18, 3.05
    pts = [(-w / 2, top), (w / 2, top), (w / 2, top - 1.05),
           (0.0, top - 1.75), (-w / 2, top - 1.05)]
    for i in range(1, len(pts) - 1):
        add("gr_silk_ribbon", tri((pts[0][0], 0.0, pts[0][1]), (pts[i][0], 0.0, pts[i][1]),
                                  (pts[i + 1][0], 0.0, pts[i + 1][1]),
                                  ((0.0, 1.0), (1.0, 1.0), (0.5, 0.0))))
    for i in range(1, len(pts) - 1):
        add("gr_cloth_deep", tri((pts[i + 1][0], -th, pts[i + 1][1]),
                                 (pts[i][0], -th, pts[i][1]), (pts[0][0], -th, pts[0][1]),
                                 ((0.0, 0.0), (1.0, 0.0), (0.5, 1.0))))
    for i in range(len(pts)):
        a, b = pts[i], pts[(i + 1) % len(pts)]
        add("gr_cloth_deep", quad((a[0], 0.0, a[1]), (b[0], 0.0, b[1]),
                                  (b[0], -th, b[1]), (a[0], -th, a[1]),
                                  ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))))
    add(mat_metal, smooth(box((w + 0.10, th + 0.05, 0.12), (0.0, -th / 2, top + 0.01))))
    # подвес: ушко на колодке, кольцо в ушке, ушко-петля на самом диске
    add(mat_metal, smooth(box((0.46, th + 0.06, 0.30), (0.0, -th / 2, top - 1.62))))
    add(mat_metal, smooth(transform(torus(0.30, 0.075, segments=16,
                                          center=(0.0, -th / 2, top - 1.88), plane="xz"),
                                    (0.0, 0.0, 0.0), (0.0, 0.0, 0.0))))
    add(mat_metal, smooth(torus(0.52, 0.085, segments=18,
                                center=(0.0, -th / 2, top - 2.30), plane="xz")))
    # диск под кольцом
    for mat, tris in _gear_disc(2.35, 0.0, mat_field, mat_relief, mat_print).items():
        add(mat, transform(tris, (0.0, 0.0, top - 4.85), (0.0, 0.0, 0.0)))
    return K


def gr_medal_gold():
    return _medal("gr_enamel_red", "gr_gold", "gr_gold")


def gr_medal_silver():
    return _medal("gr_enamel_black", "gr_silver", "gr_silver", "gr_award_face_black")


def gr_medal_bronze():
    return _medal("gr_enamel_red", "gr_bronze", "gr_bronze")


def gr_medal_bar():
    """Колодка на три ленты лицом в −Y, с рамкой и булавкой."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    w, h, th = 4.8, 1.5, 0.34
    add("gr_brass", box((w, th, h), (0.0, 0.0, h / 2), art_faces=("+x",)))
    add("gr_brass", box((w + 0.14, th + 0.05, 0.10), (0.0, 0.0, h + 0.05)))
    for i in range(3):
        x = -w / 2 + w / 3 * (i + 0.5)
        add("gr_silk_ribbon", box((w / 3 - 0.14, 0.10, h - 0.14), (x, -0.18, h / 2)))
        add("gr_gold", box((w / 3 - 0.14, 0.05, 0.05), (x, -0.24, h / 2 + 0.24)))
    # булавка вдоль X за колодкой
    add("gr_steel", smooth(transform(cylinder(0.06, w - 0.4, (0.0, 0.0, 0.0), segments=6),
                                     (0.0, th / 2 + 0.10, h * 0.55), (0.0, 90.0, 0.0))))
    for sx in (-w / 2 + 0.5, w / 2 - 0.5):
        add("gr_steel", smooth(transform(cylinder(0.07, 0.42, (0.0, 0.0, 0.0), segments=6),
                                         (sx, th / 2 + 0.02, h * 0.55), (90.0, 0.0, 0.0))))
    return K


def gr_order_star():
    """Орденская звезда лицом в −Y: 8 лучей в плоскости XZ, медальон, булавка."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    R = 4.2
    for i in range(8):
        a = 45.0 * i
        ln = R if (i % 2 == 0) else R * 0.74
        ray = transform(box((0.56, 0.56, ln), (0.0, 0.0, ln / 2 + 0.50)),
                        (0.0, 0.0, 0.0), (0.0, 0.0, 45.0))
        add("gr_silver", smooth(transform(ray, (0.0, 0.0, 0.0), (0.0, a, 0.0))))
    add("gr_silver", smooth(transform(lathe([(0.0, 0.0), (1.95, 0.0), (1.95, 0.26),
                                             (1.62, 0.40), (0.0, 0.40)], segments=32),
                                      (0.0, 0.0, 0.0), (90.0, 0.0, 0.0))))
    add("gr_enamel_red", smooth(transform(lathe([(0.0, 0.40), (1.62, 0.40), (1.56, 0.58),
                                                 (0.0, 0.58)], segments=32),
                                          (0.0, 0.0, 0.0), (90.0, 0.0, 0.0))))
    # медальон — исходная эмблема логотипа, напечатанная на эмали
    add("gr_award_face_red", _print_disc(1.30, -0.60, segments=40))
    add("gr_silver", smooth(torus(1.34, 0.06, segments=36,
                                  center=(0.0, -0.60, 0.0), plane="xz")))
    add("gr_steel", smooth(transform(cylinder(0.07, R * 1.5, (0.0, 0.0, 0.0), segments=6),
                                     (0.0, 0.30, 0.0), (0.0, 90.0, 0.0))))
    return K


def gr_cockade():
    """Кокарда лицом в −Y: никелевое тело, чёрная и красная эмаль, шестерня."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    R = 2.05
    add("gr_nickel", smooth(transform(lathe([(0.0, 0.0), (R, 0.0), (R, 0.22),
                                             (R - 0.32, 0.36), (0.0, 0.36)], segments=36),
                                      (0.0, 0.0, 0.0), (90.0, 0.0, 0.0))))
    add("gr_enamel_black", smooth(torus(R - 0.62, 0.30, segments=36,
                                        center=(0.0, -0.24, 0.0), plane="xz")))
    add("gr_enamel_red", smooth(transform(lathe([(0.0, 0.34), (R - 0.85, 0.34),
                                                 (R - 0.9, 0.50), (0.0, 0.50)], segments=28),
                                          (0.0, 0.0, 0.0), (90.0, 0.0, 0.0))))
    add("gr_gold", _gear_ring(0.66, 0.46, 0.18, teeth=12, center=(0.0, -0.56, 0.0)))
    add("gr_gold", smooth(sphere(0.22, (0.0, -0.62, 0.0), segments=12, rings=6)))
    for sx in (-0.75, 0.75):
        add("gr_steel", smooth(transform(cylinder(0.08, 0.55, (0.0, 0.0, 0.0), segments=6),
                                         (sx, 0.10, 0.0), (90.0, 0.0, 0.0))))
    return K


def gr_badge_chest():
    """Нагрудный знак: щит лицом в −Y, эмаль, шестерня со звездой, булавка с тыла."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    w, h, th = 2.5, 3.3, 0.42
    shield = [(0.0, h), (w / 2, h * 0.72), (w / 2, h * 0.30), (0.0, 0.0),
              (-w / 2, h * 0.30), (-w / 2, h * 0.72)]
    # лицо — эмаль, тыл — латунь, между ними торец
    for i in range(1, len(shield) - 1):
        a, b, c = shield[0], shield[i], shield[i + 1]
        add("gr_enamel_red", tri((a[0], 0.0, a[1]), (b[0], 0.0, b[1]), (c[0], 0.0, c[1]),
                                 ((0.5, 1.0), (1.0, 0.6), (0.1, 0.6))))
        add("gr_brass", tri((c[0], th, c[1]), (b[0], th, b[1]), (a[0], th, a[1]),
                            ((0.1, 0.6), (1.0, 0.6), (0.5, 1.0))))
    for i in range(len(shield)):
        a, b = shield[i], shield[(i + 1) % len(shield)]
        add("gr_brass", quad((a[0], 0.0, a[1]), (b[0], 0.0, b[1]),
                             (b[0], th, b[1]), (a[0], th, a[1]),
                             ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))))
    # на щите — исходная эмблема логотипа (печать на эмали) и золотой ободок
    add("gr_award_face_red", transform(_print_disc(0.94, -0.03, segments=36),
                                       (0.0, 0.0, h * 0.58), (0.0, 0.0, 0.0)))
    add("gr_gold", smooth(torus(0.98, 0.055, segments=30, center=(0.0, -0.05, h * 0.58),
                                plane="xz")))
    # булавка с тыла
    add("gr_steel", smooth(transform(cylinder(0.06, w - 0.3, (0.0, 0.0, 0.0), segments=6),
                                     (0.0, th + 0.12, h * 0.55), (0.0, 90.0, 0.0))))
    for sx in (-w / 2 + 0.45, w / 2 - 0.45):
        add("gr_steel", smooth(transform(cylinder(0.07, 0.22, (0.0, 0.0, 0.0), segments=6),
                                         (sx, th + 0.10, h * 0.55), (90.0, 0.0, 0.0))))
    return K


def _medal_star(scale=1.0, rays=5):
    """Звезда: лучи ромбического сечения (квадрат, повёрнутый на 45° вокруг оси)."""
    tris = []
    for i in range(rays):
        a = 90.0 + (360.0 / rays) * i
        ln = 0.95 * scale
        ray = transform(box((0.26 * scale, 0.26 * scale, ln), (0.0, 0.0, ln / 2 + 0.30 * scale)),
                        (0.0, 0.0, 0.0), (0.0, 0.0, 45.0))
        tris += transform(ray, (0.0, 0.0, 0.0), (0.0, -a, 0.0))
    return tris


def gr_standard():
    """Штандарт: древко 2.8 м, пика, полотнище с бахромой, кисти, фал."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    # древко
    add("gr_wood_dark", smooth(lathe([(0.0, 0.0), (0.85, 0.0), (0.80, 60.0), (0.68, 105.0),
                                      (0.0, 105.0)], segments=20)))
    add("gr_gold", smooth(lathe([(0.0, 2.6), (1.2, 2.6), (1.35, 3.2), (1.05, 3.9),
                                 (0.0, 3.9)], segments=22)))
    add("gr_gold", smooth(cylinder(0.95, 1.1, (0.0, 0.0, 104.4), segments=18)))
    add("gr_gold", smooth(lathe([(0.0, 104.9), (0.55, 104.9), (0.42, 106.4), (0.12, 109.0),
                                 (0.0, 111.0)], segments=16)))
    # полотнище: 56 x 40 (1.4:1) — под общую текстуру флага, чтобы герб был круглым
    W, H = 56.0, 40.0
    add("gr_flag", hanging_cloth(W, H, (0.95, 0.0, 103.2), folds=1.7, amp=1.15,
                                 sag=1.0, droop=1.2, nu=28, nv=16))
    add("gr_fringe", fringe_line((1.0, 0.3, 62.0), (1.0, W - 0.3, 62.0), 70, length=0.85))
    add("gr_fringe", fringe_line((1.0, W - 0.3, 62.4), (1.0, W - 0.3, 102.0), 44, length=0.8))
    # кисти по углам
    for sy in (0.7, W - 0.7):
        for mat, tris in tassel(2.6, 0.5, (1.0, sy, 60.4 - 2.6)).items():
            add(mat, tris)
    # фал у древка
    add("gr_gold", smooth(tube([(0.9, 0.0, 104.0), (1.4, 0.0, 70.0), (1.2, 0.0, 30.0)],
                               0.06, segments=6)))
    return K


def gr_pennant():
    """Вымпел: короткое древко с наконечником и треугольное полотнище."""
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    add("gr_wood_dark", smooth(lathe([(0.0, 0.0), (0.62, 0.0), (0.58, 50.0), (0.5, 62.0),
                                      (0.0, 62.0)], segments=18)))
    add("gr_brass", smooth(lathe([(0.0, 1.6), (0.95, 1.6), (1.05, 2.2), (0.8, 2.8),
                                  (0.0, 2.8)], segments=20)))
    add("gr_gold", smooth(sphere(0.72, (0.0, 0.0, 63.2), segments=16, rings=8)))
    add("gr_gold", smooth(lathe([(0.0, 63.6), (0.4, 63.6), (0.2, 65.6), (0.0, 66.6)],
                                segments=14)))

    # треугольное полотнище свисает вдоль древка: ширина у обоймы 26, длина 34
    W, L = 26.0, 34.0

    def fn(u, v):
        half = (1.0 - u) * W / 2
        y = -half + 2 * half * v
        wave = 0.55 * math.sin(2 * math.pi * 1.4 * u + 0.5) * (0.3 + 0.7 * u)
        x = 0.75 + wave
        z = 61.0 - u * L
        return ((x, y, z), (u, v))

    add("gr_flag", grid_surface_smooth(fn, 20, 8))
    # обойма, которой полотнище крепится к древку
    add("gr_brass", smooth(box((1.5, 1.0, 1.4), (0.55, 0.0, 60.4))))
    return K


# --------------------------------------------------------------------------- #
# запись моделей
# --------------------------------------------------------------------------- #

def flag_crossbar():
    """Флаг на перекладине (парадный, для зала): стойка, перекладина, два наконечника.

    Отличие от `flag_mast`: полотнище висит не вдоль древка, а на горизонтальной
    перекладине — так флаги ставят у трибуны и на сцене. Полотнище крепится
    к перекладине кольцами по всей ширине, поэтому провисает равномерно.
    Размеры в юнитах Source: 1 юнит = 2.54 см.
    """
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    H, W, CH = 88.0, 36.0, 72.0            # 2.24 м, полотнище 91 x 183 см
    add("gr_wood_dark", smooth(transform(lathe([(0.0, 0.0), (5.10, 0.0), (4.70, 0.87),
                                               (2.00, 1.57), (1.34, 2.05), (0.0, 2.05)],
                                              segments=32), (1.20, 0.0, 0.0), (0.0, 0.0, 0.0))))
    for i in range(3):
        a = math.radians(120.0 * i + 30.0)
        add("gr_brass", smooth(transform(box((1.34, 2.13, 0.63), (0.0, 0.0, 0.0)),
                                         (1.20 + 3.54 * math.cos(a), 3.54 * math.sin(a), 0.55),
                                         (0.0, 0.0, 90.0 - math.degrees(a)))))
    add("gr_brass", smooth(transform(lathe([(0.0, 1.81), (2.05, 1.81), (2.20, 2.20),
                                           (1.26, 2.76), (0.0, 2.76)], segments=26),
                                     (1.20, 0.0, 0.0), (0.0, 0.0, 0.0))))
    add("gr_wood_dark", smooth(transform(lathe([(0.0, 2.60), (0.59, 2.60), (0.53, H - 1.20),
                                               (0.0, H - 1.20)], segments=22),
                                         (1.20, 0.0, 0.0), (0.0, 0.0, 0.0))))
    # перекладина и наконечники
    add("gr_gold", smooth(tube([(0.35, -W / 2 - 1.2, H), (0.35, W / 2 + 1.2, H)], 0.34,
                               segments=12)))
    for sy in (-W / 2 - 1.0, W / 2 + 1.0):
        add("gr_gold", smooth(transform(lathe([(0.0, 0.0), (0.75, 0.20), (0.90, 1.02),
                                              (0.47, 1.57), (0.0, 1.81)], segments=16),
                                        (0.35, sy, H - 0.9), (90.0, 0.0, 0.0))))
    # полотнище на кольцах
    # текстура узкого баннера (0.5) на ткани 0.5 — эмблема круглая, без овала
    add("gr_banner_tall", hanging_cloth(W, CH, (-0.55, -W / 2, H - 0.5), folds=1.2, amp=0.34,
                                        sag=0.45, droop=0.35, nu=26, nv=16))
    for i in range(9):
        sy = -W / 2 + W * i / 8.0
        add("gr_brass", smooth(torus(0.53, 0.09, segments=14,
                                     center=(-0.20, sy, H - 0.16), plane="yz")))
    add("gr_fringe", fringe_line((-0.55, -W / 2 + 0.24, H - 0.5 - CH),
                                 (-0.55, W / 2 - 0.24, H - 0.5 - CH), 60, length=0.32, r=0.016))
    add("gr_fringe", fringe_line((-0.55, W / 2 - 0.24, H - 0.5 - CH),
                                 (-0.55, W / 2 - 0.24, H - 0.5), 40, length=0.28, r=0.016))
    for sy in (-W / 2 + 0.32, W / 2 - 0.32):
        for mat, tris in tassel(0.95, 0.18, (-0.55, sy, H - 0.56 - CH - 0.86)).items():
            add(mat, tris)
    return K


def gr_emblem_panel():
    """Герб на настенной панели: рама с фаской, подложка, полотно с эмблемой.

    Панель — то, на чём герб висит в зале. Материал `gr_emblem_panel` был в
    библиотеке, но ни одной моделью не использовался; здесь он наконец несёт
    рисунок на плоскости, а не лежит мёртвым грузом.
    """
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    W, H, T = 50.0, 68.0, 2.8              # 127 x 173 см
    add("gr_wood_dark", smooth(box((W - 5.5, 1.2, H - 5.5), (0.0, 0.8, H / 2))))
    for sx in (-1, 1):
        add("gr_wood_mid", smooth(box((3.9, T, H), (sx * (W / 2 - 1.95), 0.0, H / 2),
                                      chamfer=0.5)))
    for sz in (0.0, 1.0):
        add("gr_wood_mid", smooth(box((W, T, 3.9), (0.0, 0.0, 1.95 + (H - 3.9) * sz),
                                      chamfer=0.5)))
    add("gr_brass", smooth(box((W - 6.3, 0.5, H - 6.3), (0.0, -0.55, H / 2))))
    # полотно лицом в −Y: у plate рисунок на грани +X, поворот Z на -90° её разворачивает
    add("gr_emblem_panel", transform(plate((0.3, W - 11.8, H - 13.4)),
                                     (0.0, -1.05, H / 2), (0.0, 0.0, -90.0)))
    for sx in (-W / 4, W / 4):
        add("gr_brass", smooth(torus(0.95, 0.20, segments=16,
                                     center=(sx, 0.0, H + 0.55), plane="xz")))
    return K


# --------------------------------------------------------------------------- #
# трибуна
# --------------------------------------------------------------------------- #

def tribune():
    """Трибуна: снизу вверх — плинт, база, корпус, карниз, столешница, пюпитр.

    Переделана с нуля (раньше переносилась из v7). Что было не так в прежней:

    * **две ступени у задней стенки** поднимали на 34 см, а площадка оратора
      стояла на 104 см — ступени вели в никуда, подняться по ним было некуда;
    * **корпус 173 см в глубину** — это шкаф, а не трибуна: до оратора,
      который стоит за ней, почти метр столешницы;
    * накладные филёнки висели **за габаритом корпуса**, а над столешницей
      торчала тонкая перекладина без опор.

    Новая конструкция: 156 × 76 × 120 см, каждая деталь стоит на предыдущей.

    ==============  ====================================================
    узел            что это
    ==============  ====================================================
    плинт           утоплен на 4 см, даёт тень под базой
    база            облом с латунной гуттой, шире корпуса на 1.6 см
    корпус          поле меж четырёх угловых пилястр, утоплено на 5 мм
    филёнки         эмблема в центре, две боковые, по одной на боках, люк сзади
    карниз          две ступени и золотой облом
    столешница      104 см, золотая вставка по краю
    пюпитр          54 × 25 под 15°, губка снизу, рёбра-козелки, борта по бокам
    гнёзда          два латунных стакана под микрофоны на передней полосе
    ==============  ====================================================

    Ступеней нет: оратор стоит за трибуной на полу, столешница на 104 см —
    как раз под стоящего человека. Задняя стенка — люк на петлях: внутри
    кабель и усилитель, как у настоящей трибуны.

    Оси: +X — к залу (лицо), −X — к оратору, Y — ширина, Z — вверх, пол на 0.
    """
    K = {}

    def add(mat, tris):
        K.setdefault(mat, []).extend(tris)

    def cbox(x0, x1, y0, y1, z0, z1, mat, chamfer=0.0, tex=40.0):
        """Коробка по границам — видны зазоры и посадки, а не суммы размеров.

        `tex` — сколько юнитов приходится на один повтор текстуры: при 16
        мелкое зерно дерева на щите 1.5 м превращалось в «гофру».
        """
        add(mat, smooth(box((x1 - x0, y1 - y0, z1 - z0),
                            ((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2),
                            scale=tex, chamfer=chamfer)))

    def frame_x(x0, x1, y0, y1, z0, z1, bar, mat):
        """Обвязка вокруг филёнки на грани +X."""
        cbox(x0, x1, y0 - bar, y1 + bar, z0 - bar, z0, mat, tex=24)
        cbox(x0, x1, y0 - bar, y1 + bar, z1, z1 + bar, mat, tex=24)
        cbox(x0, x1, y0 - bar, y0, z0, z1, mat, tex=24)
        cbox(x0, x1, y1, y1 + bar, z0, z1, mat, tex=24)

    def frame_y(y0, y1, x0, x1, z0, z1, bar, mat):
        """Обвязка вокруг филёнки на боковой грани."""
        cbox(x0 - bar, x1 + bar, y0, y1, z0 - bar, z0, mat, tex=24)
        cbox(x0 - bar, x1 + bar, y0, y1, z1, z1 + bar, mat, tex=24)
        cbox(x0 - bar, x0, y0, y1, z0, z1, mat, tex=24)
        cbox(x1, x1 + bar, y0, y1, z0, z1, mat, tex=24)

    X, Y = 14.0, 26.0           # габарит корпуса: 71 x 132 см
    XC, YC = X - 0.4, Y - 0.4   # ядро корпуса; всё остальное — накладки поверх

    # ---- 1. плинт и база -------------------------------------------------- #
    cbox(-X + 3.0, X - 3.0, -Y + 3.0, Y - 3.0, 0.0, 2.0, "gr_wood_dark", chamfer=0.25)
    for sx in (-X + 4.2, X - 4.2):
        for sy in (-Y + 4.2, Y - 4.2):
            cbox(sx - 0.85, sx + 0.85, sy - 0.85, sy + 0.85, 0.0, 0.5, "gr_brass", tex=12)
    cbox(-X - 0.8, X + 0.8, -Y - 0.8, Y + 0.8, 2.0, 3.7, "gr_wood_dark", chamfer=0.3)
    cbox(-X - 0.1, X + 0.1, -Y - 0.1, Y + 0.1, 3.7, 4.35, "gr_wood_mid", chamfer=0.15)

    Z0, Z1 = 4.35, 36.0        # корпус: 80 см

    # ---- 2. корпус: ядро, пилястры и накладные тяги ----------------------- #
    # Ядро сплошное, поэтому «утопленных» филёнок нет: поле и обвязка — накладки
    # поверх ядра, иначе они оказываются внутри коробки и в кадре их не видно.
    cbox(-XC, XC, -YC, YC, Z0, Z1, "gr_wood_dark")
    for sx in (-1, 1):
        for sy in (-1, 1):
            cx, cy = sx * (XC - 1.4), sy * (YC - 1.5)
            cbox(cx - 1.5, cx + 1.5, cy - 1.6, cy + 1.6, Z0, Z1, "gr_wood_mid", tex=26)
    cbox(-X, X, -Y, Y, Z0, 7.1, "gr_wood_mid")                 # нижняя тяга
    cbox(-X, X, -Y, Y, Z1 - 2.9, Z1, "gr_wood_mid")            # верхняя тяга

    # ---- 3. поле на лице: накладка, золотой ус, эмблема -------------------- #
    FZ0, FZ1 = 7.1, Z1 - 2.9
    FY = Y - 3.8
    cbox(XC, XC + 0.45, -FY, FY, FZ0, FZ1, "gr_wood_mid", tex=30)       # поле +5 мм
    EZ = (FZ0 + FZ1) / 2
    add("gr_emblem_panel", transform(plate((0.4, 20.0, 20.0), scale=20.0),
                                    (XC + 0.65, 0.0, EZ)))
    frame_x(XC + 0.65, XC + 0.9, -10.2, 10.2, EZ - 10.2, EZ + 10.2, 0.8, "gr_gold")

    # ---- 4. бока и задняя стенка ------------------------------------------ #
    for sy in (-1, 1):
        y0, y1 = sorted((sy * YC, sy * (YC + 0.45)))
        cbox(-XC + 3.2, XC - 3.2, y0, y1, Z0 + 3.2, Z1 - 3.2, "gr_wood_mid", tex=30)
        frame_y(y0, y1, -XC + 4.2, XC - 4.2, Z0 + 4.1, Z1 - 4.1, 0.85, "gr_brass")
    cbox(-XC - 0.45, -XC, -YC + 2.0, YC - 2.0, Z0 + 2.6, Z1 - 2.6, "gr_wood_mid", tex=30)
    frame_x(-XC - 0.45, -XC - 0.1, -YC + 3.0, YC - 3.0, Z0 + 3.5, Z1 - 3.5, 0.8, "gr_brass")
    for sz in (Z0 + 6.0, Z1 - 9.0):                 # петли люка
        cbox(-XC - 0.85, -XC - 0.45, -11.0, -8.2, sz, sz + 2.8, "gr_brass", tex=12)
    cbox(-XC - 0.8, -XC - 0.45, 10.0, 12.2, EZ - 1.4, EZ + 1.4, "gr_brass", tex=12)

    # ---- 5. поясок и карниз ----------------------------------------------- #
    cbox(-X + 0.4, X - 0.4, -Y + 0.4, Y - 0.4, Z1, Z1 + 1.1, "gr_wood_mid")
    cbox(-X + 0.1, X - 0.1, -Y + 0.1, Y - 0.1, Z1 + 0.35, Z1 + 0.65, "gr_gold", tex=20)
    cbox(-X - 0.6, X + 0.6, -Y - 0.6, Y + 0.6, Z1 + 1.1, Z1 + 2.1, "gr_wood_dark", chamfer=0.2)
    cbox(-X - 1.2, X + 1.2, -Y - 1.2, Y + 1.2, Z1 + 2.1, Z1 + 3.1, "gr_wood_dark", chamfer=0.2)
    cbox(-X - 0.85, X + 0.85, -Y - 0.85, Y + 0.85, Z1 + 2.95, Z1 + 3.2, "gr_gold", tex=20)

    # ---- 6. столешница ---------------------------------------------------- #
    ZT = Z1 + 3.1
    cbox(-X - 1.7, X + 1.7, -Y - 1.7, Y + 1.7, ZT, ZT + 1.4, "gr_wood_mid", chamfer=0.35)
    ZTOP = ZT + 1.4
    for sx in (-1, 1):                              # золотая вставка по краю
        cbox(sx * (X + 1.0) - 0.3, sx * (X + 1.0) + 0.3, -Y - 1.1, Y + 1.1,
             ZTOP + 0.05, ZTOP + 0.12, "gr_gold", tex=16)
    for sy in (-1, 1):
        cbox(-X - 1.1, X + 1.1, sy * (Y + 1.0) - 0.3, sy * (Y + 1.0) + 0.3,
             ZTOP + 0.05, ZTOP + 0.12, "gr_gold", tex=16)

    # ---- 7. пюпитр: клин 54 x 24.5 под 15°, с губкой ---------------------- #
    # Не «доска над столешницей»: под наклонной плоскостью сплошной клин, иначе
    # сбоку читается зазор и пюпитр «висит». Наклонная плоскость — верх клина,
    # губка стоит на её передней кромке.
    LEAN = 15.0
    BW = 54.0                                     # ширина пюпитра
    XF, XB = 6.0, -15.5                           # передняя и задняя кромки
    ZF = ZTOP + 2.9                               # высота переднего фартука
    ZB = ZF + (XF - XB) * math.tan(math.radians(LEAN))
    y0, y1 = -BW / 2, BW / 2
    uv = ((0.0, 0.0), (1.0, 0.0), (1.0, 1.0), (0.0, 1.0))
    add("gr_wood_mid", smooth(
        quad((XK := XF, y0, ZTOP), (XF, y1, ZTOP), (XF, y1, ZF), (XF, y0, ZF), uv) +   # лицо
        quad((XB, y1, ZTOP), (XB, y0, ZTOP), (XB, y0, ZB), (XB, y1, ZB), uv) +         # тыл
        quad((XF, y0, ZF), (XF, y1, ZF), (XB, y1, ZB), (XB, y0, ZB), uv) +             # наклон
        quad((XF, y0, ZTOP), (XB, y0, ZTOP), (XB, y0, ZB), (XF, y0, ZF), uv) +         # бока
        quad((XB, y1, ZTOP), (XF, y1, ZTOP), (XF, y1, ZF), (XB, y1, ZB), uv)))
    # губка на передней кромке — иначе листы сползают к залу
    lip = box((1.8, BW - 1.6, 1.9), (0.0, 0.0, 0.0), scale=24, chamfer=0.4)
    add("gr_wood_mid", smooth(transform(lip, (XF - 0.35, 0.0, ZF + 1.0), (0.0, LEAN, 0.0))))
    add("gr_gold", smooth(transform(box((0.5, BW - 2.0, 0.35), (0.0, 0.0, 1.3), scale=18),
                                    (XF - 0.35, 0.0, ZF + 1.0), (0.0, LEAN, 0.0))))

    # ---- 8. микрофонные гнёзда на передней полосе ------------------------- #
    for sy in (-14.0, 14.0):
        add("gr_brass", lathe([(0.0, 0.0), (1.3, 0.0), (1.3, 0.55), (1.0, 0.72),
                               (1.0, 1.2), (0.0, 1.2)], segments=16,
                              center=(12.6, sy, ZTOP)))
        add("gr_steel", smooth(cylinder(0.58, 0.12, (12.6, sy, ZTOP + 1.24), segments=12)))

    return K

def write_model(name, groups, out_root, surfaceprop="metal", mass=40,
                note="", extra=(), ground=True, scale=1.0):
    modelsrc = Path(out_root) / "modelsrc" / "gr" / "props" / name
    modelsrc.mkdir(parents=True, exist_ok=True)
    if ground:
        zs = [p[2] for tris in groups.values() for tri in tris for p in tri[:3]]
        zmin = min(zs)
        if abs(zmin) > 1e-6:
            for mat in list(groups):
                groups[mat] = [((a[0], a[1], a[2] - zmin), (b[0], b[1], b[2] - zmin),
                                (c[0], c[1], c[2] - zmin), ua, ub, uc, n)
                               for a, b, c, ua, ub, uc, n in groups[mat]]

    parts, written = [], []
    for mat, tris in groups.items():
        if not tris:
            continue
        fname = f"{name}_{mat.replace('gr_', '')}.smd"
        (modelsrc / fname).write_text(bp.smd_text(tris, mat), encoding="utf-8", newline="\n")
        parts.append((mat, fname))
        written.append({"material": mat, "smd": fname, "triangles": len(tris)})

    allp = [p for tris in groups.values() for tri in tris for p in tri[:3]]
    lo = [min(p[i] for p in allp) for i in range(3)]
    hi = [max(p[i] for p in allp) for i in range(3)]
    centre = [(lo[i] + hi[i]) / 2 for i in range(3)]
    size = [hi[i] - lo[i] for i in range(3)]
    (modelsrc / "phys.smd").write_text(
        bp.smd_text(box(size, centre, art_faces=()), f"{name}_phys"),
        encoding="utf-8", newline="\n")
    (modelsrc / "idle.smd").write_text(bp.smd_text([], f"{name}_idle"),
                                       encoding="utf-8", newline="\n")

    qc = bp.qc_text(name, f"gr/props/{name}/{name}.mdl", parts, CDMAT, surfaceprop,
                    mass=mass, scale=scale, extra=extra)
    (modelsrc / f"{name}.qc").write_text(qc, encoding="utf-8", newline="\n")
    return {"name": name, "note": note, "parts": written,
            "bbox_units": [round(s, 2) for s in size],
            "bbox_cm": [round(s * 2.54, 1) for s in size],
            "triangles": sum(w["triangles"] for w in written)}


MODELS = [
    ("flag_desk", flag_desk, "cloth", 8,
     "настольный флаг 44 см: точёная база на трёх опорах, древко, пика, полотнище с волной, бахрома, кисть"),
    ("flag_wall", flag_wall, "cloth", 14,
     "настенный флаг 234 × 117 см: штанга на двух кронштейнах, кольца, полотнище с провисом, бахрома, кисти"),
    ("flag_mast", flag_mast, "cloth", 60,
     "мачта 6.2 м: литой пьедестал на 12 болтах, точеное древко, шар с шипом, фал, кнехт, полотнище 213 × 142 см"),
    ("banner_wall", banner_wall, "cloth", 12,
     "стенной транспарант 163 × 320 см: штанга, 7 люверсов, груз снизу, бахрома, кисти"),
    ("banner_wide", banner_wide, "cloth", 16,
     "растяжка 508 × 127 см: две штанги на трёх кронштейнах, 11 люверсов сверху и снизу, провис"),
    ("gr_state_emblem", gr_state_emblem, "metal", 40,
     "герб 100 см: эмалевый щит, шестерня, меч, глобус, лавровый венец, подвес на двух кольцах, тыльная плита"),
    ("gr_medal_gold", lambda: scale_all(gr_medal_gold(), 0.50), "metal", 1,
     "награда 1-й степени: шёлковая колодка, кольцо, диск с рельефом (шестерня + звезда)"),
    ("gr_medal_silver", lambda: scale_all(gr_medal_silver(), 0.50), "metal", 1,
     "награда 2-й степени: чёрная эмаль, серебро"),
    ("gr_medal_bronze", lambda: scale_all(gr_medal_bronze(), 0.50), "metal", 1,
     "награда 3-й степени: красная эмаль, бронза"),
    ("gr_medal_bar", lambda: scale_all(gr_medal_bar(), 0.80), "metal", 1,
     "колодка на три ленты с булавкой"),
    ("gr_order_star", lambda: scale_all(gr_order_star(), 0.38), "metal", 2,
     "орденская звезда: 8 лучей, эмалевый медальон, шестерня, булавка"),
    ("gr_cockade", lambda: scale_all(gr_cockade(), 0.42), "metal", 1,
     "кокарда: никель, чёрная и красная эмаль, шестерня, две ножки"),
    ("gr_badge_chest", lambda: scale_all(gr_badge_chest(), 0.70), "metal", 1,
     "нагрудный знак: щит с эмалью, рельеф, булавка"),
    ("gr_standard", gr_standard, "cloth", 18,
     "штандарт 2.8 м: древко, пика, полотнище 102 × 102 см с бахромой и кистями, фал"),
    ("gr_pennant", gr_pennant, "cloth", 5,
     "вымпел: древко 1.6 м, шар с шипом, треугольное полотнище 66 × 86 см"),
    ("flag_crossbar", flag_crossbar, "cloth", 22,
     "флаг на перекладине 2.2 м: база на трёх опорах, древко, перекладина, "
     "полотнище 92 × 126 см на девяти кольцах, бахрома, кисти"),
    ("tribune", tribune, "wood", 420,
     "трибуна 147 × 76 × 118 см: плинт, ступенчатая база, корпус с пилястрами и "
     "филёнками, эмблема в золотой раме, карниз, столешница 104 см, пюпитр 15° с "
     "губкой, два микрофонных гнезда; ступеней нет — оратор стоит на полу"),
    ("gr_emblem_panel", gr_emblem_panel, "wood", 12,
     "герб на настенной панели 128 × 172 см: рама с фаской, подложка, "
     "полотно с эмблемой, два ушка для подвеса"),
]


def carry(carry_src: Path, names, out_root: Path, report):
    """Перенести готовые модели v7 без изменений (микрофоны, трибуна, алфавит)."""
    dst_root = out_root / "modelsrc" / "gr" / "props"
    carried = []
    for name in names:
        src = carry_src / name
        if not src.is_dir():
            print(f"[carry] нет {name} в {carry_src}")
            continue
        dst = dst_root / name
        if dst.exists():
            shutil.rmtree(dst)
        shutil.copytree(src, dst)
        tris = 0
        for smd in dst.glob("*.smd"):
            if smd.name in ("phys.smd", "idle.smd"):
                continue
            with open(smd, encoding="utf-8", errors="replace") as fh:
                in_tri = False
                for line in fh:
                    s = line.strip()
                    if s == "triangles":
                        in_tri = True
                        continue
                    if s == "end":
                        in_tri = False
                        continue
                    if in_tri and s and len(s.split()) == 9:
                        tris += 1 / 3
            tris = int(round(tris))
        carried.append(name)
        report.append({"name": name, "note": "перенесено из v7 без изменений",
                       "triangles": int(tris)})
    return carried


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="/tmp/cgv8")
    ap.add_argument("--carry", default="/tmp/v7/gr_congress_props_v7/modelsrc",
                    help="modelsrc предыдущего пака (микрофоны, трибуна, алфавит)")
    ap.add_argument("--tex-size", type=int, default=512)
    ap.add_argument("--skip-materials", action="store_true")
    ap.add_argument("--report", default=None)
    a = ap.parse_args()

    import congress_surface_v8 as surf

    out = Path(a.out) / PACK
    out.mkdir(parents=True, exist_ok=True)
    report = {"pack": PACK, "compiled": False, "game_executed": False,
              "props": [], "materials": {}}

    if not a.skip_materials:
        report["materials"] = surf.build(out, size=a.tex_size)

    for name, fn, surfprop, mass, note in MODELS:
        groups = fn()
        groups = {m: t for m, t in groups.items() if t}
        info = write_model(name, groups, out, surfaceprop=surfprop, mass=mass, note=note)
        report["props"].append(info)
        print(f"[prop] {name:18s} {len(info['parts']):2d} smd  {info['triangles']:6d} tris  "
              f"bbox {info['bbox_cm']} cm")

    if a.carry:
        names = ["mic_desk", "mic_desk_40", "mic_desk_60",
                 "mic_floor", "mic_floor_40", "mic_floor_60",
                 "demo_slogan"]
        letters = sorted(p.name for p in Path(a.carry).glob("let_*") if p.is_dir())
        done = carry(Path(a.carry), names + letters, out, report["props"])
        print(f"[carry] перенесено из v7: {len(done)} моделей")

    total = sum(p.get("triangles", 0) for p in report["props"])
    mats = set()
    for smd in (out / "modelsrc").rglob("*.smd"):
        if smd.name in ("phys.smd", "idle.smd"):
            continue
        mats.add(smd.stem.rsplit("_", 1)[0])
    report["total_triangles"] = total
    report["models"] = len(report["props"])
    blob = json.dumps(report, indent=2, ensure_ascii=False)
    if a.report:
        Path(a.report).write_text(blob + "\n", encoding="utf-8")
    print(json.dumps({"pack": PACK, "models": report["models"],
                      "materials": len(report["materials"]),
                      "triangles": total}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
