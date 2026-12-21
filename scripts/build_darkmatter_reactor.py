#!/usr/bin/env python3
"""ДМ-4 v7 — реакторный зал: куб-комната, сферическое ядро из стекла, обход.

Переработка с нуля по трём требованиям:

1. **Конструкция.** Огромный кубический зал (1600 × 1600 × 1120 юнитов,
   ~40 × 40 × 28 м) с панельными стенами, кессонным полом, балками перекрытия
   и световыми кессонами по фризу. В центре — сферическое ядро r 300 из
   четырёх вложенных оболочек: прозрачное стекло → тонированное → глубокое →
   плазма. Сферу держат: ступенчатый подиум, 6 кованых лап-захватов и верхняя
   корона на 6 лучей.
2. **Логика размещения.** Обходное кольцо r 470…560 на высоте 560 — на уровне
   экватора ядра. К кольцу ведут 4 радиальных мостика, каждый упирается в
   стену. Лестница начинается от мостика на -Y и идёт вдоль стены двумя
   маршами по 35 ступеней (подъём 8, проступь 10, итого 560 = высота кольца)
   с промежуточной площадкой-разворотом; марши стоят на тетивах, тетивы — на
   кронштейнах в стену, а не «в воздухе». Консоли стоят на кольце лицом к
   ядру, кабели от них идут по лоткам к подиуму.
3. **Материалы.** Каждый материал здесь — albedo + нормал-мапа + (для стекла)
   альфа-канал, а VMT прописывает `$translucent`/`$nocull`/`$phong`/`$envmap`
   (см. `scripts/dm_surface.py`). Никакого «серого стекла»: плотность даёт
   тинт и альфа 0.30…0.52, а не непрозрачность.

    python3 scripts/build_darkmatter_reactor.py --out /tmp/dmr
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import build_props as bp                      # noqa: E402
from build_props import (box as _box, cylinder, lathe, plate, quad,  # noqa: E402
                         smd_text, sphere, transform, tri, tube, qc_text)
import dm_surface as surf                     # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = "gr_darkmatter_reactor"
LIBDIR = surf.LIBDIR
CDMAT = surf.CDMAT
SMOOTH = 40.0

# ---- размеры зала (юниты: 1 = 1 дюйм, Z вверх, +X — «парадная» сторона) ---- #
HALF = 800.0            # половина стороны зала по внутренней плоскости
HEIGHT = 1120.0         # высота до потолка
WALL_T = 40.0           # толщина стены
FLOOR_T = 10.0
PLINTH_H = 90.0

# ---- ядро ---------------------------------------------------------------- #
CORE_Z = 560.0          # центр сферы
R_CLEAR = 300.0         # внешняя стеклянная оболочка
R_TINT = 262.0
R_DEEP = 232.0
R_PLASMA = 150.0
DAIS_R = 520.0
PED_TOP = 300.0

# ---- обход --------------------------------------------------------------- #
WALK_Z = 560.0          # верх плиты обхода = экватор ядра
WALK_IN = 470.0
WALK_OUT = 560.0
WALK_T = 14.0
RING_SECTORS = 24
BRIDGE_W = 150.0

# ---- лестница ------------------------------------------------------------ #
STEP_RISE = 8.0
STEP_TREAD = 10.0
STEPS_PER_FLIGHT = 35
STAIR_Y0 = -HALF + 20.0            # ближняя к стене кромка марша
STAIR_W = 120.0
LANDING_L = 120.0
LANDING_W = 240.0


# --------------------------------------------------------------------------- #
# мелкие помощники
# --------------------------------------------------------------------------- #

def box(size, center=(0.0, 0.0, 0.0), chamfer=None, art_faces=("+x",), scale=16.0):
    if chamfer is None:
        chamfer = min(max(0.05 * min(size), 0.6), 2.4)
    return _box(size, center, uv="box", scale=scale, art_faces=art_faces, chamfer=chamfer)


def arc_points(r, a0, a1, z, n=12, z1=None):
    """Точки дуги в плане (для труб-поручней и рёбер)."""
    pts = []
    zz1 = z if z1 is None else z1
    for i in range(n + 1):
        t = i / n
        a = math.radians(a0 + (a1 - a0) * t)
        pts.append((r * math.cos(a), r * math.sin(a), z + (zz1 - z) * t))
    return pts


def sector_slab(r0, r1, a0, a1, z, thick, seg=6):
    """Кольцевой сектор-плита (обход, площадки): верх, низ, наружная/внутренняя
    стенки и два торца. UV верхней грани — по дуге и радиусу."""
    out = []
    for i in range(seg):
        aa = a0 + (a1 - a0) * i / seg
        ab = a0 + (a1 - a0) * (i + 1) / seg
        ca, sa = math.cos(math.radians(aa)), math.sin(math.radians(aa))
        cb, sb = math.cos(math.radians(ab)), math.sin(math.radians(ab))
        p = [
            (r0 * ca, r0 * sa, z), (r1 * ca, r1 * sa, z),
            (r1 * cb, r1 * sb, z), (r0 * cb, r0 * sb, z),
        ]
        q = [(x, y, z - thick) for x, y, _ in p]
        u0, u1 = aa / 360.0 * 12, ab / 360.0 * 12
        v0, v1 = r0 / 24.0, r1 / 24.0
        out += quad(p[0], p[1], p[2], p[3], ((u0, v0), (u0, v1), (u1, v1), (u1, v0)))
        out += quad(q[3], q[2], q[1], q[0], ((u1, v0), (u1, v1), (u0, v1), (u0, v0)))
        # наружная и внутренняя стенки
        out += quad(p[1], q[1], q[2], p[2], ((u0, 0), (u0, thick / 24), (u1, thick / 24), (u1, 0)))
        out += quad(q[0], p[0], p[3], q[3], ((u0, 0), (u0, thick / 24), (u1, thick / 24), (u1, 0)))
        # торцы секции
        out += quad(q[1], p[1], p[0], q[0], ((0, 0), (0, 1), (thick / 24, 1), (thick / 24, 0)))
        out += quad(p[3], p[2], q[2], q[3], ((0, 0), (0, 1), (thick / 24, 1), (thick / 24, 0)))
    return out


def ring_tube(r, z, rad, seg=8, arc=(0.0, 360.0), n=48):
    closed = abs((arc[1] - arc[0]) - 360.0) < 1e-6
    pts = arc_points(r, arc[0], arc[1], z, n=max(8, n))
    if closed:
        pts = pts[:-1] + [pts[0]]
    return tube(pts, rad, segments=seg, caps=not closed)


def torus_band(r, z, minor, seg_major=32, seg_minor=8):
    """Пояс-тор (обручи кольца, бандажи)."""
    pts = arc_points(r, 0, 360, z, n=seg_major)[:-1] + [(r, 0, z)]
    return tube(pts, minor, segments=seg_minor, caps=False)


class Asm:
    """Набор (материал, треугольники), который можно сдвинуть/повернуть целиком."""

    __slots__ = ("items",)

    def __init__(self, items=None):
        self.items = list(items or [])

    def add(self, mat, tris):
        if tris:
            self.items.append((mat, list(tris)))
        return self

    def extend(self, other):
        self.items.extend(other.items)
        return self

    def xf(self, move=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0)):
        return Asm([(m, transform(t, move, rot)) for m, t in self.items])


# --------------------------------------------------------------------------- #
# зал
# --------------------------------------------------------------------------- #

def hall():
    a = Asm()
    # --- пол: кессоны 8×8 по 200, шов 6 ------------------------------------ #
    tile = 200.0
    for ix in range(8):
        for iy in range(8):
            cx = -HALF + tile * (ix + 0.5)
            cy = -HALF + tile * (iy + 0.5)
            a.add("dm_concrete", box((tile - 6, tile - 6, FLOOR_T),
                                     (cx, cy, -FLOOR_T / 2), chamfer=1.6, art_faces=("+z",)))
    # тёмная заливка швов (чтобы пол читался как плиты, а не как одна плоскость)
    a.add("dm_paint_dark", box((2 * HALF, 2 * HALF, 2.0), (0, 0, -FLOOR_T + 1.0), chamfer=0))

    # --- стены ------------------------------------------------------------- #
    for side in range(4):
        yaw = 90.0 * side
        wall = Asm()
        # цоколь
        wall.add("dm_paint_dark", box((2 * HALF, WALL_T, PLINTH_H),
                                      (0, HALF - WALL_T / 2, PLINTH_H / 2), chamfer=2.0))
        # поле стены: панели с рёбрами
        panel_w = 200.0
        for i in range(8):
            cx = -HALF + panel_w * (i + 0.5)
            wall.add("dm_paint", box((panel_w - 8, WALL_T - 8, HEIGHT - PLINTH_H - 120),
                                     (cx, HALF - WALL_T / 2 - 4, PLINTH_H + (HEIGHT - PLINTH_H - 120) / 2),
                                     chamfer=2.0))
            # ребро между панелями
            wall.add("dm_steel_dark", box((16, 18, HEIGHT - PLINTH_H - 120),
                                          (cx + panel_w / 2, HALF - WALL_T - 6,
                                           PLINTH_H + (HEIGHT - PLINTH_H - 120) / 2), chamfer=1.4))
        # фриз со световым кессоном
        wall.add("dm_steel", box((2 * HALF, 30, 60), (0, HALF - WALL_T + 10, HEIGHT - 90), chamfer=1.6))
        for i in range(8):
            cx = -HALF + panel_w * (i + 0.5)
            wall.add("dm_lamp", box((panel_w - 40, 10, 26), (cx, HALF - WALL_T - 4, HEIGHT - 90), chamfer=0.8))
        # верхняя кромка
        wall.add("dm_steel_dark", box((2 * HALF, 26, 34), (0, HALF - WALL_T + 6, HEIGHT - 30), chamfer=1.4))
        a.extend(wall.xf(rot=(0.0, 0.0, yaw)))

    # --- дверной проём в стене +X: 260 × 420 -------------------------------- #
    # Рама выступает в зал, в проёме — полотно гермодвери с колесом-задвижкой.
    # Иначе получалась рама, за которой глухая панель стены.
    door_w, door_h = 260.0, 420.0
    fx = HALF - WALL_T                      # 760 — внутренняя плоскость стены
    a.add("dm_steel", box((46, door_w + 96, 34), (fx - 12, 0, door_h + 17), chamfer=1.8))
    a.add("dm_steel", box((46, 34, door_h + 34), (fx - 12, door_w / 2 + 15, (door_h + 34) / 2), chamfer=1.4))
    a.add("dm_steel", box((46, 34, door_h + 34), (fx - 12, -door_w / 2 - 15, (door_h + 34) / 2), chamfer=1.4))
    # полотно, утопленное в раму, и порог
    a.add("dm_steel_dark", box((24, door_w - 10, door_h - 10), (fx + 4, 0, (door_h - 10) / 2), chamfer=2.0))
    a.add("dm_steel", box((70, door_w + 70, 12), (fx - 30, 0, 6), chamfer=1.0))
    for i in range(3):                      # рёбра жёсткости полотна
        a.add("dm_steel", box((10, door_w - 46, 14), (fx - 10, 0, 90 + 130 * i), chamfer=0.8))
    # колесо-задвижка на полотне
    a.add("dm_brass", transform(torus_band(56.0, 0.0, 8.0, 28, 8), (fx - 16, 0, 210), (0, 90, 0)))
    a.add("dm_brass", transform(cylinder(16.0, 46.0, (0, 0, 0), segments=14), (fx - 20, 0, 210), (0, 90, 0)))
    for i in range(4):                      # четыре спицы колеса в плоскости YZ
        ang = 45.0 + 90.0 * i
        a.add("dm_brass", transform(box((7, 112, 12), (0, 0, 0), chamfer=0.6),
                                    (fx - 18, 0, 210), (ang, 0, 0)))

    # --- потолок: балки по X и Y + центральное кольцо ----------------------- #
    a.add("dm_paint_dark", box((2 * HALF, 2 * HALF, 16), (0, 0, HEIGHT + 8), chamfer=2.0))
    for i in range(7):
        c = -HALF + 200.0 * (i + 1)
        a.add("dm_steel", box((2 * HALF - 40, 26, 44), (0, c, HEIGHT - 22), chamfer=1.6))
        a.add("dm_steel", box((26, 2 * HALF - 40, 44), (c, 0, HEIGHT - 22), chamfer=1.6))
    a.add("dm_steel_dark", torus_band(420.0, HEIGHT - 40.0, 22.0, seg_major=32, seg_minor=8))

    # --- четыре настенных щита с кабельными лотками ------------------------- #
    for az in (45.0, 135.0, 225.0, 315.0):
        x = (HALF - 44) * math.cos(math.radians(az))
        y = (HALF - 44) * math.sin(math.radians(az))
        yaw = az + 180.0
        cab = Asm()
        cab.add("dm_steel_dark", box((70, 120, 180), (0, 0, 300), chamfer=1.6))
        cab.add("dm_paint_red", box((12, 90, 120), (36, 0, 300), chamfer=1.0))
        cab.add("dm_copper", box((10, 60, 8), (40, 0, 250), chamfer=0.8))
        cab.add("dm_copper", box((10, 60, 8), (40, 0, 330), chamfer=0.8))
        # лоток вниз по стене
        cab.add("dm_steel", box((80, 26, 40), (60, 0, 10), chamfer=1.0))
        a.extend(cab.xf(move=(x, y, 0.0), rot=(0.0, 0.0, yaw)))
        # лоток по полу от щита к подиуму: длина = расстояние до ступени подиума
        dist = math.hypot(x, y) - (DAIS_R + 20.0)
        ux, uy = x / math.hypot(x, y), y / math.hypot(x, y)
        # строим вдоль +X и поворачиваем по азимуту щита
        tray = transform(box((dist, 46.0, 16.0), (dist / 2, 0, 12), chamfer=1.2),
                         (ux * (DAIS_R + 20.0), uy * (DAIS_R + 20.0), 0.0),
                         (0, 0, math.degrees(math.atan2(uy, ux))))
        a.add("dm_steel", tray)
    return a


# --------------------------------------------------------------------------- #
# ядро
# --------------------------------------------------------------------------- #

def core():
    a = Asm()
    # --- подиум: три ступени + стальная настилка --------------------------- #
    prof = [(0.0, 0.0), (DAIS_R + 60, 0.0), (DAIS_R + 60, 34.0), (DAIS_R + 20, 34.0),
            (DAIS_R + 20, 68.0), (DAIS_R - 20, 68.0), (DAIS_R - 20, 102.0),
            (DAIS_R - 100, 102.0), (DAIS_R - 100, 120.0), (0.0, 120.0)]
    a.add("dm_concrete", lathe(prof, segments=64))
    a.add("dm_brass", torus_band(DAIS_R + 40, 34.5, 4.0, 48, 8))
    a.add("dm_brass", torus_band(DAIS_R, 68.5, 4.0, 48, 8))
    a.add("dm_steel", lathe([(0.0, 120.0), (DAIS_R - 100, 120.0), (DAIS_R - 100, 132.0), (0.0, 132.0)],
                            segments=64))
    # решётка настилки: восемь спиц и два обруча
    for i in range(8):
        ang = 45.0 * i
        r0, r1 = 150.0, DAIS_R - 110
        x0, y0 = r0 * math.cos(math.radians(ang)), r0 * math.sin(math.radians(ang))
        x1, y1 = r1 * math.cos(math.radians(ang)), r1 * math.sin(math.radians(ang))
        a.add("dm_steel_dark", tube([(x0, y0, 133.0), (x1, y1, 133.0)], 12.0, segments=8))
    for rr in (230.0, 330.0):
        a.add("dm_steel_dark", torus_band(rr, 133.0, 12.0, 40, 8))

    # --- тумба под сферу --------------------------------------------------- #
    ped = [(0.0, 132.0), (210.0, 132.0), (210.0, 150.0), (180.0, 168.0),
           (150.0, 210.0), (140.0, 260.0), (168.0, 292.0), (158.0, PED_TOP)]
    a.add("dm_steel", lathe(ped, segments=48))
    a.add("dm_brass", torus_band(168.0, 292.0, 5.0, 40, 8))
    for i in range(12):
        ang = 30.0 * i
        x, y = 196.0 * math.cos(math.radians(ang)), 196.0 * math.sin(math.radians(ang))
        a.add("dm_steel_dark", box((22, 22, 40), (x, y, 160.0), chamfer=1.4))

    # --- шесть лап-захватов ------------------------------------------------ #
    for i in range(6):
        ang = 60.0 * i
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        pts = [(150 * ca, 150 * sa, 150.0),
               (232 * ca, 232 * sa, 232.0),
               (288 * ca, 288 * sa, 360.0),
               (300 * ca, 300 * sa, 470.0)]
        a.add("dm_steel", tube(pts, 17.0, segments=10, taper=0.86))
        # подушка захвата — по касательной к сфере
        a.add("dm_steel_dark", box((46, 46, 26), (302 * ca, 302 * sa, 470.0), chamfer=1.6))
        a.add("dm_copper", box((26, 26, 12), (322 * ca, 322 * sa, 470.0), chamfer=1.0))
        # болты на подушке
        for sx, sy in ((-12, -12), (12, -12), (-12, 12), (12, 12)):
            a.add("dm_brass", cylinder(3.4, 6.0, (302 * ca + sx, 302 * sa + sy, 486.0), segments=8))

    # --- четыре стеклянные оболочки ---------------------------------------- #
    layers = [
        ("dm_glass_clear", R_CLEAR, 48, 24),
        ("dm_glass_tint", R_TINT, 44, 22),
        ("dm_glass_deep", R_DEEP, 40, 20),
    ]
    for mat, r, seg, rings in layers:
        a.add(mat, sphere(r, (0, 0, CORE_Z), segments=seg, rings=rings,
                          uv_scale=3.0))
    a.add("dm_plasma", sphere(R_PLASMA, (0, 0, CORE_Z), segments=36, rings=18, uv_scale=2.0))
    # матовый экваториальный пояс между тонированной и прозрачной оболочками:
    # четвёртый стеклянный материал в наборе, читается как смотровая лента
    r_frost = (R_TINT + R_CLEAR) * 0.5 + 6.0
    prof_frost = []
    for k in range(15):
        th = math.radians(66.0 + 48.0 * k / 14)
        prof_frost.append((r_frost * math.sin(th), CORE_Z + r_frost * math.cos(th)))
    a.add("dm_glass_frost", lathe(prof_frost, segments=48))

    # --- каркас: 12 меридиан + 3 обруча ------------------------------------ #
    for i in range(12):
        ang = 30.0 * i
        pts = []
        for k in range(17):
            t = k / 16
            phi = math.radians(8 + 164 * t)
            r = (R_CLEAR + 5) * math.sin(phi)
            z = CORE_Z + (R_CLEAR + 5) * math.cos(phi)
            pts.append((r * math.cos(math.radians(ang)), r * math.sin(math.radians(ang)), z))
        a.add("dm_steel", tube(pts, 7.0, segments=8))
    for dz in (-150.0, 0.0, 150.0):
        rr = math.sqrt(max((R_CLEAR + 5) ** 2 - dz ** 2, 1.0))
        a.add("dm_steel", torus_band(rr, CORE_Z + dz, 7.0, 48, 8))

    # --- корона: ступица, 6 лучей, эмиттеры --------------------------------- #
    a.add("dm_steel", lathe([(0.0, 900.0), (120.0, 900.0), (132.0, 930.0),
                             (110.0, 980.0), (0.0, 980.0)], segments=32))
    a.add("dm_lamp", torus_band(126.0, 905.0, 7.0, 32, 8))
    for i in range(6):
        ang = 60.0 * i + 30.0
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        pts = [(110 * ca, 110 * sa, 960.0),
               (250 * ca, 250 * sa, 900.0),
               (300 * ca, 300 * sa, 800.0),
               (290 * ca, 290 * sa, 700.0)]
        a.add("dm_steel", tube(pts, 14.0, segments=10, taper=0.9))
        a.add("dm_copper", lathe([(0.0, 0.0), (38.0, 0.0), (30.0, 34.0), (16.0, 46.0), (0.0, 46.0)],
                                 segments=24, center=(290 * ca, 290 * sa, 640.0)))
        a.add("dm_plasma", sphere(20.0, (290 * ca, 290 * sa, 626.0), segments=16, rings=8))
    # подвес к потолку: штанга входит в потолочную плиту, а не висит в воздухе
    for i in range(3):
        ang = 120.0 * i + 60.0
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        a.add("dm_steel_dark", tube([(90 * ca, 90 * sa, 978.0), (90 * ca, 90 * sa, HEIGHT + 12.0)],
                                    9.0, segments=8))
        # анкерная плита на потолке + хомут под ней
        a.add("dm_steel", box((66, 66, 10), (90 * ca, 90 * sa, HEIGHT - 5.0), chamfer=1.2))
        a.add("dm_steel", box((34, 34, 12), (90 * ca, 90 * sa, HEIGHT - 16.0), chamfer=1.0))
    return a


# --------------------------------------------------------------------------- #
# обход, мостики, лестница
# --------------------------------------------------------------------------- #

def railing(r, z, a0, a1, posts, height=110.0, mat="dm_steel"):
    a = Asm()
    for i in range(posts + 1):
        ang = a0 + (a1 - a0) * i / posts
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        a.add(mat, cylinder(6.5, height, (r * ca, r * sa, z + height / 2), segments=8))
    for hz in (z + height - 6.0, z + height * 0.55):
        a.add(mat, ring_tube(r, hz, 6.0, seg=8, arc=(a0, a1), n=max(12, posts * 2)))
    # отбортовка
    a.add("dm_steel_dark", ring_tube(r, z + 5.0, 5.0, seg=6, arc=(a0, a1), n=max(12, posts * 2)))
    return a


def stair_flight(x_top, z_top, steps, y0, y1, mat="dm_steel"):
    """Прямой марш вдоль X: ступени + тетивы + ограждение.

    `x_top` — кромка верхней ступени, марш идёт в -X; `y0..y1` — ширина.
    """
    a = Asm()
    for i in range(steps):
        z = z_top - STEP_RISE * (i + 1)
        x = x_top - STEP_TREAD * (i + 1)
        # проступь
        a.add("dm_ribbed", box((STEP_TREAD + 3, y1 - y0, 7), (x + STEP_TREAD / 2, (y0 + y1) / 2, z + 3.5),
                               chamfer=0.9))
        # подступёнок
        a.add("dm_steel_dark", box((5, y1 - y0 - 6, STEP_RISE), (x + STEP_TREAD - 2.5, (y0 + y1) / 2,
                                                               z + STEP_RISE / 2), chamfer=0.6))
    # тетивы (наклонные балки по бокам)
    run = STEP_TREAD * steps
    drop = STEP_RISE * steps
    ang = math.degrees(math.atan2(drop, run))
    length = math.hypot(run, drop)
    for yy in (y0 - 6.0, y1 + 6.0):
        a.add("dm_steel", transform(box((length, 12, 46), (0, 0, 0), chamfer=1.4),
                                    (x_top - run / 2, yy, z_top - drop / 2 - 18), (0, -ang, 0)))
    # ограждение вдоль марша
    n_posts = max(3, steps // 4)
    for i in range(n_posts + 1):
        t = i / n_posts
        x = x_top - run * t
        z = z_top - drop * t
        for yy in (y0 - 6.0, y1 + 6.0):
            a.add("dm_steel", cylinder(5.5, 104, (x, yy, z + 52), segments=8))
        a.add("dm_steel", tube([(x, y0 - 6.0, z + 102), (x, y1 + 6.0, z + 102)], 5.0, segments=6))
    for yy in (y0 - 6.0, y1 + 6.0):
        a.add("dm_steel", tube([(x_top, yy, z_top + 102), (x_top - run, yy, z_top - drop + 102)],
                               5.5, segments=6))
    return a


def gantry():
    a = Asm()
    # --- кольцо обхода: 24 сектора с зазорами ------------------------------ #
    gap = 1.2
    for i in range(RING_SECTORS):
        a0 = 360.0 * i / RING_SECTORS + gap / 2
        a1 = 360.0 * (i + 1) / RING_SECTORS - gap / 2
        a.add("dm_ribbed", sector_slab(WALK_IN, WALK_OUT, a0, a1, WALK_Z, WALK_T, seg=4))
    a.add("dm_steel", ring_tube(WALK_OUT - 6.0, WALK_Z - WALK_T - 16.0, 13.0, seg=8, n=64))
    a.add("dm_steel", ring_tube(WALK_IN + 6.0, WALK_Z - WALK_T - 16.0, 13.0, seg=8, n=48))
    # поперечные рёбра под настилом
    for i in range(RING_SECTORS):
        ang = 360.0 * i / RING_SECTORS
        ca, sa = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        a.add("dm_steel_dark", transform(box((WALK_OUT - WALK_IN, 14, 16), (0, 0, 0), chamfer=1.0),
                                         ((WALK_IN + WALK_OUT) / 2 * ca, (WALK_IN + WALK_OUT) / 2 * sa,
                                          WALK_Z - WALK_T - 10), (0, 0, ang)))
    # ограждение: наружное кольцо целиком, внутреннее — с проёмами у мостиков
    a.extend(railing(WALK_OUT - 12.0, WALK_Z, 0.0, 360.0, 36))
    for a0, a1 in ((20.0, 70.0), (110.0, 160.0), (200.0, 250.0), (290.0, 340.0)):
        a.extend(railing(WALK_IN + 12.0, WALK_Z, a0, a1, 5, height=100.0))

    # --- четыре мостика к стенам ------------------------------------------- #
    for az in (0.0, 90.0, 180.0, 270.0):
        ca, sa = math.cos(math.radians(az)), math.sin(math.radians(az))
        br = Asm()
        ln = HALF - WALK_OUT + 10.0
        br.add("dm_ribbed", box((ln, BRIDGE_W, WALK_T), (WALK_OUT + ln / 2 - 10, 0, WALK_Z - WALK_T / 2),
                                chamfer=1.2, art_faces=("+z",)))
        for side in (-1, 1):
            br.add("dm_steel", box((ln, 12, 40), (WALK_OUT + ln / 2 - 10, side * (BRIDGE_W / 2 - 6),
                                                  WALK_Z - WALK_T - 20), chamfer=1.2))
        # опора мостика на стену
        br.add("dm_steel_dark", box((40, BRIDGE_W + 30, 120), (HALF - 50, 0, WALK_Z - 90), chamfer=1.6))
        br.add("dm_steel", box((150, 16, 16), (HALF - 90, 0, WALK_Z - 150), chamfer=1.0))
        a.extend(br.xf(rot=(0.0, 0.0, az)))

    # --- лестница вдоль стены -Y ------------------------------------------- #
    y_outer, y_inner = -HALF + 20.0, -HALF + 20.0 + STAIR_W
    f1 = stair_flight(75.0, WALK_Z, STEPS_PER_FLIGHT, y_outer, y_inner)
    a.extend(f1)
    # промежуточная площадка
    land_x = 75.0 - STEP_TREAD * STEPS_PER_FLIGHT - LANDING_L / 2
    land_z = WALK_Z - STEP_RISE * STEPS_PER_FLIGHT
    a.add("dm_ribbed", box((LANDING_L, LANDING_W, 8), (land_x, y_outer + LANDING_W / 2, land_z - 4),
                           chamfer=1.2, art_faces=("+z",)))
    a.add("dm_steel", box((LANDING_L, LANDING_W, 34), (land_x, y_outer + LANDING_W / 2, land_z - 26),
                          chamfer=1.4))
    # ограждение площадки (три стороны, четвёртая — марши)
    for (bx, by, bz, sx, sy) in (
        (land_x, y_outer + 6, land_z + 55, LANDING_L, 10),
        (land_x, y_outer + LANDING_W - 6, land_z + 55, LANDING_L, 10),
        (land_x - LANDING_L / 2 + 5, y_outer + LANDING_W / 2, land_z + 55, 10, LANDING_W),
    ):
        a.add("dm_steel", box((sx, sy, 150), (bx, by, land_z + 75), chamfer=1.0))
    # второй марш: обратно к -X, на 120 смещён по Y
    y2_0, y2_1 = y_inner, y_inner + STAIR_W
    f2 = stair_flight(land_x - LANDING_L / 2, land_z, STEPS_PER_FLIGHT, y2_0, y2_1)
    a.extend(f2)
    # опорные кронштейны маршей в стену
    for i in range(5):
        x = 40.0 - 160.0 * i
        a.add("dm_steel_dark", box((70, 26, 18), (x, y_outer - 6, WALK_Z - 60 - 100 * i), chamfer=1.0))
    for i in range(4):
        x = -80.0 - 140.0 * i
        a.add("dm_steel_dark", box((60, 26, 18), (x, y_inner + STAIR_W + 6, 400 - 90 * i), chamfer=1.0))

    # --- консоли на обходе -------------------------------------------------- #
    for az in (135.0, 180.0, 225.0):
        con = console()
        r = (WALK_IN + WALK_OUT) / 2
        x, y = r * math.cos(math.radians(az)), r * math.sin(math.radians(az))
        a.extend(con.xf(move=(x, y, WALK_Z), rot=(0.0, 0.0, az + 180.0)))
    return a


def console():
    a = Asm()
    a.add("dm_steel_dark", box((90, 150, 12), (0, 0, 6), chamfer=1.2))
    a.add("dm_paint", box((80, 140, 40), (0, 0, 32), chamfer=1.6))
    a.add("dm_paint_dark", box((76, 130, 6), (0, 0, 55), chamfer=0.8))
    # корпус экрана
    a.add("dm_steel", box((30, 130, 66), (-22, 0, 90), chamfer=1.4))
    a.add("dm_glass_deep", box((6, 112, 50), (4, 0, 92), chamfer=0.6))
    a.add("dm_lamp", box((4, 100, 4), (6, 0, 112), chamfer=0.4))
    # кнопки и тумблеры
    for i in range(6):
        a.add("dm_brass", cylinder(3.2, 5.0, (10, -50 + 20 * i, 60), segments=8))
    a.add("dm_copper", box((10, 40, 4), (12, 40, 58), chamfer=0.6))
    # кабельный ввод
    a.add("dm_steel_dark", box((20, 20, 20), (36, -50, 10), chamfer=1.0))
    return a


# --------------------------------------------------------------------------- #
# сборка моделей
# --------------------------------------------------------------------------- #

def write_prop(name, asm, surfaceprop="metal", mass=2000, flags=(), note=""):
    modelsrc = os.path.join(OUT_ROOT, "modelsrc", "gr", "props", name)
    os.makedirs(modelsrc, exist_ok=True)
    groups = {}
    for mat, tris in asm.items:
        groups.setdefault(mat, []).extend(tris)
    parts, written, allp = [], [], []
    for mat, tris in groups.items():
        if SMOOTH > 0:
            tris = bp.smooth_normals(tris, SMOOTH)
        fname = f"{name}_{mat.replace('dm_', '')}.smd"
        with open(os.path.join(modelsrc, fname), "w", encoding="utf-8", newline="\n") as fh:
            fh.write(smd_text(tris, mat))
        parts.append((mat, fname))
        written.append({"material": mat, "smd": fname, "triangles": len(tris)})
        allp.extend(p for t in tris for p in t[:3])
    lo = [min(p[i] for p in allp) for i in range(3)]
    hi = [max(p[i] for p in allp) for i in range(3)]
    size = [hi[i] - lo[i] for i in range(3)]
    # ставим модель на z = 0 (сдвиг по уже записанным SMD)
    if abs(lo[2]) > 1e-6:
        shift = -lo[2]
        for mat, fname in parts:
            path = os.path.join(modelsrc, fname)
            lines = open(path, encoding="utf-8").read().splitlines()
            out = []
            for ln in lines:
                ps = ln.split()
                if len(ps) >= 9 and ps[0].isdigit():
                    ps[3] = f"{float(ps[3]) + shift:.6f}"
                    out.append("\t".join(ps) if "\t" in ln else " ".join(ps))
                else:
                    out.append(ln)
            open(path, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")

    # физика: бокс-халл
    cx = [(lo[i] + hi[i]) / 2 for i in range(3)]
    cx[2] = (0.0 + (hi[2] - lo[2])) / 2
    with open(os.path.join(modelsrc, "phys.smd"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(smd_text(box((size[0], size[1], size[2]), (cx[0], cx[1], cx[2]),
                              chamfer=0.0, art_faces=()), f"{name}_phys"))
    with open(os.path.join(modelsrc, "idle.smd"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(smd_text([], f"{name}_idle"))

    modelname = f"gr/props/{name}/{name}.mdl"
    qc = qc_text(name, modelname, parts, CDMAT, surfaceprop, mass=mass, solid=True,
                 collision=True, extra=list(flags))
    with open(os.path.join(modelsrc, f"{name}.qc"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(qc)
    return {"name": name, "qc": os.path.join(modelsrc, f"{name}.qc"), "modelname": modelname,
            "note": note, "parts": written,
            "bbox_units": [round(v, 1) for v in size],
            "bbox_cm": [round(v * 2.54, 1) for v in size],
            "triangles": sum(w["triangles"] for w in written)}


def main(argv=None):
    global OUT_ROOT, SMOOTH
    ap = argparse.ArgumentParser(description="ДМ-4 v7: зал и сферическое ядро реактора")
    ap.add_argument("--out", default="/tmp/dmr")
    ap.add_argument("--smooth-angle", type=float, default=40.0)
    ap.add_argument("--report")
    ap.add_argument("--tex-size", type=int, default=512)
    ap.add_argument("--skip-materials", action="store_true")
    args = ap.parse_args(argv)

    SMOOTH = args.smooth_angle
    OUT_ROOT = os.path.join(args.out, PACK)
    os.makedirs(OUT_ROOT, exist_ok=True)

    report = {"pack": PACK, "compiled": False, "game_executed": False,
              "materials": {}, "props": [], "layout": {}}
    if not args.skip_materials:
        report["materials"] = surf.build(OUT_ROOT, size=args.tex_size)
        print(f"[materials] {len(report['materials'])} vmt/vtf")

    jobs = [
        ("dm_reactor_hall", hall(), "concrete", 40000, (),
         "куб-зал 1600×1600×1120: кессонный пол, панельные стены, фриз со светом, балки перекрытия, дверной проём"),
        ("dm_reactor_core", core(), "glass", 12000, (),
         "сферическое ядро: 3 стеклянные оболочки + плазма, каркас из 12 меридиан и 3 обручей, подиум, 6 лап, корона"),
        ("dm_reactor_gantry", gantry(), "metal", 20000, ("$mostlyopaque",),
         "обход r 470…560 на z 560, 4 мостика к стенам, лестница 2×35 ступеней с площадкой, 3 консоли"),
        ("dm_reactor_console", console(), "metal", 300, ("$mostlyopaque",),
         "консоль оператора: стол, экран под стеклом, кнопки, кабельный ввод"),
    ]
    for name, asm, surfprop, mass, flags, note in jobs:
        info = write_prop(name, asm, surfaceprop=surfprop, mass=mass, flags=flags, note=note)
        report["props"].append(info)
        print(f"[prop] {info['name']:20s} {len(info['parts']):2d} smd  {info['triangles']:6d} tris  "
              f"bbox {info['bbox_units']} in")

    report["layout"] = {
        "hall": {"interior_x": [-HALF, HALF], "interior_y": [-HALF, HALF], "height": HEIGHT,
                 "wall_thickness": WALL_T, "floor_tiles": 64, "note": "кессоны 200×200 со швом 6"},
        "core": {"center_z": CORE_Z, "radii": [R_CLEAR, R_TINT, R_DEEP, R_PLASMA],
                 "dais_radius": DAIS_R, "pedestal_top": PED_TOP,
                 "note": "лапы цепляют сферу на z 470 по касательной, корона держит верх"},
        "gantry": {"walk_z": WALK_Z, "walk_radii": [WALK_IN, WALK_OUT], "sectors": RING_SECTORS,
                   "bridges_at_deg": [0, 90, 180, 270],
                   "stair": {"rise": STEP_RISE, "tread": STEP_TREAD, "steps_per_flight": STEPS_PER_FLIGHT,
                             "flights": 2, "landing": [LANDING_L, LANDING_W],
                             "note": "два марша по 35 ступеней вдоль стены -Y, площадка-разворот"}},
        "consoles": {"on_gantry_at_deg": [135, 180, 225], "facing": "к ядру"},
    }
    blob = json.dumps(report, indent=2, ensure_ascii=False)
    if args.report:
        with open(args.report, "w", encoding="utf-8") as fh:
            fh.write(blob + "\n")
    print(json.dumps({"pack": PACK, "props": len(report["props"]),
                      "materials": len(report["materials"]),
                      "triangles": sum(p["triangles"] for p in report["props"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
