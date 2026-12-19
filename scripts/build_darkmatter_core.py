#!/usr/bin/env python3
"""ДМ-4 — dark-matter core installation (Source static props).

A large set piece: a suspended sphere of dark matter held by three containment
rings, a cradle below and an emitter crown above, ringed by four pylons with
servos, hydraulics, junction boxes and cable runs, four articulated emitter
pods, control consoles, coolant tanks, piping and a stepped deck.

Geometry is generated here (no external meshes); textures come from
scripts/build_darkmatter_art.py.  Nothing is compiled: the tree is for
StudioMDL.

    python3 scripts/build_darkmatter_core.py --out /tmp/dm

Props
    dm_core_rig      the whole installation
    dm_emitter_pod   one articulated containment emitter (repeatable)
    dm_console_main  double-screen operator console (repeatable)
    dm_console_side  small single-screen console (repeatable)
    dm_cable_run     floor cable bundle, 96 units (repeatable)
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import build_props as bp                     # noqa: E402  (primitives + writers)
from build_props import (box as _bp_box, cylinder, lathe, plate, sphere,  # noqa: E402
                         transform, tri, quad, smd_text, qc_text, build_materials)

# Every plain box in this set piece gets a 45-degree bevel: welded steel frames,
# racks and consoles have a broken edge, and the bevel catches a highlight,
# which is most of what separates "real hardware" from "CG boxes".  Set
# CHAMFER = 0 to build the old crisp-edge version.
CHAMFER = 0.9


def box(size, center=(0.0, 0.0, 0.0), uv="box", scale=16.0, art_faces=("+x",),
        chamfer=None):
    """Bevel width follows the part: ~5 % of the smallest dimension, clamped to
    0.7–3.0 units (1.8–7.6 cm).  Small brackets keep a fine edge, the 40-unit
    gantry beams get a visible 2-unit bevel."""
    if chamfer is None:
        chamfer = min(max(0.05 * min(size), 0.7), 3.0)
    return _bp_box(size, center, uv=uv, scale=scale, art_faces=art_faces,
                   chamfer=chamfer)

HERE = os.path.dirname(os.path.abspath(__file__))
PACK = "gr_darkmatter_core"
SMOOTH_ANGLE = 40.0        # set from --smooth-angle: 0 disables smoothing
LIBDIR = "darkmatter"
CDMAT = f"models/gr/props/{LIBDIR}/"

# ---- master dimensions (Source units, 1 unit = 1 inch, Z up, +X = front) --- #
DECK_TOP = 34.0
DECK_SURFACE = 36.0        # grating level: everything on the deck stands on this
TRAY_AZIMUTHS = (90.0, 180.0, 270.0)   # radial cable trays, one per quadrant, never in front
SERVICE_R = 205.0          # outer end of the trays (walkway 205…228 stays clear)
CONSOLE_AZ = (-20.0, 20.0)
CONSOLE_R = 190.0
SPH_Z = 330.0
SPH_R = 74.0
CAGE_R = 108.0
RING_R = 132.0
PYLON_R = 196.0
PYLON_TOP = 470.0
GANTRY_Z = 500.0
CROWN_Z = 578.0
POD_R = 186.0

# --------------------------------------------------------------------------- #
# assemblies
# --------------------------------------------------------------------------- #


# --------------------------------------------------------------------------- #
# placement helpers: everything that stands on the deck is positioned by
# azimuth + radius and turned so that its face points where it must.
# --------------------------------------------------------------------------- #

DECK_R = 252.0            # octagon vertex radius of the deck plate
DECK_FACE_R = DECK_R * math.cos(math.radians(22.5))   # 232.9 — flats, not vertices
CELL_CLEAR = 166.0        # nothing may stand inside the glass cell footprint (162)

RING_R_RAIL = 240.0
RING_R_WALK = 228.0       # inner edge of the walkway along the railing
RING_R_SERVICE = 205.0    # service furniture (trays, boxes, tanks, posts)


def _az_xy(az_deg, r):
    a = math.radians(az_deg)
    return (r * math.cos(a), r * math.sin(a))


def place(asm, az_deg, r, face_inward=True, extra_yaw=0.0, z=0.0):
    """Put an assembly (built at the origin facing +X) on the deck ring.

    `face_inward=True` turns its +X face toward the core, which is how a console,
    terminal or junction box is actually installed: the operator stands behind it,
    looking at the installation."""
    yaw = az_deg + (180.0 if face_inward else 0.0) + extra_yaw
    x, y = _az_xy(az_deg, r)
    return asm.xf(move=(x, y, z), rot=(0.0, 0.0, yaw))


class Asm:
    """A bag of (material, triangles) pairs that can be moved as a unit."""

    __slots__ = ("items",)

    def __init__(self, items=None):
        self.items = list(items or [])

    def add(self, mat, tris):
        if tris:
            self.items.append((mat, tris))
        return self

    def extend(self, other):
        self.items.extend(other.items)
        return self

    def xf(self, move=(0.0, 0.0, 0.0), rot=(0.0, 0.0, 0.0)):
        return Asm([(m, transform(t, move, rot)) for m, t in self.items])

    def mirror_y(self):
        return self


# --------------------------------------------------------------------------- #
# extra primitives
# --------------------------------------------------------------------------- #

def torus_arc(major, minor, u0=0.0, u1=360.0, seg_u=32, seg_v=10, center=(0, 0, 0),
              caps=True, smooth=True):
    """Torus / torus arc lying in the XY plane (axis Z); angles in degrees."""
    cx, cy, cz = center
    a0, a1 = math.radians(u0), math.radians(u1)
    closed = abs((u1 - u0) - 360.0) < 1e-6
    n_u = seg_u if closed else seg_u
    ring_pts = []
    for j in range(seg_v):
        v = math.tau * j / seg_v
        cv, sv = math.cos(v), math.sin(v)
        row = []
        for i in range(n_u + (0 if closed else 1)):
            u = a0 + (a1 - a0) * i / n_u
            cu, su = math.cos(u), math.sin(u)
            rr = major + minor * cv
            row.append(((cx + rr * cu, cy + rr * su, cz + minor * sv),
                        (cv * cu, cv * su, sv) if smooth else (0.0, 0.0, 1.0)))
        ring_pts.append(row)
    tris = []
    for j in range(seg_v):
        j2 = (j + 1) % seg_v
        row_a, row_b = ring_pts[j], ring_pts[j2]
        n = len(row_a) - (0 if closed else 1)
        for i in range(n):
            i2 = (i + 1) % len(row_a) if closed else i + 1
            pa, na = row_a[i]
            pb, nb = row_a[i2]
            pc, nc = row_b[i2]
            pd, nd = row_b[i]
            uvs = ((i / n_u, j / seg_v), ((i + 1) / n_u, j / seg_v),
                   ((i + 1) / n_u, (j + 1) / seg_v), (i / n_u, (j + 1) / seg_v))
            tris.append((pa, pb, pc, uvs[0], uvs[1], uvs[2], (na, nb, nc)))
            tris.append((pa, pc, pd, uvs[0], uvs[2], uvs[3], (na, nc, nd)))
    if caps and not closed:
        for u_end, flip in ((a0, True), (a1, False)):
            cu, su = math.cos(u_end), math.sin(u_end)
            ctr = (cx + major * cu, cy + major * su, cz)
            for j in range(seg_v):
                v0 = math.tau * j / seg_v
                v1 = math.tau * (j + 1) / seg_v
                p0 = (cx + (major + minor * math.cos(v0)) * cu,
                      cy + (major + minor * math.cos(v0)) * su,
                      cz + minor * math.sin(v0))
                p1 = (cx + (major + minor * math.cos(v1)) * cu,
                      cy + (major + minor * math.cos(v1)) * su,
                      cz + minor * math.sin(v1))
                nrm = (-su, cu, 0.0) if flip else (su, -cu, 0.0)
                uvw = ((0.5, 0.5), (0.5, 0.5), (0.5, 0.5))
                if flip:
                    tris.append((ctr, p1, p0, uvw[0], uvw[1], uvw[2], nrm))
                else:
                    tris.append((ctr, p0, p1, uvw[0], uvw[1], uvw[2], nrm))
    return tris


def lathe_smooth(profile, segments=24, center=(0, 0, 0), caps=True, uv_scale=16.0):
    """Revolve a (radius, z) profile around Z with per-vertex normals."""
    cx, cy, cz = center
    pts = [(float(r), float(z)) for r, z in profile]
    if len(pts) < 2:
        return []
    seg_n = []
    lens = [0.0]
    for i in range(len(pts) - 1):
        (r0, z0), (r1, z1) = pts[i], pts[i + 1]
        dr, dz = r1 - r0, z1 - z0
        ln = math.hypot(dr, dz) or 1.0
        seg_n.append((dz / ln, -dr / ln))
        lens.append(lens[-1] + ln)

    def vnorm(i):
        if i == 0:
            return seg_n[0]
        if i >= len(seg_n):
            return seg_n[-1]
        n0, n1 = seg_n[i - 1], seg_n[i]
        n = ((n0[0] + n1[0]) / 2, (n0[1] + n1[1]) / 2)
        ln = math.hypot(*n) or 1.0
        return (n[0] / ln, n[1] / ln)

    tris = []
    for i in range(len(pts) - 1):
        (r0, z0), (r1, z1) = pts[i], pts[i + 1]
        if r0 < 1e-9 and r1 < 1e-9:
            continue
        n0p, n1p = vnorm(i), vnorm(i + 1)
        v0, v1 = lens[i] / uv_scale, lens[i + 1] / uv_scale
        for si in range(segments):
            a0 = math.tau * si / segments
            a1 = math.tau * (si + 1) / segments
            ca0, sa0 = math.cos(a0), math.sin(a0)
            ca1, sa1 = math.cos(a1), math.sin(a1)
            p00 = (cx + r0 * ca0, cy + r0 * sa0, cz + z0)
            p01 = (cx + r0 * ca1, cy + r0 * sa1, cz + z0)
            p11 = (cx + r1 * ca1, cy + r1 * sa1, cz + z1)
            p10 = (cx + r1 * ca0, cy + r1 * sa0, cz + z1)
            n00 = (n0p[0] * ca0, n0p[0] * sa0, n0p[1])
            n01 = (n0p[0] * ca1, n0p[0] * sa1, n0p[1])
            n11 = (n1p[0] * ca1, n1p[0] * sa1, n1p[1])
            n10 = (n1p[0] * ca0, n1p[0] * sa0, n1p[1])
            u0 = math.tau * r0 * si / segments / uv_scale
            u0b = math.tau * r0 * (si + 1) / segments / uv_scale
            u1 = math.tau * r1 * si / segments / uv_scale
            u1b = math.tau * r1 * (si + 1) / segments / uv_scale
            if r0 < 1e-9:
                tris.append((p00, p11, p10, (0.0, v0), (u1b, v1), (u1, v1), (n00, n11, n10)))
            elif r1 < 1e-9:
                tris.append((p00, p01, p10, (u0, v0), (u0b, v0), (0.0, v1), (n00, n01, n11)))
            else:
                tris.append((p00, p01, p11, (u0, v0), (u0b, v0), (u1b, v1), (n00, n01, n11)))
                tris.append((p00, p11, p10, (u0, v0), (u1b, v1), (u1, v1), (n00, n11, n10)))
    if caps:
        for idx, flip in ((0, True), (len(pts) - 1, False)):
            r, z = pts[idx]
            if r < 1e-9:
                continue
            ctr = (cx, cy, cz + z)
            nrm = (0.0, 0.0, -1.0 if flip else 1.0)
            for si in range(segments):
                a0 = math.tau * si / segments
                a1 = math.tau * (si + 1) / segments
                p0 = (cx + r * math.cos(a0), cy + r * math.sin(a0), cz + z)
                p1 = (cx + r * math.cos(a1), cy + r * math.sin(a1), cz + z)
                uvw = ((0.5, 0.5), (0.5, 0.5), (0.5, 0.5))
                if flip:
                    tris += tri(ctr, p1, p0, uvw)
                else:
                    tris += tri(ctr, p0, p1, uvw)
    return tris


def _aim(p0, p1):
    """Euler (deg) that maps +Z onto p1-p0, plus the length."""
    dx, dy, dz = (p1[0] - p0[0], p1[1] - p0[1], p1[2] - p0[2])
    L = math.sqrt(dx * dx + dy * dy + dz * dz) or 1e-6
    ay = math.degrees(math.acos(max(-1.0, min(1.0, dz / L))))
    az = math.degrees(math.atan2(dy, dx))
    return (0.0, ay, az), L


def strut(p0, p1, r0, r1=None, segments=10, caps=True):
    """Cylinder (optionally tapered) from p0 to p1, built along the segment."""
    rot, L = _aim(p0, p1)
    tris = cylinder(r0, L, (0.0, 0.0, L / 2), segments=segments, caps=caps,
                    radius_top=r0 if r1 is None else r1)
    return transform(tris, p0, rot)


def beam(p0, p1, w, h, twist=0.0):
    """Rectangular beam from p0 to p1."""
    rot, L = _aim(p0, p1)
    rot = (rot[0], rot[1], rot[2] + twist)
    tris = box((w, h, L), (0.0, 0.0, L / 2), scale=16.0)
    return transform(tris, p0, rot)


def ring_xf(major, minor, center, rot=(0, 0, 0), u0=0.0, u1=360.0, seg_u=32,
            seg_v=10, caps=True):
    return transform(torus_arc(major, minor, u0, u1, seg_u, seg_v), center, rot)


def cable(p0, p1, radius=1.6, sag=14.0, points=7, segments=6, bulge=(0.0, 0.0)):
    """Sagging cable between two points."""
    pts = []
    for i in range(points):
        t = i / (points - 1)
        x = p0[0] + (p1[0] - p0[0]) * t + bulge[0] * math.sin(math.pi * t)
        y = p0[1] + (p1[1] - p0[1]) * t + bulge[1] * math.sin(math.pi * t)
        z = p0[2] + (p1[2] - p0[2]) * t - sag * math.sin(math.pi * t)
        pts.append((x, y, z))
    return bp.tube(pts, radius, segments=segments)


def bundle(p0, p1, n=3, radius=1.3, sag=16.0, spread=2.4, mats=None, seed=0):
    A = Asm()
    mats = mats or ["dm_cable_black", "dm_cable_red", "dm_cable_orange"]
    for i in range(n):
        off = (i - (n - 1) / 2) * spread
        s = sag * (1.0 + 0.12 * math.sin(i * 2.1 + seed))
        A.add(mats[i % len(mats)],
              cable((p0[0], p0[1] + off, p0[2]), (p1[0], p1[1] + off, p1[2]),
                    radius=radius, sag=s))
    return A


def bolt(pos, r=1.5, h=1.6, segments=5):
    """Hex-ish bolt head pointing up."""
    return cylinder(r, h, (pos[0], pos[1], pos[2] + h / 2), segments=segments)


def bolt_ring(radius, z, n=8, r=1.6, h=1.8, center=(0, 0, 0), phase=0.0):
    out = []
    for i in range(n):
        a = math.tau * i / n + phase
        out += bolt((center[0] + radius * math.cos(a), center[1] + radius * math.sin(a), z),
                    r=r, h=h)
    return out


def hazard_ring(radius, z, h=6.0, segments=8, scale=44.0, thickness=1.0):
    return cylinder(radius, h, (0, 0, z), segments=segments, scale=scale)


def grill(x, y, z, w, h, n=5, axis="x"):
    """Vent louvres on a +X facing panel."""
    out = []
    for i in range(n):
        zz = z - h / 2 + h * (i + 0.5) / n
        out += box((1.2, w, h / n * 0.55), (x, y, zz), scale=8.0)
    return out


# --------------------------------------------------------------------------- #
# materials
# --------------------------------------------------------------------------- #

MATERIALS = {
    "dm_steel": dict(art="dm_steel.png", surfaceprop="metal", phongexponent=14, phongboost=1.1),
    "dm_steel_light": dict(art="dm_steel_light.png", surfaceprop="metal", phongexponent=22),
    "dm_galv": dict(art="dm_galv.png", surfaceprop="metal", envmap=True, phongexponent=26),
    "dm_rust": dict(art="dm_rust.png", surfaceprop="metal", phongexponent=8),
    "dm_black": dict(art="dm_black.png", surfaceprop="metal", phongexponent=5, phongboost=0.8),
    "dm_yellow": dict(art="dm_yellow.png", surfaceprop="metal", phongexponent=10),
    "dm_orange": dict(art="dm_orange.png", surfaceprop="metal", phongexponent=10),
    "dm_hazard": dict(art="dm_hazard.png", surfaceprop="metal", phongexponent=9),
    "dm_grating": dict(art="dm_grating.png", surfaceprop="metal", phongexponent=8),
    "dm_concrete": dict(art="dm_concrete.png", surfaceprop="concrete", phong=False),
    "dm_copper": dict(art="dm_copper.png", surfaceprop="metal", envmap=True,
                      phongexponent=18, envmaptint=(0.5, 0.34, 0.2)),
    "dm_brass": dict(art="dm_brass.png", surfaceprop="metal", envmap=True,
                     phongexponent=20, envmaptint=(0.5, 0.42, 0.2)),
    "dm_cable_red": dict(art="dm_cable_red.png", surfaceprop="metal", phongexponent=6),
    "dm_cable_black": dict(art="dm_cable_black.png", surfaceprop="metal", phongexponent=6),
    "dm_cable_orange": dict(art="dm_cable_orange.png", surfaceprop="metal", phongexponent=6),
    "dm_glass": dict(art="dm_glass.png", surfaceprop="glass", envmap=True,
                     phongexponent=48, phongboost=1.6, envmaptint=(0.5, 0.6, 0.7)),
    "dm_label": dict(art="dm_label.png", surfaceprop="metal", phongexponent=10),
    "dm_keyboard": dict(art="dm_keyboard.png", surfaceprop="metal", phongexponent=7),
    "dm_screen": dict(art="dm_screen.png", surfaceprop="glass", phong=False,
                      selfillum=True, selfillumtint=(1.0, 1.0, 1.0)),
    "dm_screen_amber": dict(art="dm_screen_amber.png", surfaceprop="glass", phong=False,
                            selfillum=True, selfillumtint=(1.0, 0.82, 0.55)),
    "dm_core_hot": dict(art="dm_core_hot.png", surfaceprop="glass", phong=False,
                        selfillum=True, selfillumtint=(1.0, 0.94, 1.0)),
    "dm_plasma": dict(art="dm_plasma.png", surfaceprop="glass", phong=False,
                      selfillum=True, selfillumtint=(0.85, 0.60, 1.0),
                      alpha_mode="additive"),
    "dm_void": dict(art="dm_void.png", surfaceprop="glass", phong=False,
                    alpha_mode="translucent"),
    "dm_field": dict(art="dm_field.png", surfaceprop="glass", phong=False,
                     selfillum=True, selfillumtint=(0.55, 0.85, 0.95),
                     alpha_mode="additive"),
    "dm_arc": dict(art="dm_arc.png", surfaceprop="glass", phong=False,
                   selfillum=True, selfillumtint=(0.62, 0.70, 0.95),
                   alpha_mode="additive"),
    "dm_spark": dict(art="dm_spark.png", surfaceprop="glass", phong=False,
                     selfillum=True, selfillumtint=(1.0, 0.95, 1.0),
                     alpha_mode="additive"),
    "dm_glow": dict(art="dm_glow.png", surfaceprop="glass", phong=False,
                    selfillum=True, selfillumtint=(1.0, 0.86, 1.0)),
    "dm_energy": dict(art="dm_energy.png", surfaceprop="glass", phong=False,
                      selfillum=True, selfillumtint=(0.7, 1.0, 1.0)),
    "dm_energy_violet": dict(art="dm_energy_violet.png", surfaceprop="glass", phong=False,
                             selfillum=True, selfillumtint=(0.95, 0.72, 1.0)),
    "dm_lamp_amber": dict(art="dm_lamp_amber.png", surfaceprop="glass", phong=False,
                          selfillum=True, selfillumtint=(1.0, 0.85, 0.5)),
    "dm_lamp_green": dict(art="dm_lamp_green.png", surfaceprop="glass", phong=False,
                          selfillum=True, selfillumtint=(0.7, 1.0, 0.7)),
    "dm_lamp_red": dict(art="dm_lamp_red.png", surfaceprop="glass", phong=False,
                        selfillum=True, selfillumtint=(1.0, 0.5, 0.4)),
    "dm_armor_glass": dict(art="dm_armor_glass.png", surfaceprop="glass", phong=False,
                           alpha_mode="translucent"),
    "dm_gauge": dict(art="dm_gauge.png", surfaceprop="glass", phongexponent=36,
                     phong=False),
}

# --------------------------------------------------------------------------- #
# the deck
# --------------------------------------------------------------------------- #



# --------------------------------------------------------------------------- #
# access stair: a real staircase, not a pile of blocks.
# The deck octagon has a *corner* at +X, so the stair needs a landing that bridges
# the two diagonal faces; from the landing seven standard risers go down.
# --------------------------------------------------------------------------- #

STAIR_W = 100.0            # clear width, matches the railing gap
STAIR_RISE = 6.0           # 15 cm — comfortable tread rise
STAIR_RUN = 11.0           # 28 cm tread depth
STAIR_STEPS = 6            # 6 × 6 = 36 = deck height
STAIR_X0 = 262.0           # landing plate edge, outside the deck plinth (253.6)


def _landing():
    """Bolted landing plate over the deck corner + its two support legs."""
    A = Asm()
    half = STAIR_W / 2.0 + 2.0
    x0 = DECK_R - 50.0                                  # 202 — on the diagonal faces
    xc = (x0 + STAIR_X0) / 2.0
    A.add("dm_steel", box((STAIR_X0 - x0, 2 * half, 6.0),
                          (xc, 0.0, DECK_SURFACE - 3.0), scale=22.0))
    A.add("dm_grating", box((STAIR_X0 - x0 - 8, 2 * half - 8, 1.6),
                            (xc + 2, 0.0, DECK_SURFACE + 0.4), scale=24.0))
    # hazard border along the outer edge and the two sides
    A.add("dm_hazard", box((3.0, 2 * half, 1.2), (STAIR_X0 - 1.5, 0.0, DECK_SURFACE + 0.6), scale=26.0))
    for sy in (-1, 1):
        A.add("dm_hazard", box((STAIR_X0 - x0, 3.0, 1.2),
                               (xc, sy * (half - 1.5), DECK_SURFACE + 0.6), scale=20.0))
    # legs to the floor + anchor plates + braces back to the deck kerb
    for sy in (-1, 1):
        lx, ly = STAIR_X0 - 6.0, sy * (half - 6.0)
        A.add("dm_steel_light", cylinder(5.0, DECK_SURFACE - 6.0,
                                         (lx, ly, (DECK_SURFACE - 6.0) / 2.0), segments=12))
        A.add("dm_steel_light", box((22, 22, 3.0), (lx, ly, 1.5), scale=12.0))
        for bx in (-1, 1):
            for by in (-1, 1):
                A.add("dm_brass", bolt((lx + bx * 7.0, ly + by * 7.0, 3.4),
                                       r=1.6, h=1.5, segments=6))
        A.add("dm_steel", strut((lx, ly, 6.0), (lx - 26.0, ly * 0.82, DECK_SURFACE - 4.0),
                                2.6, segments=8))
    return A


def stair():
    """Landing + straight flight: treads, risers, nosings, stringers, handrails."""
    A = Asm()
    A.extend(_landing())
    half = STAIR_W / 2.0
    for i in range(STAIR_STEPS - 1):                   # 5 treads, the 6th is the floor
        xs = STAIR_X0 + i * STAIR_RUN                  # riser line
        zt = DECK_SURFACE - (i + 1) * STAIR_RISE       # tread top
        xc = xs + STAIR_RUN / 2.0
        A.add("dm_steel_light", box((STAIR_RUN + 1.6, STAIR_W, 1.8), (xc, 0.0, zt - 0.9), scale=20.0))
        A.add("dm_steel", box((1.2, STAIR_W, STAIR_RISE), (xs + 0.6, 0.0, zt - STAIR_RISE / 2.0),
                              scale=16.0))
        A.add("dm_hazard", box((2.4, STAIR_W, 1.8), (xs + 1.2, 0.0, zt - 0.9), scale=28.0))
        for sy in (-1, 1):                             # tread brackets onto the stringers
            A.add("dm_steel_light", box((STAIR_RUN - 3.0, 2.6, 2.2),
                                        (xc, sy * (half - 2.0), zt - 3.0), scale=10.0))
    # stringers + bottom base plate with anchors
    x_end = STAIR_X0 + STAIR_STEPS * STAIR_RUN
    for sy in (-1, 1):                       # slim channel stringers under the nosings
        A.add("dm_steel", beam((STAIR_X0, sy * (half + 2.5), DECK_SURFACE - 11.0),
                               (x_end - STAIR_RUN, sy * (half + 2.5), 5.0), 3.5, 8.0))
    A.add("dm_steel_light", box((18, 2 * half + 12, 3.0), (x_end - 6.0, 0.0, 1.5), scale=14.0))
    for sy in (-1, 1):
        for dx in (-4.0, 4.0):
            A.add("dm_brass", bolt((x_end - 6.0 + dx, sy * (half + 1.0), 3.4),
                                   r=1.5, h=1.4, segments=6))
    # handrails on both sides: posts, top rail and mid rail following the slope
    posts = ((STAIR_X0 + 3.0, DECK_SURFACE - 3.0),
             (STAIR_X0 + 3.0 * STAIR_RUN, DECK_SURFACE - 3.0 * STAIR_RISE),
             (x_end - 2.0, 1.5))
    for sy in (-1, 1):
        y = sy * (half + 3.5)
        rail_pts = []
        for (px, pz) in posts:
            A.add("dm_steel_light", cylinder(2.2, 42.0, (px, y, pz + 21.0), segments=10))
            A.add("dm_steel_light", box((9, 9, 2.0), (px, y, pz + 1.0), scale=8.0))
            for bx in (-1, 1):
                for by in (-1, 1):
                    A.add("dm_brass", bolt((px + bx * 2.8, y + by * 2.8, pz + 2.2),
                                           r=0.9, h=0.9, segments=6))
            rail_pts.append((px, y, pz + 42.0))
        for a, b in zip(rail_pts, rail_pts[1:]):
            A.add("dm_orange", strut(a, b, 1.9, segments=8))
            mid = ((a[0], a[1], a[2] - 20.0), (b[0], b[1], b[2] - 20.0))
            A.add("dm_orange", strut(mid[0], mid[1], 1.5, segments=8))
        # tie the stair rail into the deck railing so the guard is continuous
        deck_end = (RING_R_RAIL * math.cos(math.radians(14.5)),
                    sy * RING_R_RAIL * math.sin(math.radians(14.5)), 68.0)
        A.add("dm_orange", strut(rail_pts[0], deck_end, 1.7, segments=8))
    return A


def junction_box():
    """Floor junction box, bolted down, label and cable entry on the +X face."""
    A = Asm()
    A.add("dm_steel_light", box((26, 20, 16), (0.0, 0.0, 44.0), scale=14.0))
    A.add("dm_black", box((22, 16, 1.0), (0.0, 0.0, 52.3), scale=10.0))
    A.add("dm_label", plate((0.8, 18, 12), (13.4, 0.0, 44.0), scale=1.0))
    A.add("dm_yellow", box((2, 21, 2), (0.0, 10.4, 52.0), scale=8.0))
    for sx in (-1, 1):
        for sy in (-1, 1):
            A.add("dm_brass", bolt((sx * 11.0, sy * 8.0, 52.9), r=1.2, h=1.0, segments=6))
    # cable entry: gland on the back, bundle to the floor
    A.add("dm_brass", cylinder(2.6, 3.0, (-13.6, 6.0, 40.0), segments=10))
    A.extend(bundle((-14.0, 6.0, 40.0), (-22.0, 6.0, 37.0), n=3, radius=1.0, sag=1.2))
    return A


def deck():
    A = Asm()
    # concrete plinth -> steel drum -> grating surface (octagonal, flat face to +X)
    A.add("dm_concrete", cylinder(252, 16, (0, 0, 8), segments=8, scale=30))
    A.add("dm_hazard", cylinder(253.6, 7, (0, 0, 12), segments=8, scale=44))
    A.add("dm_steel", cylinder(240, 13, (0, 0, 22.5), segments=8, scale=26))
    A.add("dm_steel_light", cylinder(233, 6, (0, 0, 32), segments=8, scale=26))
    A.add("dm_grating", cylinder(228, 1.6, (0, 0, 35.2), segments=8, scale=30))

    # anchor bolts and lifting eyes around the rim
    for i in range(8):
        a = math.tau * i / 8 + math.pi / 8
        x, y = 246 * math.cos(a), 246 * math.sin(a)
        A.add("dm_steel_light", bolt((x, y, 16.5), r=2.4, h=2.2, segments=8))
        A.add("dm_steel_light", cylinder(4.6, 1.0, (x, y, 17.6), segments=8))

    # radial plate seams on the deck top
    for i in range(8):
        a = math.tau * i / 8
        px, py = 130 * math.cos(a), 130 * math.sin(a)
        A.add("dm_steel", box((170, 2.0, 1.0), (px, py, 36.3), scale=12.0))

    # cable trays: three, radial, starting at the cell kerb and ending in a
    # junction box.  Nothing here reaches inside the glass cell any more.
    for ang in TRAY_AZIMUTHS:
        c, sn = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        p0 = (CELL_CLEAR + 6, 0.0, 36.0)
        p1 = (SERVICE_R, 0.0, 36.0)
        tr = Asm()
        tr.add("dm_galv", beam(p0, p1, 26, 4))
        tr.add("dm_steel_light", beam((p0[0], 12, p0[2] + 3), (p1[0], 12, p1[2] + 3), 2, 8))
        tr.add("dm_steel_light", beam((p0[0], -12, p0[2] + 3), (p1[0], -12, p1[2] + 3), 2, 8))
        for x in (p0[0] + 4, (p0[0] + p1[0]) / 2, p1[0] - 4):
            tr.add("dm_steel", box((6, 30, 2.2), (x, 0.0, 36.6), scale=8.0))
            for sy in (-1, 1):
                tr.add("dm_brass", bolt((x, sy * 12.0, 38.2), r=1.3, h=1.2, segments=6))
        tr.extend(bundle((p0[0], -5, 40.0), (p1[0], -5, 40.0), n=3, radius=1.2,
                         sag=2.0, spread=4.0))
        A.extend(place(tr, ang, 0.0, face_inward=False))

    # keep-clear hazard markings: a dashed ring just outside the cell kerb
    for i in range(8):
        a = math.radians(22.5 + 45.0 * i)
        x, y = 176 * math.cos(a), 176 * math.sin(a)
        A.add("dm_hazard", box((34, 4.0, 0.8), (x, y, 36.4), scale=18.0))
        A.add("dm_hazard", box((4.0, 34, 0.8), (x, y, 36.4), scale=18.0))

    A.extend(stair())

    # one junction box at the outer end of every tray — the tray now ends in it
    for ang in TRAY_AZIMUTHS:
        A.extend(place(junction_box(), ang, SERVICE_R + 16.0, face_inward=True))
    return A


# --------------------------------------------------------------------------- #
# cradle + core + cage + rings
# --------------------------------------------------------------------------- #


def cradle():
    A = Asm()
    collar_z = 300.0
    collar_r = math.sqrt(CAGE_R ** 2 - (collar_z - SPH_Z) ** 2)     # 95.4
    # heavy support collar on the cage
    A.add("dm_steel", ring_xf(collar_r, 8.0, (0, 0, collar_z), seg_u=40, seg_v=10))
    A.add("dm_steel_light", ring_xf(collar_r, 3.0, (0, 0, collar_z + 9.0), seg_u=40, seg_v=8))
    A.add("dm_brass", bolt_ring(collar_r, collar_z + 11.5, n=10, r=2.0, h=2.2))

    # four legs down to the deck, with feet and hydraulics
    for i in range(4):
        a = math.tau * i / 4 + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        top = (collar_r * c, collar_r * s, collar_z - 10)
        foot = (74 * c, 74 * s, DECK_TOP + 2)
        A.add("dm_rust", strut(foot, top, 9.0, 6.0, segments=14))
        A.add("dm_steel_light", box((30, 30, 8), (foot[0], foot[1], DECK_TOP + 4), scale=14.0))
        A.add("dm_steel_light", bolt_ring(11, DECK_TOP + 8, n=4, r=1.8, center=(foot[0], foot[1], 0)))
        # hydraulic ram alongside the leg
        mid = (foot[0] * 0.55 + top[0] * 0.45, foot[1] * 0.55 + top[1] * 0.45, 150)
        A.add("dm_steel_light", strut(mid, top, 5.0, segments=10))
        A.add("dm_brass", strut(mid, (mid[0], mid[1], mid[2] + 26), 6.2, segments=10))
        A.extend(bundle((foot[0] + 10 * c, foot[1] + 10 * s, DECK_TOP + 12),
                        (top[0] + 6 * c, top[1] + 6 * s, collar_z - 20),
                        n=3, radius=1.1, sag=5.0, spread=2.0))

    # spokes up to the socket under the cage's south pole
    for i in range(6):
        a = math.tau * i / 6 + math.pi / 6
        c, s = math.cos(a), math.sin(a)
        A.add("dm_steel_light",
              strut((collar_r * c, collar_r * s, collar_z - 4), (24 * c, 24 * s, 240), 3.4, segments=8))
    A.add("dm_steel", lathe_smooth([(30, 0), (26, 4), (26, 12), (18, 16), (18, 22)],
                                   segments=20, center=(0, 0, 226)))
    A.add("dm_energy_violet", ring_xf(30, 2.0, (0, 0, 238), seg_u=32, seg_v=8))
    # cable trunk feeding the cradle
    A.extend(bundle((70, -70, DECK_TOP + 6), (0, -30, 250), n=4, radius=1.6, sag=18, spread=3.0))
    return A


def _rng(seed):
    x = seed & 0xFFFFFFFF
    while True:
        x = (1103515245 * x + 12345) & 0x7FFFFFFF
        yield x / 0x7FFFFFFF


def ribbon_on_sphere(dirs, radius, width, center=(0, 0, 0)):
    """Flat ribbon following a path of unit directions on a sphere."""
    n = len(dirs)
    if n < 2:
        return []
    cx, cy, cz = center
    sides = []
    for i, d in enumerate(dirs):
        nxt = dirs[min(i + 1, n - 1)]
        prv = dirs[max(i - 1, 0)]
        t = (nxt[0] - prv[0], nxt[1] - prv[1], nxt[2] - prv[2])
        ln = math.sqrt(sum(c * c for c in t)) or 1.0
        t = (t[0] / ln, t[1] / ln, t[2] / ln)
        s = (t[1] * d[2] - t[2] * d[1], t[2] * d[0] - t[0] * d[2], t[0] * d[1] - t[1] * d[0])
        ln = math.sqrt(sum(c * c for c in s)) or 1.0
        taper = math.sin(math.pi * (i + 0.5) / n) ** 0.6
        w = width * taper
        sides.append(((-s[0] * w / ln, -s[1] * w / ln, -s[2] * w / ln),
                      (s[0] * w / ln, s[1] * w / ln, s[2] * w / ln)))
    tris = []
    total = 0.0
    for i in range(n - 1):
        d0, d1 = dirs[i], dirs[i + 1]
        p0a = (cx + d0[0] * radius + sides[i][0][0], cy + d0[1] * radius + sides[i][0][1],
               cz + d0[2] * radius + sides[i][0][2])
        p0b = (cx + d0[0] * radius + sides[i][1][0], cy + d0[1] * radius + sides[i][1][1],
               cz + d0[2] * radius + sides[i][1][2])
        p1a = (cx + d1[0] * radius + sides[i + 1][0][0], cy + d1[1] * radius + sides[i + 1][0][1],
               cz + d1[2] * radius + sides[i + 1][0][2])
        p1b = (cx + d1[0] * radius + sides[i + 1][1][0], cy + d1[1] * radius + sides[i + 1][1][1],
               cz + d1[2] * radius + sides[i + 1][1][2])
        seg = math.dist(d0, d1) * radius
        v0, v1 = total, total + seg
        nrm = (d0[0] + d1[0], d0[1] + d1[1], d0[2] + d1[2])
        ln = math.sqrt(sum(c * c for c in nrm)) or 1.0
        nrm = (nrm[0] / ln, nrm[1] / ln, nrm[2] / ln)
        tris += quad(p0a, p0b, p1b, p1a, ((0.0, v0), (1.0, v0), (1.0, v1), (0.0, v1)))
        for tr in tris[-2:]:
            pass
        total = v1
    return tris


def core_arcs(count=7, radius=SPH_R + 4.0, seed=7):
    """Wandering energy arcs crawling over the core."""
    A = Asm()
    rnd = _rng(seed)
    for k in range(count):
        # random start direction
        z0 = 2.0 * next(rnd) - 1.0
        a0 = math.tau * next(rnd)
        r0 = math.sqrt(max(0.0, 1 - z0 * z0))
        d = [r0 * math.cos(a0), r0 * math.sin(a0), z0]
        drift = [math.tau * next(rnd), math.tau * next(rnd)]
        pts = [tuple(d)]
        for step in range(7):
            # rotate the direction a little around two random axes -> a wandering path
            ax = (math.cos(drift[0] + step * 0.6), math.sin(drift[0] + step * 0.6), 0.17)
            ln = math.sqrt(sum(c * c for c in ax)) or 1.0
            ax = (ax[0] / ln, ax[1] / ln, ax[2] / ln)
            ang = (0.10 + 0.06 * next(rnd)) * (1.0 - 0.03 * step)
            ca, sa = math.cos(ang), math.sin(ang)
            dot = sum(d[i] * ax[i] for i in range(3))
            cross = (d[1] * ax[2] - d[2] * ax[1], d[2] * ax[0] - d[0] * ax[2],
                     d[0] * ax[1] - d[1] * ax[0])
            d = [d[i] * ca + cross[i] * sa + ax[i] * dot * (1 - ca) for i in range(3)]
            ln = math.sqrt(sum(c * c for c in d)) or 1.0
            d = [c / ln for c in d]
            pts.append(tuple(d))
        w = 1.5 + 1.10 * next(rnd)
        A.add("dm_arc", ribbon_on_sphere(pts, radius + 3.0 * next(rnd), w,
                                         center=(0.0, 0.0, SPH_Z)))
    return A


def core_motes(count=26, seed=19):
    """Slow motes of dark matter drifting around the containment bubble."""
    A = Asm()
    rnd = _rng(seed)
    for k in range(count):
        z0 = 2.0 * next(rnd) - 1.0
        a0 = math.tau * next(rnd)
        r0 = math.sqrt(max(0.0, 1 - z0 * z0))
        rad = SPH_R + 18.0 + 26.0 * next(rnd)
        pos = (rad * r0 * math.cos(a0), rad * r0 * math.sin(a0), SPH_Z + rad * z0)
        size = 0.9 + 1.5 * next(rnd)
        A.add("dm_spark", sphere(size, pos, segments=6, rings=3))
    return A


def sphere_and_cage():
    A = Asm()
    # layered core: singularity -> plasma -> dark-matter envelope -> field bubble
    C = (0.0, 0.0, SPH_Z)
    A.add("dm_core_hot", sphere(23.0, C, segments=32, rings=18, uv_scale=2.0))
    A.add("dm_plasma", sphere(SPH_R * 0.84, C, segments=48, rings=24, uv_scale=2.0))
    A.add("dm_void", sphere(SPH_R, C, segments=48, rings=24, uv_scale=2.0))
    A.add("dm_field", sphere(SPH_R + 8.0, C, segments=40, rings=20, uv_scale=2.0))
    # plasma veins crawling on the envelope
    for k in range(6):
        u = math.tau * k / 6
        pts = []
        for i in range(15):
            t = -0.72 + 1.44 * i / 14
            phi = t * math.pi / 2
            r = SPH_R + 1.4
            pts.append((r * math.cos(phi) * math.cos(u), r * math.cos(phi) * math.sin(u),
                        SPH_Z + r * math.sin(phi)))
        A.add("dm_energy", bp.tube(pts, 1.3, segments=5))
    for dz, minor in ((-34, 1.1), (0, 1.3), (34, 1.1)):
        r = math.sqrt(SPH_R ** 2 - dz ** 2) + 1.0
        A.add("dm_energy_violet", ring_xf(r, minor, (0, 0, SPH_Z + dz), seg_u=32, seg_v=6))
    # crawling arcs and drifting motes around the envelope
    A.extend(core_arcs())
    A.extend(core_motes())

    # containment cage: 8 meridian arcs + 3 latitude rings
    for k in range(8):
        u = math.tau * k / 8
        pts = []
        for i in range(25):
            phi = -math.pi / 2 + math.pi * i / 24
            r = CAGE_R
            pts.append((r * math.cos(phi) * math.cos(u), r * math.cos(phi) * math.sin(u),
                        SPH_Z + r * math.sin(phi)))
        A.add("dm_steel_light", bp.tube(pts, 5.0, segments=12))
        # node pucks where the ribs cross the energy rings
        for dz in (-60, 0, 60):
            r = math.sqrt(CAGE_R ** 2 - dz ** 2)
            A.add("dm_steel", box((11, 11, 6), (r * math.cos(u), r * math.sin(u), SPH_Z + dz),
                                  scale=8.0))
    for dz in (-60, 0, 60):
        r = math.sqrt(CAGE_R ** 2 - dz ** 2)
        A.add("dm_energy", ring_xf(r, 1.8, (0, 0, SPH_Z + dz), seg_u=36, seg_v=6))

    # poles: socket below, crown socket above
    A.add("dm_steel", lathe_smooth([(22, -8), (26, -4), (18, 6), (18, 20), (26, 24), (26, 30)],
                                   segments=20, center=(0, 0, SPH_Z - CAGE_R + 4)))
    A.add("dm_steel", lathe_smooth([(26, 0), (26, 8), (18, 10), (18, 22), (24, 26), (24, 32)],
                                   segments=20, center=(0, 0, SPH_Z + CAGE_R - 6)))
    A.add("dm_lamp_green", sphere(4.2, (0, 0, SPH_Z + CAGE_R + 27), segments=12, rings=6))
    for i in range(4):                                    # cables to the crown hub
        a = math.tau * i / 4 + 0.4
        c, s = math.cos(a), math.sin(a)
        A.add("dm_cable_black",
              cable((20 * c, 20 * s, SPH_Z + CAGE_R + 22), (14 * c, 14 * s, 452),
                    radius=1.4, sag=-4.0))
    return A



# --------------------------------------------------------------------------- #
# armoured glass cell around the core
# --------------------------------------------------------------------------- #

CELL_R = 150.0
CELL_TOP = 468.0
CELL_BOT = 44.0
CELL_FACE = 22.5                      # octagon: posts at 0/45/90..., faces between


def _face_halfwidth(radius=CELL_R):
    return radius * math.tan(math.radians(22.5))


def glass_cell():
    """Octagonal armoured-glass cell: bolted posts, layered panes, hazard sill.

    Posts sit exactly on the ring-support azimuths (0/45/90...), so the containment
    arms pass behind them instead of clipping through a pane.
    """
    A = Asm()
    hw = _face_halfwidth()
    face_w = 2.0 * hw

    def rot(tris, deg):
        return transform(tris, rot=(0, 0, deg))

    # sill, coping and the octagonal base the whole cell stands on
    A.add("dm_steel", cylinder(CELL_R + 9, 12, (0, 0, 50), segments=8, scale=26.0))
    A.add("dm_hazard", cylinder(CELL_R + 10.5, 8, (0, 0, 40), segments=8, scale=44.0))
    A.add("dm_steel_light", cylinder(CELL_R + 12, 5, (0, 0, 36.5), segments=8, scale=24.0))
    A.add("dm_steel_light", cylinder(CELL_R + 7, 11, (0, 0, CELL_TOP + 3),
                                     segments=8, scale=26.0))
    A.add("dm_brass", cylinder(CELL_R + 8.5, 3.2, (0, 0, CELL_TOP - 2.4),
                               segments=8, scale=26.0))
    for k in range(8):                                            # sill anchor bolts
        a = math.radians(CELL_FACE + 45 * k)
        x, y = (CELL_R + 4) * math.cos(a), (CELL_R + 4) * math.sin(a)
        A.add("dm_steel_light", bolt((x, y, 56.6), r=2.6, h=2.4, segments=8))

    for k in range(8):
        az = CELL_FACE + 45.0 * k
        a = math.radians(az)
        c, sn = math.cos(a), math.sin(a)

        # --- pane: two stacked layers so the armour reads as thick glass
        A.add("dm_armor_glass",
              rot(box((2.2, face_w - 13, 186), (CELL_R + 0.4, 0, 158),
                      art_faces=("+x", "-x"), scale=1.0), az))
        A.add("dm_armor_glass",
              rot(box((2.2, face_w - 13, 186), (CELL_R + 0.4, 0, 352),
                      art_faces=("+x", "-x"), scale=1.0), az))
        # frame: jambs, transom, head and sill rails
        for side in (-1, 1):
            y = side * (hw - 5.0)
            A.add("dm_steel_light", rot(box((11, 11, 404), (CELL_R - 1.5, y, 253),
                                            scale=14.0), az))
        A.add("dm_steel", rot(box((12, face_w, 14), (CELL_R - 1.0, 0, 60), scale=18.0), az))
        A.add("dm_steel", rot(box((10, face_w, 9), (CELL_R - 0.5, 0, 255), scale=16.0), az))
        A.add("dm_steel", rot(box((12, face_w, 13), (CELL_R - 1.0, 0, 450), scale=18.0), az))
        # clamp plates where the transom meets the jambs
        for side in (-1, 1):
            A.add("dm_galv", rot(box((5, 13, 22), (CELL_R + 3.2, side * (hw - 5.0), 255),
                                     scale=8.0), az))
            A.add("dm_brass", rot(bolt_ring(1, 0, n=2, r=1.5, h=1.4,
                                            center=(CELL_R + 5.4, side * (hw - 5.0), 255)),
                                  az))
        # diagonal hazard corner flashes on the head rail
        A.add("dm_hazard", rot(plate((0.8, 26, 9), (CELL_R + 5.2, 0, 450), scale=1.0), az))

    # posts on the eight vertices, with clamps, bolts and status lamps
    for k in range(8):
        az = 0.0 + 45.0 * k
        a = math.radians(az)
        c, sn = math.cos(a), math.sin(a)
        A.add("dm_steel_light", rot(box((22, 22, 416), (CELL_R * c, CELL_R * sn, 252),
                                        scale=20.0), az))
        A.add("dm_steel", rot(box((32, 32, 8), (CELL_R * c, CELL_R * sn, 62), scale=12.0), az))
        A.add("dm_steel", rot(box((32, 32, 8), (CELL_R * c, CELL_R * sn, 446), scale=12.0), az))
        for dz in (62.0, 446.0):
            A.add("dm_brass", rot(bolt_ring(12, 0, n=4, r=1.8, h=1.8,
                                            center=(CELL_R * c, CELL_R * sn, dz)), az))
        lamp = "dm_lamp_green" if k % 2 else "dm_lamp_red"
        A.add("dm_black", rot(box((9, 12, 15),
                                  ((CELL_R + 1) * c, (CELL_R + 1) * sn, 400),
                                  scale=8.0), az))
        A.add(lamp, rot(cylinder(3.1, 1.6,
                                 ((CELL_R + 6.2) * c, (CELL_R + 6.2) * sn, 405),
                                 segments=10), az))
        # thimble of cable hanging off the post head
        A.add("dm_cable_black", cable((CELL_R * c, CELL_R * sn, 470),
                                      (CELL_R * c * 0.93, CELL_R * sn * 0.93, 396),
                                      radius=1.3, sag=-6.0))

    # service door on the back face (azimuth 202.5) with a brass hand wheel
    az = 202.5
    a = math.radians(az)
    c, sn = math.cos(a), math.sin(a)
    door_z = 130.0
    # the door hangs on the OUTSIDE of the pane in its own bolted frame, so it
    # reads as a blast door instead of a plate sunk into the glass
    A.add("dm_steel_light", rot(box((7, 74, 164), (CELL_R + 4.6, 0, door_z), scale=20.0), az))
    A.add("dm_steel", rot(box((4, 62, 150), (CELL_R + 8.0, 0, door_z), scale=18.0), az))
    for sy in (-1, 1):                                  # hinge stile, handle stile
        A.add("dm_galv", rot(box((6, 6, 150), (CELL_R + 8.6, sy * 0.0, door_z), scale=8.0), az))
    A.add("dm_hazard", rot(plate((0.8, 40, 11), (CELL_R + 10.4, 0, door_z + 56), scale=1.0), az))
    A.add("dm_label", rot(plate((0.8, 22, 9), (CELL_R + 10.4, 0, door_z - 46), scale=1.0), az))
    A.add("dm_black", rot(box((3, 8, 8), (CELL_R + 11.0, 22, door_z), scale=8.0), az))
    A.add("dm_brass", rot(transform(torus_arc(8.0, 1.6, seg_u=20, seg_v=6),
                                    (CELL_R + 13.0, 0, door_z)), az))
    A.add("dm_brass", rot(cylinder(2.4, 4.0, (CELL_R + 13.0, 0, door_z), segments=10), az))
    for i in range(4):                                  # hand-wheel spokes
        A.add("dm_brass", rot(box((1.8, 15.0, 1.8),
                                  (CELL_R + 13.0, 0.0, door_z), scale=6.0), az + 45 * i))
    # step up to the door and the deck marking in front of it
    A.add("dm_grating", rot(box((16, 62, 3.0), (CELL_R + 20.0, 0, DECK_SURFACE + 1.5),
                                scale=18.0), az))
    A.add("dm_hazard", rot(box((16, 6, 1.2), (CELL_R + 20.0, 32, DECK_SURFACE + 0.8),
                               scale=18.0), az))
    return A


# --------------------------------------------------------------------------- #
# inner discharges: jagged bolts between the singularity and the plasma shell
# --------------------------------------------------------------------------- #

def core_lightning(count=11, seed=31):
    A = Asm()
    rnd = _rng(seed)
    for k in range(count):
        z0 = 2.0 * next(rnd) - 1.0
        a0 = math.tau * next(rnd)
        r0 = math.sqrt(max(0.0, 1 - z0 * z0))
        d = (r0 * math.cos(a0), r0 * math.sin(a0), z0)
        up = (0.0, 0.0, 1.0) if abs(d[2]) < 0.9 else (1.0, 0.0, 0.0)
        side = (d[1] * up[2] - d[2] * up[1], d[2] * up[0] - d[0] * up[2],
                d[0] * up[1] - d[1] * up[0])
        ln = math.sqrt(sum(v * v for v in side)) or 1.0
        side = tuple(v / ln for v in side)
        pts = []
        r_in, r_out = 26.0, SPH_R * (0.62 + 0.3 * next(rnd))
        steps = 6
        for i in range(steps + 1):
            t = i / steps
            r = r_in + (r_out - r_in) * t
            j1 = (next(rnd) - 0.5) * 9.0 * math.sin(math.pi * t)
            j2 = (next(rnd) - 0.5) * 9.0 * math.sin(math.pi * t)
            pts.append((r * d[0] + j1 * side[0], r * d[1] + j1 * side[1],
                        SPH_Z + r * d[2] + j2))
        A.add(["dm_energy", "dm_energy_violet"][k % 2], bp.tube(pts, 0.9, segments=4))
    return A


def ring_supports():
    """Arms from the pylons to the diagonal ring and ties down to the cradle."""
    A = Asm()
    collar_z = 300.0
    for k in range(4):
        a = math.tau * k / 4 + math.pi / 4
        c, s_ = math.cos(a), math.sin(a)
        A.add("dm_steel", beam((170 * c, 170 * s_, 330), (140 * c, 140 * s_, 330), 20, 18))
        A.add("dm_steel_light", box((18, 18, 22), (154 * c, 154 * s_, 330), scale=10.0))
        A.add("dm_brass", cylinder(7.5, 20, (142 * c, 142 * s_, 330), segments=10))
        A.extend(bundle((168 * c, 168 * s_, 320), (146 * c, 146 * s_, 340), n=2,
                        radius=1.2, sag=10))
        A.add("dm_cable_black", cable((172 * c, 172 * s_, 300), (150 * c, 150 * s_, 288),
                                      radius=1.3, sag=12))
    # lower ring ends tie into the cradle socket
    for az_deg in (0.0, 45.0, 90.0):
        az = math.radians(az_deg)
        for end_deg in (300.0, 240.0):
            e = math.radians(end_deg)
            px = RING_R * math.cos(e)
            pz = SPH_Z + RING_R * math.sin(e)
            p = (px * math.cos(az), px * math.sin(az), pz)
            A.add("dm_steel_light", strut((26 * math.cos(az), 26 * math.sin(az), 232), p,
                                          3.6, segments=8))
            A.add("dm_brass", cylinder(4.6, 8, p, segments=8))
    # service cables from the ring clamps down to the collar
    for k in range(6):
        a = math.tau * k / 6 + 0.3
        c, s_ = math.cos(a), math.sin(a)
        A.add(["dm_cable_black", "dm_cable_red"][k % 2],
              cable((120 * c, 120 * s_, 300), (100 * c, 100 * s_, collar_z + 6),
                    radius=1.3, sag=14))
    return A


def hanging_cables():
    """Slack cable loops draped off the gantry ring and the pylon tops."""
    A = Asm()
    for k in range(8):
        a0 = math.tau * k / 8
        a1 = math.tau * (k + 1) / 8
        A.add(["dm_cable_black", "dm_cable_red", "dm_cable_orange"][k % 3],
              cable((196 * math.cos(a0), 196 * math.sin(a0), GANTRY_Z - 8),
                    (196 * math.cos(a1), 196 * math.sin(a1), GANTRY_Z - 8),
                    radius=1.6, sag=48 + 10 * (k % 3), points=9))
    for k in range(4):
        a = math.tau * k / 4 + math.pi / 4
        c, s_ = math.cos(a), math.sin(a)
        A.add("dm_cable_orange",
              cable((196 * c, 196 * s_, PYLON_TOP - 20), (150 * c, 150 * s_, 350),
                    radius=1.5, sag=30, points=9))
        A.add("dm_cable_black",
              cable((188 * c, 188 * s_, 400), (150 * c, 150 * s_, 300),
                    radius=1.3, sag=22, points=8))
    return A


def gyro_rings_built():
    """Rings assembled with per-ring rotation applied to their own geometry."""
    A = Asm()
    specs = [
        (132.0, (90, 0, 0)),
        (132.0, (90, 0, 90)),
        (132.0, (90, 0, 45)),
    ]
    for R, rot in specs:
        B = Asm()
        B.add("dm_steel", ring_xf(R, 9.0, (0, 0, 0), u0=300.0, u1=600.0, seg_u=44, seg_v=10))
        B.add("dm_brass", ring_xf(R, 3.2, (0, 0, 0), u0=300.0, u1=600.0, seg_u=44, seg_v=6))
        for ang in (300, 336, 12, 48, 84, 120, 156, 192, 228):
            a = math.radians(ang)
            c, s = math.cos(a), math.sin(a)
            B.add("dm_steel_light", box((26, 20, 30), (R * c, R * s, 0.0), scale=10.0))
            B.add("dm_brass", bolt_ring(12.0, 15.6, n=4, r=1.6,
                                        center=(R * c, R * s, 0)))
            B.add("dm_energy", box((4.0, 30, 20), ((R - 13) * c, (R - 13) * s, 0.0), scale=7.0))
            # roller housing gripping the ring from outside
            B.add("dm_steel", box((14, 22, 26), ((R + 13) * c, (R + 13) * s, 0.0), scale=9.0))
            B.add("dm_brass", cylinder(6.5, 26, ((R + 19) * c, (R + 19) * s, 0.0), segments=10))
        # heavy shoes at both open ends
        for ang in (300, 600):
            a = math.radians(ang)
            c, s = math.cos(a), math.sin(a)
            B.add("dm_steel", box((38, 32, 44), (R * c, R * s, 0.0), scale=14.0))
            B.add("dm_steel_light", cylinder(11, 14, (R * c, R * s, 0.0), segments=12))
            B.add("dm_lamp_amber", sphere(3.6, (R * c + 17, R * s, 0.0), segments=10, rings=5))
        A.extend(B.xf(move=(0, 0, SPH_Z), rot=rot))
    # top hub: the three rings are clamped together on the axis
    A.add("dm_steel", lathe_smooth([(30, 452), (34, 458), (30, 466), (30, 476), (20, 480)],
                                   segments=24, center=(0, 0, 0)))
    A.add("dm_brass", ring_xf(31, 2.4, (0, 0, 468), seg_u=28, seg_v=8))
    A.add("dm_brass", bolt_ring(24, 476, n=8, r=1.8))
    for k in range(3):
        a = math.radians(60 + 120 * k)
        c, s = math.cos(a), math.sin(a)
        A.add("dm_steel_light", box((16, 10, 26), (34 * c, 34 * s, 456), scale=10.0))
    return A


# --------------------------------------------------------------------------- #
# pylons
# --------------------------------------------------------------------------- #


def upper_emitter(az_deg):
    """Containment emitter slung under the gantry ring, aimed down at the core."""
    A = Asm()
    a = math.radians(az_deg)
    c, s_ = math.cos(a), math.sin(a)
    # all four hang above the cell coping (top plate reaches 476.5) and aim down
    # at the lid — before, the arms went straight through the armoured glass
    root = (168.0 * c, 168.0 * s_, GANTRY_Z - 8)
    elbow = (154.0 * c, 154.0 * s_, 488.0)
    head = (136.0 * c, 136.0 * s_, 481.0)
    tip = (116.0 * c, 116.0 * s_, 477.5)
    # mount under the gantry beams
    A.add("dm_steel", box((34, 30, 16), (root[0], root[1], root[2]), scale=14.0))
    A.add("dm_steel_light", box((26, 22, 6), (root[0], root[1], root[2] + 12), scale=10.0))
    A.add("dm_brass", bolt_ring(11, root[2] - 8, n=4, r=1.5, center=(root[0], root[1], 0)))
    A.add("dm_steel", transform(cylinder(9, 22, (0, 0, 0), segments=12),
                                (root[0], root[1], root[2] - 12), (90, 0, az_deg + 90)))
    A.add("dm_lamp_green", sphere(3.0, (root[0], root[1] + 14, root[2] - 6), segments=10, rings=5))
    # articulated arm
    A.add("dm_steel", strut(root, elbow, 7.5, segments=10))
    A.add("dm_steel_light", strut(elbow, head, 6.5, segments=10))
    A.add("dm_steel", strut(head, tip, 7.0, segments=12))
    A.add("dm_steel_light", box((16, 16, 16), elbow, scale=9.0))
    A.add("dm_brass", transform(lathe_smooth([(9, -4), (10.5, 0), (10.5, 3), (9, 6)], segments=16),
                                elbow, _aim(root, elbow)[0]))
    # coil stack and emitter head
    rot, _L = _aim(head, tip)
    for i in range(4):
        t = 0.16 + 0.22 * i
        cen = (head[0] + (tip[0] - head[0]) * t, head[1] + (tip[1] - head[1]) * t,
               head[2] + (tip[2] - head[2]) * t)
        A.add("dm_copper", transform(torus_arc(8.5, 2.1, seg_u=16, seg_v=6), cen, rot))
    A.add("dm_steel_light", transform(lathe_smooth([(9, 0), (8, 6), (6, 10)], segments=18),
                                      tip, _aim(head, tip)[0]))
    A.add("dm_energy", sphere(6.0, (tip[0] + 4 * c, tip[1] + 4 * s_, tip[2] - 3),
                              segments=14, rings=7))
    A.add("dm_glow", sphere(3.4, (tip[0] + 7 * c, tip[1] + 7 * s_, tip[2] - 5),
                            segments=10, rings=5))
    for k in range(3):
        aa = math.tau * k / 3
        A.add("dm_brass", strut((tip[0] + 6 * math.cos(aa), tip[1] + 6 * math.sin(aa), tip[2] + 6),
                                (tip[0] + 2 * math.cos(aa), tip[1] + 2 * math.sin(aa), tip[2] - 2),
                                1.2, segments=6))
    # cables up to the gantry ring
    A.extend(bundle((root[0], root[1], root[2] + 10),
                    (196 * c, 196 * s_, GANTRY_Z + 4), n=3, radius=1.2, sag=6))
    A.extend(bundle((root[0] + 8, root[1] - 8, root[2] - 20),
                    (140 * c, 140 * s_, 330), n=2, radius=1.1, sag=12))
    return A


def pylon():
    """One corner tower, built at +X so it can be rotated to each corner."""
    A = Asm()
    X = PYLON_R
    # foot
    A.add("dm_steel", box((66, 66, 12), (X, 0, DECK_TOP + 6), scale=20.0))
    A.add("dm_hazard", box((68, 68, 7), (X, 0, DECK_TOP + 15), scale=34.0))
    A.add("dm_steel_light", box((72, 72, 3), (X, 0, DECK_TOP + 0.5), scale=18.0))
    A.add("dm_steel_light", bolt_ring(27, DECK_TOP + 12, n=4, r=2.2, h=2.4, center=(X, 0, 0)))
    # tower shaft in three tapering sections + corner angles
    secs = ((56, 56, DECK_TOP + 22, 150), (50, 50, 150, 320), (44, 44, 320, PYLON_TOP - 12))
    for sx, sy, z0, z1 in secs:
        A.add("dm_steel", box((sx, sy, z1 - z0), (X, 0, (z0 + z1) / 2), scale=24.0))
    for i in range(4):
        a = math.tau * i / 4 + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        A.add("dm_steel_light", box((7, 7, PYLON_TOP - 34 - DECK_TOP),
                                    (X + 24 * c, 24 * s, (DECK_TOP + 34 + PYLON_TOP) / 2),
                                    scale=12.0))
    for z in (120, 200, 280, 360, 430):
        A.add("dm_steel_light", box((58, 58, 6), (X, 0, z), scale=22.0))
    # rivet strips
    for z in range(80, 440, 40):
        for fy in (-1, 1):
            A.add("dm_brass", bolt((X + 27, fy * 22, z), r=1.4, h=1.2, segments=6))
            A.add("dm_brass", bolt((X - 27, fy * 22, z), r=1.4, h=1.2, segments=6))
    # ladder on the -Y face
    for yy in (-27, -13):
        A.add("dm_steel_light", strut((X - 20, yy, DECK_TOP + 24), (X - 20, yy, 452),
                                      1.5, segments=8))
    for z in range(56, 450, 16):
        A.add("dm_galv", strut((X - 20, -27, z), (X - 20, -13, z), 1.1, segments=6))
    # servo motor on the inner face
    A.add("dm_steel_light", box((22, 30, 26), (X - 30, 0, 300), scale=12.0))
    A.add("dm_steel", transform(cylinder(14, 34, (0, 0, 0), segments=14),
                                (X - 44, 0, 300), (0, 90, 0)))
    A.add("dm_brass", transform(lathe_smooth([(15, -4), (17, -1), (17, 3), (15, 5)], segments=18),
                                (X - 62, 0, 300), (0, 90, 0), ))
    A.add("dm_lamp_green", sphere(3.4, (X - 30, 0, 318), segments=10, rings=5))
    # hydraulic piston down to the ring shoe
    A.add("dm_steel_light", strut((X - 46, 0, 240), (X - 96, 0, 300), 6.4, segments=10))
    A.add("dm_brass", strut((X - 60, 0, 260), (X - 96, 0, 300), 4.4, segments=8))
    # junction box + label + conduits
    A.add("dm_steel_light", box((26, 34, 42), (X - 34, 0, 180), scale=14.0))
    A.add("dm_label", plate((0.8, 30, 26), (X - 47.4, 0, 180), scale=1.0))
    A.add("dm_black", box((20, 26, 1.2), (X - 34, 0, 201.8), scale=10.0))
    A.add("dm_galv", strut((X - 34, 12, 202), (X - 34, 12, 300), 2.6, segments=8))
    A.add("dm_galv", strut((X - 34, -12, 202), (X - 30, -12, DECK_TOP + 26), 2.6, segments=8))
    # status beacon
    A.add("dm_steel_light", cylinder(5, 12, (X - 20, 24, 452), segments=8))
    A.add("dm_lamp_amber", sphere(4.6, (X - 20, 24, 462), segments=12, rings=6))
    A.add("dm_steel_light", ring_xf(6.4, 1.0, (X - 20, 24, 462), rot=(90, 0, 0),
                                    seg_u=14, seg_v=6))
    # top cap + gussets
    A.add("dm_steel", box((60, 60, 12), (X, 0, PYLON_TOP - 6), scale=22.0))
    A.add("dm_steel_light", box((64, 64, 3), (X, 0, PYLON_TOP), scale=22.0))
    for i in range(4):
        a = math.tau * i / 4 + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        A.add("dm_steel", strut((X + 28 * c, 28 * s, PYLON_TOP - 40),
                                (X + 34 * c, 34 * s, PYLON_TOP - 2), 2.6, segments=6))
    # vertical cable trunk with clamps
    A.extend(bundle((X + 20, 26, DECK_TOP + 20), (X + 16, 22, 440), n=4,
                    radius=1.5, sag=-3.0, spread=3.0))
    for z in (100, 180, 260, 340, 410):
        A.add("dm_steel", box((10, 16, 3), (X + 18, 24, z), scale=8.0))
    # cables down the tower to the deck
    A.extend(bundle((X - 34, 0, 160), (X - 70, 60, DECK_TOP + 6), n=3, radius=1.3, sag=14))
    A.extend(bundle((X - 30, 14, 300), (X + 40, 70, DECK_TOP + 6), n=2, radius=1.2, sag=22))
    return A


# --------------------------------------------------------------------------- #
# gantry + crown emitter
# --------------------------------------------------------------------------- #


def gantry():
    A = Asm()
    # posts from the pylon tops to the ring
    for k in range(4):
        a = math.tau * k / 4 + math.pi / 4
        c, s = math.cos(a), math.sin(a)
        A.add("dm_steel_light", box((22, 22, GANTRY_Z - PYLON_TOP),
                                    (PYLON_R * c, PYLON_R * s, (GANTRY_Z + PYLON_TOP) / 2),
                                    scale=14.0))
    # octagonal truss
    n = 8
    for k in range(n):
        a0 = math.tau * k / n
        a1 = math.tau * (k + 1) / n
        p0 = (PYLON_R * math.cos(a0), PYLON_R * math.sin(a0), GANTRY_Z)
        p1 = (PYLON_R * math.cos(a1), PYLON_R * math.sin(a1), GANTRY_Z)
        A.add("dm_rust", beam(p0, p1, 18, 14))
        pm = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, GANTRY_Z + 26)
        A.add("dm_steel_light", beam(p0, pm, 7, 7))
        A.add("dm_steel_light", beam(pm, p1, 7, 7))
    # radial arms to the crown
    for k in range(8):
        a = math.tau * k / 8 + math.pi / 8
        c, s = math.cos(a), math.sin(a)
        A.add("dm_steel", beam((PYLON_R * c, PYLON_R * s, GANTRY_Z + 4),
                               (52 * c, 52 * s, CROWN_Z - 16), 12, 10))
        A.add("dm_steel_light", beam((PYLON_R * c, PYLON_R * s, GANTRY_Z - 12),
                                     (60 * c, 60 * s, CROWN_Z - 34), 5, 5))
    # crown drum
    A.add("dm_steel", lathe_smooth([(48, -26), (52, -18), (50, -6), (44, 0), (44, 12),
                                    (38, 18), (38, 26), (30, 30)], segments=32,
                                   center=(0, 0, CROWN_Z)))
    A.add("dm_hazard", cylinder(49, 7, (0, 0, CROWN_Z - 4), segments=32, scale=40))
    A.add("dm_brass", ring_xf(46, 2.6, (0, 0, CROWN_Z + 8), seg_u=32, seg_v=8))
    A.add("dm_brass", bolt_ring(34, CROWN_Z + 28, n=12, r=1.9))
    A.add("dm_lamp_red", sphere(5.0, (0, 0, CROWN_Z + 40), segments=12, rings=6))
    # downward emitter nozzle
    A.add("dm_steel", lathe_smooth([(17, 470), (22, 480), (30, 496), (34, 516),
                                    (40, 540), (42, 556)], segments=28))
    for z, rr in ((486, 25), (506, 33), (530, 40)):
        A.add("dm_copper", ring_xf(rr, 3.0, (0, 0, z), seg_u=24, seg_v=7))
    A.add("dm_glow", cylinder(16, 6, (0, 0, 470), segments=28))
    A.add("dm_steel_light", ring_xf(18, 2.0, (0, 0, 474), seg_u=28, seg_v=8))
    for k in range(6):                                     # prongs around the lens
        a = math.tau * k / 6
        c, s = math.cos(a), math.sin(a)
        A.add("dm_brass", strut((21 * c, 21 * s, 482), (17 * c, 17 * s, 468), 1.6, segments=6))
    # hanging cable spaghetti between crown and ring
    for k in range(10):
        a = math.tau * k / 10
        c, s = math.cos(a), math.sin(a)
        A.add(["dm_cable_black", "dm_cable_red", "dm_cable_orange"][k % 3],
              cable((44 * c, 44 * s, CROWN_Z - 24),
                    (PYLON_R * 0.92 * c, PYLON_R * 0.92 * s, GANTRY_Z + 8),
                    radius=1.5, sag=24 + 6 * (k % 3)))
    # antenna masts
    for k, (dx, dy) in enumerate(((30, 26), (-32, -24))):
        A.add("dm_galv", strut((dx, dy, CROWN_Z + 24), (dx * 1.2, dy * 1.2, CROWN_Z + 92),
                               1.8, segments=6))
        A.add("dm_lamp_red", sphere(3.0, (dx * 1.2, dy * 1.2, CROWN_Z + 94), segments=10, rings=5))
    # suspended cable reels / service lights on the ring
    for k in range(4):
        a = math.tau * k / 4 + math.pi / 8
        c, s = math.cos(a), math.sin(a)
        A.add("dm_steel_light", box((14, 14, 8), (PYLON_R * 0.86 * c, PYLON_R * 0.86 * s,
                                                  GANTRY_Z + 12), scale=10.0))
        A.add("dm_lamp_amber", sphere(3.4, (PYLON_R * 0.86 * c, PYLON_R * 0.86 * s,
                                            GANTRY_Z + 6), segments=10, rings=5))
    return A


# --------------------------------------------------------------------------- #
# emitter pods
# --------------------------------------------------------------------------- #


def emitter_pod(radial=POD_R):
    """Free-standing articulated containment emitter (also shipped on its own)."""
    A = Asm()
    X = radial
    z0 = DECK_TOP
    # cast foot with anchor bolts and gussets
    A.add("dm_steel", box((72, 62, 6), (X, 0, z0 + 3), scale=18.0))
    A.add("dm_steel", box((60, 52, 10), (X, 0, z0 + 11), scale=18.0))
    A.add("dm_hazard", box((62, 54, 5), (X, 0, z0 + 18), scale=32.0))
    A.add("dm_steel_light", bolt_ring(24, z0 + 15, n=4, r=2.2, h=2.4, center=(X, 0, 0)))
    for k in range(4):
        a = math.tau * k / 4 + math.pi / 4
        A.add("dm_steel", strut((X + 26 * math.cos(a), 22 * math.sin(a), z0 + 20),
                                (X + 13 * math.cos(a), 11 * math.sin(a), z0 + 62), 3.0, segments=6))
    # column with flanges
    A.add("dm_steel", cylinder(13, 208, (X, 0, z0 + 24 + 104), segments=14))
    for z in (z0 + 70, z0 + 150, z0 + 215):
        A.add("dm_steel_light", lathe_smooth([(14.6, -5), (16, -1), (16, 2.5), (14.6, 6)],
                                             segments=18, center=(X, 0, z)))
        A.add("dm_brass", bolt_ring(13, 6 + z, n=4, r=1.4, h=1.3, center=(X, 0, 0)))
    # junction box + label + conduit
    A.add("dm_steel_light", box((22, 30, 26), (X - 16, 0, z0 + 118), scale=12.0))
    A.add("dm_label", plate((0.8, 26, 18), (X - 27.4, 0, z0 + 118), scale=1.0))
    A.add("dm_galv", strut((X - 16, 12, z0 + 130), (X - 6, 12, z0 + 190), 2.2, segments=8))
    A.add("dm_lamp_amber", sphere(3.2, (X - 16, 0, z0 + 134), segments=10, rings=5))

    # yoke, servo and arm
    yoke_z = z0 + 244
    A.add("dm_steel_light", box((34, 46, 30), (X, 0, yoke_z), scale=12.0))
    A.add("dm_steel", transform(cylinder(12, 40, (0, 0, 0), segments=12), (X, 0, yoke_z), (90, 0, 0)))
    A.add("dm_brass", transform(lathe_smooth([(13, -3), (14.5, 0), (14.5, 3), (13, 5)], segments=16),
                                (X + 21, 0, yoke_z), (90, 0, 0)))
    A.add("dm_steel", transform(cylinder(9, 14, (0, 0, 0), segments=10),
                                (X + 26, 0, yoke_z), (0, 90, 0)))
    A.add("dm_lamp_green", sphere(3.4, (X, 24, yoke_z + 10), segments=10, rings=5))
    elbow = (X - 26, 0, yoke_z + 16)
    head0 = (X - 56, 0, yoke_z + 26)
    tip = (X - 88, 0, yoke_z + 30)
    A.add("dm_steel", strut((X, 0, yoke_z + 10), elbow, 8.5, segments=10))
    A.add("dm_steel_light", strut(elbow, head0, 7.0, segments=10))
    A.add("dm_steel", strut(head0, tip, 8.5, segments=12))
    A.add("dm_steel_light", box((18, 18, 18), elbow, scale=9.0))
    A.add("dm_brass", transform(lathe_smooth([(10, -4), (11.5, 0), (11.5, 3), (10, 6)], segments=16),
                                elbow, _aim((X, 0, yoke_z), elbow)[0]))
    rot, _L = _aim(head0, tip)
    for i in range(4):
        t = 0.16 + 0.22 * i
        cen = (head0[0] + (tip[0] - head0[0]) * t, 0.0,
               head0[2] + (tip[2] - head0[2]) * t)
        A.add("dm_copper", transform(torus_arc(9.0, 2.4, seg_u=18, seg_v=6), cen, rot))
    A.add("dm_steel_light", transform(lathe_smooth([(10, 0), (9, 7), (6.5, 12)], segments=18),
                                      tip, rot))
    A.add("dm_energy", sphere(7.0, (X - 95, 0, yoke_z + 31), segments=14, rings=7))
    A.add("dm_glow", sphere(4.2, (X - 99, 0, yoke_z + 31), segments=10, rings=5))
    for k in range(3):
        a = math.tau * k / 3
        A.add("dm_brass", strut((X - 86 + 8 * math.cos(a), 8 * math.sin(a), yoke_z + 30),
                                (X - 100 + 5 * math.cos(a), 5 * math.sin(a), yoke_z + 30),
                                1.4, segments=6))
    # hoses from the head back down the column and off the foot
    A.extend(bundle((X - 60, 10, yoke_z + 16), (X + 10, 14, z0 + 40), n=3, radius=1.3, sag=18))
    A.extend(bundle((X - 20, -14, yoke_z - 10), (X + 12, -16, z0 + 30), n=2, radius=1.2, sag=10))
    A.extend(bundle((X + 16, -20, z0 + 24), (X + 56, -52, z0 + 4), n=3, radius=1.3, sag=8))
    # guard rail around the foot
    for k in range(4):
        a = math.tau * k / 4 + math.pi / 4
        c, s_ = math.cos(a), math.sin(a)
        A.add("dm_yellow", strut((X + 34 * c, 30 * s_, z0 + 6), (X + 34 * c, 30 * s_, z0 + 26),
                                 1.4, segments=6))
    return A


# --------------------------------------------------------------------------- #
# consoles
# --------------------------------------------------------------------------- #


def console(main=True, at=(0.0, 0.0)):
    """Operator desk built from the console concept sheet.

    Facing +X (the operator stands at +X).  `lx` is depth, `ly` width, `lz` out of
    the panel plane, so every control is placed in panel space and tilted with it.
    """
    A = Asm()
    w = 104.0 if main else 70.0
    d = 54.0 if main else 46.0
    body_h = 46.0 if main else 38.0
    X, Y = at
    z0 = DECK_TOP
    tilt = 32.0
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    top_z = z0 + 12 + body_h

    def ptop(lx, ly, lz):
        return (X + lx * ca + lz * sa, Y + ly, top_z + (-lx * sa + lz * ca))

    def pon(sx, sy, sz, lx, ly, lz, scale=12.0, art=False):
        kw = dict(art_faces=("+z",)) if art else {}
        return transform(box((sx, sy, sz), (0, 0, 0), scale=(1.0 if art else scale), **kw),
                         ptop(lx, ly, lz), (0, tilt, 0))

    # ---- plinth, cabinet, cheeks -----------------------------------------
    A.add("dm_steel_light", box((d + 12, w + 12, 6), (X, Y, z0 + 3), scale=20.0))
    A.add("dm_hazard", box((d + 14, w + 14, 3.5), (X, Y, z0 + 7.5), scale=30.0))
    A.add("dm_steel", box((d, w, body_h), (X, Y, z0 + 9 + body_h / 2), scale=26.0))
    # angled side cheeks (the trapezoid silhouette from the concept)
    for sy in (-1, 1):
        A.add("dm_steel_light",
              transform(box((d * 1.02, 4.0, body_h * 0.92), (0, 0, 0), scale=18.0),
                        (X, Y + sy * (w / 2 + 1.4), z0 + 9 + body_h / 2), (0, 0, 0)))
        A.add("dm_galv", box((d * 0.74, 1.8, body_h * 0.62),
                             (X - 1, Y + sy * (w / 2 + 3.4), z0 + 32), scale=16.0))
        A.add("dm_brass", bolt_ring(9, 0, n=4, r=1.2,
                                    center=(X - 1, Y + sy * (w / 2 + 4.6), z0 + 32)))
        hx = X + d * 0.42
        A.add("dm_orange", strut((hx, Y + sy * (w / 2 + 4), z0 + 30),
                                 (hx, Y + sy * (w / 2 + 4), z0 + 58), 1.7, segments=8))
        A.add("dm_orange", strut((hx, Y + sy * (w / 2 + 4), z0 + 58),
                                 (hx - 16, Y + sy * (w / 2 + 4), z0 + 58), 1.7, segments=8))

    # ---- front face: hazard plate, grille, drawers, label ----------------
    A.add("dm_hazard", plate((1.2, w * 0.52, 12), (X + d / 2 + 0.8, Y - w * 0.10, z0 + 21),
                             scale=1.0))
    A.add("dm_black", box((1.0, w * 0.20, 16), (X + d / 2 + 0.3, Y + w * 0.31, z0 + 33),
                          scale=10.0))
    for i in range(5):
        A.add("dm_steel_light", box((1.8, w * 0.17, 1.3),
                                    (X + d / 2 + 1.2, Y + w * 0.31, z0 + 26 + i * 3.6),
                                    scale=8.0))
    A.add("dm_steel_light", box((2.6, w * 0.22, 13), (X + d / 2 + 1.0, Y - w * 0.33,
                                                      z0 + 30), scale=10.0))
    A.add("dm_orange", box((3.4, w * 0.16, 1.8), (X + d / 2 + 2.2, Y - w * 0.33,
                                                  z0 + 32), scale=8.0))
    A.add("dm_label", plate((0.9, 34, 13), (X + d / 2 + 1.4, Y - w * 0.30, z0 + 14),
                            scale=1.0))
    for i in range(2):                                   # drawer stack, brass pulls
        A.add("dm_steel_light", box((2.0, w * 0.20, 11),
                                    (X + d / 2 + 1.0, Y - w * 0.06, z0 + 14 + i * 14),
                                    scale=10.0))
        A.add("dm_brass", box((1.4, 9, 1.8), (X + d / 2 + 2.3, Y - w * 0.06,
                                              z0 + 14 + i * 14), scale=8.0))
    A.add("dm_black", box((2.6, w * 0.94, 5.0), (X + d / 2 - 1.2, Y, z0 + 11.5), scale=10.0))
    for sy in (-1, 1):                                   # stiffener ribs
        A.add("dm_steel_light", box((2.2, 4.0, body_h * 0.86),
                                    (X + d / 2 + 0.6, Y + sy * (w * 0.42), z0 + 9 + body_h / 2),
                                    scale=10.0))

    # ---- sloped panel ----------------------------------------------------
    A.add("dm_steel", pon(40, w - 6, 5.0, -2, 0, 13, scale=24.0))
    A.add("dm_black", pon(35, w - 14, 1.0, -2, 0, 15.8, scale=10.0))

    # ---- rear hood with the CRTs recessed into its face ------------------
    hood_h = 38.0 if main else 32.0
    hood_d = 26.0
    hz = -0.5 + hood_h / 2.0                  # hood centre, measured off the panel plane
    A.add("dm_steel_light", pon(hood_d, w - 26, hood_h, -23, 0, hz, scale=22.0))
    A.add("dm_steel", pon(hood_d + 3, w - 22, 4.5, -23, 0, -0.5 + hood_h + 2.2, scale=16.0))
    A.add("dm_galv", pon(hood_d + 2, 3.0, hood_h + 5, -23 + hood_d / 2 + 1.0, 0,
                         -0.5 + hood_h / 2, scale=12.0))       # centre divider
    screens = 2 if main else 1
    sw = 26.0 if main else 30.0
    for i in range(screens):
        ly = (-25.0 if i == 0 else 25.0) if main else 0.0
        front = -23 + hood_d / 2.0        # hood face nearest the operator
        A.add("dm_black", pon(3.0, sw + 8, hood_h - 10, front - 1.5, ly, hz, scale=8.0))
        A.add("dm_screen", pon(1.6, sw, hood_h - 16, front + 0.4, ly, hz,
                               art=True))                     # glowing CRT face
        A.add("dm_steel_light", pon(2.2, sw + 10, 1.8, front + 0.6, ly,
                                    hz + (hood_h - 6) / 2, scale=8.0))   # bezel lip
        A.add("dm_steel_light", pon(2.2, sw + 10, 1.8, front + 0.6, ly,
                                    hz - (hood_h - 6) / 2, scale=8.0))
        for sy in (-1, 1):                                     # bezel screws
            A.add("dm_brass", transform(cylinder(1.5, 1.2, (0, 0, 0), segments=6),
                                        ptop(front + 1.0, ly + sy * (sw / 2 + 4.5),
                                             hz + (hood_h - 8) / 2), (0, tilt + 90, 0)))
            A.add("dm_brass", transform(cylinder(1.5, 1.2, (0, 0, 0), segments=6),
                                        ptop(front + 1.0, ly + sy * (sw / 2 + 4.5),
                                             hz - (hood_h - 8) / 2), (0, tilt + 90, 0)))
        A.add("dm_lamp_amber", transform(cylinder(1.6, 1.4, (0, 0, 0), segments=8),
                                         ptop(front + 0.9, ly - sw / 2 - 1.0,
                                              hz - (hood_h - 6) / 2 - 3.0), (0, tilt + 90, 0)))
    for i in range(3):                                         # hood cooling fins
        A.add("dm_galv", pon(hood_d * 0.92, 2.2, hood_h * 0.62, -20,
                             (i - 1) * (w * 0.26), hz + 1.0, scale=10.0))
    A.extend(bundle(ptop(-23 - hood_d / 2 + 2, w * 0.34, hz - 8),
                    (X - d / 2 - 26, Y + w * 0.42, z0 + 20), n=3, radius=1.2, sag=8))

    # ---- control cluster -------------------------------------------------
    # panel spans lx -22..18, ly -w/2..w/2; the hood face sits at lx -7,
    # so every control lives between lx -6 and 18.
    # emergency stop on a brass collar (front left)
    ex, ey = 12.0, -w / 2 + 13
    A.add("dm_brass", transform(torus_arc(7.4, 2.0, seg_u=20, seg_v=6),
                                ptop(ex, ey, 16.4), (0, tilt, 0)))
    A.add("dm_black", transform(cylinder(8.2, 1.6, (0, 0, 0), segments=14),
                                ptop(ex, ey, 16.7), (0, tilt, 0)))
    A.add("dm_lamp_red", transform(sphere(6.6, (0, 0, 0), segments=16, rings=8,
                                          scale=(1, 1, 0.62)),
                                   ptop(ex, ey, 19.6), (0, tilt, 0)))
    A.add("dm_lamp_green", transform(cylinder(1.8, 1.2, (0, 0, 0), segments=8),
                                     ptop(ex - 11, ey, 16.6), (0, tilt, 0)))
    A.add("dm_lamp_amber", transform(cylinder(1.8, 1.2, (0, 0, 0), segments=8),
                                     ptop(ex - 16, ey, 16.6), (0, tilt, 0)))
    # trackball in a raised bezel
    A.add("dm_steel_light", pon(11, 15, 2.2, 2.0, -w / 2 + 15, 16.5, scale=8.0))
    A.add("dm_black", transform(sphere(5.2, (0, 0, 0), segments=14, rings=7,
                                       scale=(1, 1, 0.7)),
                                ptop(2.0, -w / 2 + 15, 18.2), (0, tilt, 0)))
    # keyboard across the front
    A.add("dm_keyboard", pon(15, 46, 1.6, 9.0, -3.0, 16.9, art=True))
    A.add("dm_black", pon(17, 50, 0.9, 9.0, -3.0, 16.2, scale=8.0))
    # gate lever, front right
    lvx, lvy = 11.0, w / 2 - 21
    A.add("dm_black", pon(9, 13, 1.8, lvx, lvy, 16.5, scale=8.0))
    A.add("dm_brass", transform(torus_arc(4.8, 1.2, seg_u=14, seg_v=5),
                                ptop(lvx, lvy, 16.8), (0, tilt, 0)))
    A.add("dm_galv", transform(cylinder(1.6, 15, (0, 0, 0), segments=8),
                               ptop(lvx, lvy, 23.0), (0, tilt - 16, 0)))
    A.add("dm_black", transform(cylinder(2.7, 9, (0, 0, 0), segments=10),
                                ptop(lvx + 4.0, lvy, 30.0), (0, tilt - 16, 0)))
    # knob column (middle-left)
    for i in range(4):
        ly = -w / 2 + 32 + i * 11.0
        A.add("dm_brass", transform(torus_arc(3.2, 0.9, seg_u=12, seg_v=5),
                                    ptop(4.0, ly, 16.5), (0, tilt, 0)))
        A.add("dm_black", transform(cylinder(2.7, 3.0, (0, 0, 0), segments=12,
                                            radius_top=2.1),
                                    ptop(4.0, ly, 18.0), (0, tilt, 0)))
        A.add("dm_yellow", transform(box((0.9, 2.2, 0.8), (0, 0, 0), scale=6.0),
                                     ptop(4.0, ly, 19.6), (0, tilt, 0)))
    # toggle bank (middle-right)
    for i in range(6):
        ly = -w / 2 + 32 + i * 11.0
        A.add("dm_black", transform(box((5.0, 5.0, 1.3), (0, 0, 0), scale=6.0),
                                    ptop(-3.0, ly, 16.5), (0, tilt, 0)))
        A.add("dm_galv", transform(cylinder(1.0, 4.6, (0, 0, 0), segments=6),
                                   ptop(-3.0, ly, 18.6), (0, tilt + 22, 0)))
    # dials (back row, clear of the hood)
    for i in range(4):
        lx = -2.0 + (i // 2) * 0.0
        ly = 2.0 + i * 12.0
        A.add("dm_brass", transform(torus_arc(7.4, 1.4, seg_u=16, seg_v=6),
                                    ptop(lx, ly, 16.5), (0, tilt, 0)))
        A.add("dm_gauge", pon(7.6, 7.6, 0.9, lx, ly, 16.9, art=True))
    # hazard-striped guard bar across the front of the panel
    A.add("dm_hazard", pon(2.6, w - 18, 2.8, 16.4, 0, 18.0, scale=1.0))
    A.add("dm_steel_light", pon(3.4, w - 16, 2.4, 17.6, 0, 16.9, scale=10.0))
    # square push-button pad (front left, under the e-stop)
    for i in range(3):
        for j in range(2):
            A.add("dm_black", transform(box((4.2, 4.2, 1.2), (0, 0, 0), scale=6.0),
                                        ptop(15.0, -w / 2 + 26 + j * 6.0,
                                             16.6 + i * 0.0), (0, tilt, 0)))
            A.add(["dm_lamp_amber", "dm_lamp_green"][j],
                  transform(cylinder(1.5, 1.0, (0, 0, 0), segments=8),
                            ptop(15.0, -w / 2 + 26 + j * 6.0, 17.5), (0, tilt, 0)))
    # pilot lamp row along the hood edge
    for i in range(5):
        ly = -18.0 + i * 10.0
        mat = ("dm_lamp_green", "dm_lamp_amber", "dm_lamp_red",
               "dm_lamp_amber", "dm_lamp_green")[i]
        A.add("dm_black", transform(box((5.4, 5.4, 1.2), (0, 0, 0), scale=6.0),
                                    ptop(-5.5, ly, 16.5), (0, tilt, 0)))
        A.add(mat, transform(sphere(2.1, (0, 0, 0), segments=10, rings=5,
                                    scale=(1, 1, 0.7)),
                             ptop(-5.5, ly, 17.6), (0, tilt, 0)))

    # ---- work light ------------------------------------------------------
    lx, ly = X - d * 0.30, Y + w / 2 - 9
    A.add("dm_steel_light", cylinder(4.4, 5, (lx, ly, z0 + 9 + body_h + 4.5), segments=10))
    A.add("dm_galv", cable((lx, ly, z0 + 14 + body_h), (lx + 9, ly - 3, z0 + 32 + body_h),
                           radius=1.1, sag=-6))
    A.add("dm_steel_light", lathe_smooth([(6, 0), (5, 4), (3, 7)], segments=14,
                                         center=(lx + 9, ly - 3, z0 + 30 + body_h)))
    A.add("dm_glow", cylinder(3.6, 1.2, (lx + 9, ly - 3, z0 + 30 + body_h), segments=14))

    # ---- cable looms to the floor ---------------------------------------
    A.extend(bundle((X - d / 2 - 2, Y - 16, z0 + 26), (X - d / 2 - 40, Y - 52, z0 + 4),
                    n=4, radius=1.3, sag=10))
    A.extend(bundle((X - d / 2 - 2, Y + 12, z0 + 20), (X - d / 2 - 30, Y + 56, z0 + 4),
                    n=3, radius=1.2, sag=8))
    A.add("dm_cable_black", ring_xf(7.0, 1.5, (X - d / 2 - 14, Y + 36, z0 + 4),
                                    rot=(90, 0, 0), seg_u=16, seg_v=6))
    return A


def terminal(at=(0.0, 0.0), az=0.0):
    """Standing operator terminal: pedestal, raked button deck, hooded CRT.

    Built with the same panel-space helpers as `console()`, so the controls always
    sit on the raked plate instead of floating inside it.
    """
    A = Asm()
    X, Y = at
    z0 = DECK_TOP
    w, d = 34.0, 40.0
    body_h = 40.0
    tilt = 30.0
    ca, sa = math.cos(math.radians(tilt)), math.sin(math.radians(tilt))
    base_z = z0 + 8 + body_h

    def ptop(lx, ly, lz):
        return (X + lx * ca + lz * sa, Y + ly, base_z + (-lx * sa + lz * ca))

    def pon(sx, sy, sz, lx, ly, lz, scale=12.0, art=False):
        kw = dict(art_faces=("+z",)) if art else {}
        return transform(box((sx, sy, sz), (0, 0, 0), scale=(1.0 if art else scale), **kw),
                         ptop(lx, ly, lz), (0, tilt, 0))

    # plinth + pedestal
    A.add("dm_steel_light", box((d + 8, w + 8, 5), (X, Y, z0 + 2.5), scale=18.0))
    A.add("dm_hazard", box((d + 10, w + 10, 3), (X, Y, z0 + 6.5), scale=30.0))
    A.add("dm_steel", box((d, w, body_h), (X, Y, z0 + 8 + body_h / 2), scale=22.0))
    A.add("dm_steel_light", box((d + 3, w + 3, 3.5), (X, Y, z0 + 8 + body_h + 1.7),
                                scale=18.0))
    # front panel details: label, vent, kick plate
    A.add("dm_label", plate((0.9, 20, 9), (X + d / 2 + 0.7, Y - 3, z0 + 26), scale=1.0))
    A.add("dm_black", box((1.4, 18, 9), (X + d / 2 + 0.5, Y + 8, z0 + 26), scale=10.0))
    for i in range(3):
        A.add("dm_steel_light", box((2.0, 15, 1.2), (X + d / 2 + 1.1, Y + 8,
                                                     z0 + 23 + i * 3.0), scale=6.0))
    A.add("dm_black", box((1.2, w * 0.8, 4.0), (X + d / 2 - 0.4, Y, z0 + 11), scale=8.0))

    # raked control deck
    A.add("dm_steel", pon(30, w - 4, 4.5, 0, 0, 2.0, scale=20.0))
    A.add("dm_black", pon(26, w - 8, 0.8, 0, 0, 4.4, scale=10.0))
    lamp_cycle = ("dm_lamp_green", "dm_lamp_amber", "dm_lamp_red",
                  "dm_lamp_green", "dm_lamp_amber")
    for i in range(4):
        for j in range(4):
            lx, ly = -0.5 + j * 3.5, -10.5 + i * 4.7
            A.add("dm_black", pon(3.0, 3.0, 1.0, lx, ly, 4.9, scale=6.0))
            A.add(lamp_cycle[(i * 5 + j) % 5],
                  transform(cylinder(1.05, 0.9, (0, 0, 0), segments=8),
                            ptop(lx, ly, 5.6), (0, tilt, 0)))
    for i in range(3):                                    # knob column, right side
        ly = 3.0 + i * 5.6
        A.add("dm_brass", transform(torus_arc(3.4, 0.9, seg_u=12, seg_v=5),
                                    ptop(6.5, ly, 4.9), (0, tilt, 0)))
        A.add("dm_black", transform(cylinder(2.8, 2.8, (0, 0, 0), segments=10),
                                    ptop(6.5, ly, 6.2), (0, tilt, 0)))
    A.add("dm_lamp_red", transform(sphere(2.4, (0, 0, 0), segments=12, rings=6,
                                          scale=(1, 1, 0.7)),
                                   ptop(-9.0, -w / 2 + 5.0, 5.4), (0, tilt, 0)))

    # hood with the CRT, facing the operator
    A.add("dm_steel_light", pon(18, w - 8, 24, -16.5, 0, 18, scale=20.0))
    A.add("dm_steel", pon(20, w - 5, 4.0, -16.5, 0, 30.5, scale=14.0))
    A.add("dm_black", pon(3.0, 24, 15, -8.0, 0, 18, scale=8.0))
    A.add("dm_screen", pon(1.6, 22, 13, -6.8, 0, 18, art=True))
    A.add("dm_steel_light", pon(2.4, 26, 1.8, -6.6, 0, 26.0, scale=8.0))
    A.add("dm_lamp_amber", transform(cylinder(1.2, 1.2, (0, 0, 0), segments=8),
                                     ptop(-6.4, -12.0, 10.0), (0, tilt + 90, 0)))
    # side grab handles
    for sy in (-1, 1):
        A.add("dm_orange", strut((X - 2, Y + sy * (w / 2 + 2.5), z0 + 26),
                                 (X - 2, Y + sy * (w / 2 + 2.5), z0 + 44), 1.4, segments=7))
        A.add("dm_orange", strut((X - 2, Y + sy * (w / 2 + 2.5), z0 + 44),
                                 (X + 12, Y + sy * (w / 2 + 2.5), z0 + 44), 1.4, segments=7))
    # cables into the floor behind
    A.extend(bundle(ptop(-20, 8, 14), (X - d / 2 - 22, Y + 26, z0 + 2.4),
                    n=3, radius=0.9, sag=2.0))
    A.extend(bundle(ptop(-20, -8, 12), (X - d / 2 - 18, Y - 22, z0 + 2.4),
                    n=2, radius=0.85, sag=1.6))
    return A.xf(rot=(0, 0, az))


# --------------------------------------------------------------------------- #
# cooling tanks, piping, cable runs
# --------------------------------------------------------------------------- #


def tank(angle, R=206.0):
    """Coolant tank on the service ring (r=150 put it inside the glass cell)."""
    A = Asm()
    a = math.radians(angle)
    c, s = math.cos(a), math.sin(a)
    cx, cy = R * c, R * s
    z0 = DECK_TOP
    # body
    A.add("dm_rust", lathe_smooth([(30, 0), (34, 6), (34, 96), (30, 104), (22, 110), (22, 116)],
                                  segments=26, center=(cx, cy, z0)))
    A.add("dm_steel_light", ring_xf(34.5, 2.2, (cx, cy, z0 + 22), seg_u=26, seg_v=8))
    A.add("dm_steel_light", ring_xf(34.5, 2.2, (cx, cy, z0 + 78), seg_u=26, seg_v=8))
    A.add("dm_hazard", cylinder(35.4, 10, (cx, cy, z0 + 50), segments=26, scale=36))
    A.add("dm_brass", bolt_ring(30, z0 + 116, n=8, r=1.7, center=(cx, cy, 0)))
    A.add("dm_steel", cylinder(12, 10, (cx, cy, z0 + 122), segments=12))
    A.add("dm_lamp_green", sphere(3.2, (cx, cy, z0 + 128), segments=10, rings=5))
    # feet + bands + a gauge
    for k in range(4):
        aa = math.tau * k / 4 + 0.4
        A.add("dm_steel_light", strut((cx + 24 * math.cos(aa), cy + 24 * math.sin(aa), z0 + 6),
                                      (cx + 40 * math.cos(aa), cy + 40 * math.sin(aa), z0 + 2),
                                      4.0, segments=8))
    A.add("dm_glass", lathe_smooth([(7, -2), (8, 0), (8, 3), (7, 5)], segments=16,
                                   center=(cx + 32 * c, cy + 32 * s, z0 + 70)))
    A.add("dm_brass", ring_xf(8.4, 1.0, (cx + 32 * c, cy + 32 * s, z0 + 70), seg_u=16, seg_v=6))
    # piping out of the tank
    A.add("dm_rust", strut((cx, cy, z0 - 4), (cx + 40 * c, cy + 40 * s, z0 + 40), 4.0, segments=10))
    wheels = (cx + 40 * c, cy + 40 * s, z0 + 62)
    A.add("dm_steel_light", strut((cx + 40 * c, cy + 40 * s, z0 + 40), wheels, 2.0, segments=8))
    A.add("dm_orange", ring_xf(9.0, 1.6, wheels, rot=(0, 90, 0), seg_u=18, seg_v=6))
    for k in range(4):
        aa = math.tau * k / 4
        A.add("dm_orange", strut(wheels,
                                 (wheels[0], wheels[1] + 8.2 * math.sin(aa),
                                  wheels[2] + 8.2 * math.cos(aa)), 0.9, segments=5))
    return A


def piping():
    A = Asm()
    R = 226.0
    z = 62.0
    for k in range(8):
        a0 = math.tau * k / 8
        a1 = math.tau * (k + 1) / 8
        p0 = (R * math.cos(a0), R * math.sin(a0), z)
        p1 = (R * math.cos(a1), R * math.sin(a1), z)
        A.add("dm_rust", strut(p0, p1, 5.0, segments=10))
        pm = ((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, z)
        A.add("dm_steel_light", box((16, 16, 12), (pm[0], pm[1], z - 8), scale=12.0))
        A.add("dm_steel_light", strut((pm[0], pm[1], z - 4), (pm[0], pm[1], DECK_TOP + 2),
                                      3.0, segments=8))
        A.add("dm_brass", ring_xf(6.0, 1.6, pm, rot=(90, 0, 0), seg_u=16, seg_v=6))
    # two valve stations
    for a_deg in (30.0, 210.0):
        a = math.radians(a_deg)
        cx, cy = R * math.cos(a), R * math.sin(a)
        A.add("dm_steel_light", cylinder(10, 30, (cx, cy, z + 8), segments=14))
        A.add("dm_orange", ring_xf(12.0, 2.0, (cx, cy, z + 30), seg_u=20, seg_v=6))
        for k in range(4):
            aa = math.tau * k / 4
            A.add("dm_orange", strut((cx, cy, z + 30),
                                     (cx + 11.0 * math.cos(aa), cy + 11.0 * math.sin(aa), z + 30),
                                     1.2, segments=5))
        A.add("dm_hazard", box((14, 14, 3), (cx, cy, z + 20), scale=10.0))
    return A


def cable_run():
    """Standalone floor cable bundle, 96 units long, centred on the origin."""
    A = Asm()
    for i in range(5):
        y = (i - 2) * 5.0
        A.add(["dm_cable_black", "dm_cable_red", "dm_cable_orange"][i % 3],
              bp.tube([(-48, y, 1.6 + 0.4 * (i % 2)), (-24, y + 1.5, 3.4),
                       (0, y - 1.0, 2.2), (24, y + 1.0, 3.6), (48, y, 1.6)], 1.7,
                      segments=8))
    for x in (-36, -12, 12, 36):
        A.add("dm_steel", box((4, 30, 2.0), (x, 0, 4.6), scale=8.0))
    A.add("dm_hazard", box((6, 32, 1.0), (-44, 0, 0.6), scale=14.0))
    return A




# --------------------------------------------------------------------------- #
# deck furniture: one operator station, one door terminal, one cable run.
# Everything is placed by azimuth+radius, faces where it should face and is
# bolted down; the service ring carries trays, boxes, tanks and beacons.
# --------------------------------------------------------------------------- #

def _bolt_square(cx, cy, z, half=9.0, n=4, r=1.6):
    out = []
    for bx in (-1, 1):
        for by in (-1, 1):
            out += bolt((cx + bx * half, cy + by * half, z), r=r, h=1.4, segments=6)
    return out


def operator_platform():
    """The control console stands on its own bolted balcony off the deck rim.

    Why not on the deck: the ring between the cell kerb (r=162) and the railing
    (r=240) is only 2 m wide, while a console is 2.6 m deep — on the deck it hung
    through the glass cell.  The balcony is a steel deck cantilevered off the rim
    beam on four brackets, carried by two anchored legs, with its own railing tied
    into the deck railing, a floor gland behind the desk and an under-slung cable
    tray that lands in a junction box on the deck ring.
    """
    A = Asm()
    inner, outer = 244.0, 404.0          # radial extent (244…404 = 4 m)
    half_w = 110.0                       # tangential half width (220 = 5.6 m)
    cx = (inner + outer) / 2.0
    depth = outer - inner

    # --- deck plate, grating, hazard border --------------------------------
    A.add("dm_steel", box((depth, 2 * half_w, 6.0), (cx, 0.0, 30.0), scale=26.0))
    A.add("dm_grating", box((depth - 8, 2 * half_w - 8, 1.6), (cx, 0.0, 33.6), scale=30.0))
    A.add("dm_hazard", box((3.0, 2 * half_w, 1.4), (outer - 1.5, 0.0, 35.4), scale=34.0))
    for sy in (-1, 1):
        A.add("dm_hazard", box((depth - 4, 3.0, 1.4), (cx, sy * (half_w - 1.5), 35.4),
                               scale=30.0))
    # --- frame: two radial main beams and two cross beams ------------------
    for sy in (-1, 1):
        A.add("dm_steel", box((depth - 18, 10.0, 16.0), (cx, sy * (half_w - 20.0), 20.0),
                              scale=22.0))
    for x in (inner + 8.0, outer - 10.0):
        A.add("dm_steel", box((9.0, 2 * half_w - 26.0, 11.0), (x, 0.0, 22.0), scale=16.0))
    # --- two legs on anchor plates, with knee braces -----------------------
    for sy in (-1, 1):
        lx, ly = outer - 12.0, sy * (half_w - 18.0)
        A.add("dm_steel_light", cylinder(6.5, 26.0, (lx, ly, 13.0), segments=12))
        A.add("dm_steel_light", box((30, 30, 4.5), (lx, ly, 2.2), scale=14.0))
        for bx in (-1, 1):
            for by in (-1, 1):
                A.add("dm_brass", bolt((lx + bx * 10.0, ly + by * 10.0, 4.4),
                                       r=1.8, h=1.5, segments=6))
        A.add("dm_steel", strut((lx, ly, 12.0), (lx - 40.0, ly, 28.0), 3.0, segments=8))
        A.add("dm_steel", strut((lx, ly, 12.0), (lx, ly * 0.45, 28.0), 2.6, segments=8))
    # --- four brackets bolting the inner edge to the deck rim beam ---------
    for sy in (-1, 1):
        for x in (inner + 4.0, inner + 46.0):
            A.add("dm_steel_light", box((16.0, 11.0, 22.0), (x, sy * (half_w - 12.0), 21.0),
                                        scale=12.0))
            for by in (-1, 1):
                A.add("dm_brass", bolt((x, sy * (half_w - 12.0) + by * 6.5, 32.4),
                                       r=1.4, h=1.3, segments=6))
    # --- railing: outer edge and both sides, opening toward the deck -------
    posts = [(outer - 3.0, half_w - 6.0 - i * (2 * half_w - 12.0) / 4.0) for i in range(5)]
    for sy in (-1, 1):
        posts += [(x, sy * (half_w - 6.0)) for x in (inner + 8.0, inner + 52.0, outer - 3.0)]
    for (px, py) in posts:
        A.add("dm_steel_light", cylinder(2.2, 40.0, (px, py, 56.0), segments=8))
        A.add("dm_steel_light", box((8, 8, 2.4), (px, py, 37.2), scale=8.0))
        A.add("dm_brass", bolt((px, py, 38.8), r=1.3, h=1.2, segments=6))
    ys = [half_w - 6.0 - i * (2 * half_w - 12.0) / 4.0 for i in range(5)]
    xs = (inner + 8.0, inner + 52.0, outer - 3.0)
    for z, rad in ((76.0, 1.8), (58.0, 1.5)):
        for y0, y1 in zip(ys, ys[1:]):
            A.add("dm_orange", strut((outer - 3.0, y0, z), (outer - 3.0, y1, z), rad,
                                     segments=8))
        for sy in (-1, 1):
            for x0, x1 in zip(xs, xs[1:]):
                A.add("dm_orange", strut((x0, sy * (half_w - 6.0), z),
                                         (x1, sy * (half_w - 6.0), z), rad, segments=8))
        # returns that tie the balcony rail into the deck railing ends
        for sy in (-1, 1):
            A.add("dm_orange", strut((inner + 8.0, sy * (half_w - 6.0), z),
                                     (inner - 14.0, sy * 74.0, z - 2.0), rad, segments=8))
    for sy in (-1, 1):
        A.add("dm_hazard", box((depth - 26.0, 1.6, 8.0), (cx + 8.0, sy * (half_w - 6.0), 42.0),
                               scale=26.0))
    # --- threshold plate where the balcony meets the deck ------------------
    A.add("dm_steel", box((24.0, 100.0, 5.0), (inner - 7.0, 0.0, 33.0), scale=18.0))
    A.add("dm_hazard", box((3.0, 100.0, 1.2), (inner - 18.0, 0.0, 36.2), scale=24.0))

    # --- the console itself: faces the core ---------------------------------
    A.extend(console(main=True, at=(0.0, 0.0)).xf(rot=(0.0, 0.0, 180.0))
             .xf(move=(300.0, 0.0, 0.0)))
    for sy in (-1, 1):                       # anchor bolts beside the console plinth
        for dx in (-24.0, 24.0):
            A.add("dm_brass", bolt((300.0 + dx, sy * 62.0, 37.2), r=1.5, h=1.3, segments=6))
    # floor gland and cable drop behind the desk
    A.add("dm_steel_light", box((16, 16, 2.6), (366.0, 0.0, 37.0), scale=10.0))
    for bx in (-1, 1):
        for by in (-1, 1):
            A.add("dm_brass", bolt((366.0 + bx * 5.5, by * 5.5, 38.6), r=1.2, h=1.1,
                                   segments=6))
    A.extend(bundle((366.0, 0.0, 38.0), (330.0, 0.0, 25.0), n=4, radius=1.2, sag=3.0,
                    spread=3.0))
    # --- under-slung cable tray landing at the deck rim --------------------
    A.add("dm_galv", box((104.0, 8.0, 4.0), (308.0, 0.0, 24.0), scale=18.0))
    for x in (268.0, 308.0, 348.0):
        A.add("dm_steel_light", box((5.0, 18.0, 3.0), (x, 0.0, 26.8), scale=8.0))
    A.extend(bundle((356.0, 0.0, 25.5), (302.0, 0.0, 25.5), n=3, radius=1.1, sag=1.2))
    A.add("dm_rust", cylinder(4.6, 7.0, (246.0, 0.0, 24.0), segments=12))
    return place(A, 290.0, 0.0, face_inward=False)


def deck_service():
    """Terminal at the service door, coolant tanks, beacons and a floor cable run."""
    A = Asm()
    # access-control terminal beside the cell door: it stands on the walkway with
    # its screen across it, so the operator reads it while the door stays clear
    term = Asm([(m, t) for m, t in terminal(at=(0.0, 0.0)).items])
    for bx in (-1, 1):
        for by in (-1, 1):
            term.add("dm_brass", bolt((bx * 15.0, by * 12.0, 1.2), r=1.5, h=1.3, segments=6))
    A.extend(place(term, 221.0, 205.0, face_inward=False, extra_yaw=90.0))
    # its cable drops behind the desk and runs to the end of the nearest tray
    A.extend(bundle(_az_xy(221.0, 214.0) + (40.0,), _az_xy(192.0, 206.0) + (38.0,),
                    n=3, radius=1.1, sag=3.0, spread=3.0))
    A.add("dm_steel", box((5, 14, 2.4), _az_xy(206.0, 210.0) + (DECK_SURFACE + 3.2,),
                          scale=8.0))
    # junction box where the platform cable lands on the deck ring
    A.extend(place(junction_box(), 290.0, 222.0, face_inward=True))
    # two coolant tanks on the service ring, clear of trays and pylons
    for ang in (-110.0, 110.0):
        A.extend(tank(ang))
        x, y = _az_xy(ang, 206.0)
        for bx in (-1, 1):
            for by in (-1, 1):
                A.add("dm_brass", bolt((x + bx * 30.0, y + by * 30.0, DECK_SURFACE + 1.2),
                                       r=1.8, h=1.5, segments=6))
    return A


def deck_railing():
    """Pipe railing and a rusty service pipe around the deck rim (stair gap at +X)."""
    A = Asm()
    R = RING_R_RAIL
    # two openings: the stair landing at +X and the operator platform at -70 deg
    arcs = ((14.5, 268.0), (312.0, 345.5))
    for a0, a1 in arcs:
        n = max(3, int(round((a1 - a0) / 18.0)))
        for i in range(n + 1):
            a = math.radians(a0 + (a1 - a0) * i / n)
            x, y = R * math.cos(a), R * math.sin(a)
            A.add("dm_steel_light", cylinder(2.0, 34, (x, y, 36 + 17), segments=8))
            A.add("dm_steel_light", box((7, 7, 2.4), (x, y, 36 + 1.2), scale=8.0))
            A.add("dm_brass", bolt((x, y, 38.6), r=1.4, h=1.3, segments=6))
        for z, minor in ((68.0, 1.7), (53.0, 1.4)):
            A.add("dm_galv", torus_arc(R, minor, u0=a0, u1=a1, seg_u=44, seg_v=7,
                                       center=(0, 0, z)))
        A.add("dm_hazard", torus_arc(R, 1.0, u0=a0, u1=a1, seg_u=44, seg_v=5,
                                     center=(0, 0, 44.0)))
    # rusty service pipe hugging the rim, with hangers
    # the service pipe stops at the stair gap instead of cutting across its mouth
    for u0, u1 in ((15.5, 267.5), (312.5, 344.5)):
        A.add("dm_rust", torus_arc(R - 9, 4.2, u0=u0, u1=u1, seg_u=44, seg_v=9,
                                   center=(0, 0, 26.0)))
        for u in (u0, u1):                        # flanged ends either side of a gap
            a = math.radians(u)
            x, y = (R - 9) * math.cos(a), (R - 9) * math.sin(a)
            A.add("dm_rust", cylinder(5.4, 3.0, (x, y, 26.0), segments=12))
            A.add("dm_steel", box((9, 4, 14), (x, y, 32.0), scale=8.0))
    for i in range(8):
        a = math.radians(30.0 + 42.0 * i)
        x, y = (R - 9) * math.cos(a), (R - 9) * math.sin(a)
        A.add("dm_steel", box((9, 4, 12), (x, y, 30.0), scale=8.0))
        A.add("dm_brass", cylinder(5.0, 3.0, (x, y, 26.0), segments=10))
    return A


def warning_posts():
    """Four beacons on the service ring — outside the cell, clear of the stair."""
    A = Asm()
    for az in (65.0, 155.0, 245.0, 325.0):
        a = math.radians(az)
        x, y = RING_R_WALK * 0.95 * math.cos(a), RING_R_WALK * 0.95 * math.sin(a)
        A.add("dm_steel_light", cylinder(4.0, 46, (x, y, DECK_TOP + 23), segments=10))
        A.add("dm_hazard", cylinder(4.4, 10, (x, y, DECK_TOP + 34), segments=10, scale=22))
        A.add("dm_lamp_amber", sphere(4.2, (x, y, DECK_TOP + 50), segments=12, rings=6))
        A.add("dm_steel_light", ring_xf(5.6, 0.9, (x, y, DECK_TOP + 50), rot=(90, 0, 0),
                                        seg_u=14, seg_v=6))
        A.add("dm_steel_light", box((14, 14, 3), (x, y, DECK_TOP + 2), scale=10.0))
        A.extend(bundle((x, y, DECK_TOP + 6), (x * 0.93, y * 0.93, DECK_TOP + 3), n=2,
                        radius=1.1, sag=2))
        A.add("dm_steel", box((5, 12, 2.4), (x * 0.95, y * 0.95, DECK_SURFACE + 3.4), scale=8.0))
    return A


# --------------------------------------------------------------------------- #
# assemblies -> props
# --------------------------------------------------------------------------- #


def build_props_spec():
    props = []

    rig = Asm()
    rig.extend(deck())
    rig.extend(deck_railing())
    rig.extend(warning_posts())
    rig.extend(cradle())
    rig.extend(sphere_and_cage())
    rig.extend(core_lightning())
    rig.extend(gyro_rings_built())
    rig.extend(ring_supports())
    rig.extend(gantry())
    rig.extend(hanging_cables())
    rig.extend(piping())
    for ang in (45.0, 135.0, 225.0, 315.0):
        rig.extend(pylon().xf(rot=(0, 0, ang)))
    for ang in (22.5, 112.5, 202.5, 292.5):
        rig.extend(upper_emitter(ang))
    rig.extend(operator_platform())
    rig.extend(deck_service())
    props.append({"name": "dm_core_rig", "asm": rig, "mass": 9000,
                  "surfaceprop": "metal", "note": "dark-matter core installation",
                  "variants": [{"name": "dm_core_rig_sealed", "asm": glass_cell(),
                                "note": "installation sealed in the armoured-glass cell"}]})

    props.append({"name": "dm_emitter_pod", "asm": emitter_pod(radial=0.0), "mass": 900,
                  "surfaceprop": "metal", "note": "containment emitter"})
    props.append({"name": "dm_console_main", "asm": console(main=True, at=(0.0, 0.0)),
                  "mass": 700, "surfaceprop": "metal", "note": "operator console, 2 screens"})
    props.append({"name": "dm_console_side", "asm": console(main=False, at=(0.0, 0.0)),
                  "mass": 420, "surfaceprop": "metal", "note": "operator console, 1 screen"})
    props.append({"name": "dm_cable_run", "asm": cable_run(), "mass": 120,
                  "surfaceprop": "metal", "note": "floor cable bundle, 96 units"})
    props.append({"name": "dm_terminal", "asm": terminal(at=(0.0, 0.0)), "mass": 320,
                  "surfaceprop": "metal", "note": "standing operator terminal"})
    return props


# --------------------------------------------------------------------------- #


def write_prop(spec, out_root):
    name = spec["name"]
    modelsrc = os.path.join(out_root, "modelsrc", "gr", "props", name)
    os.makedirs(modelsrc, exist_ok=True)
    groups = {}
    for mat, tris in spec["asm"].items:
        groups.setdefault(mat, []).extend(tris)
    if SMOOTH_ANGLE > 0.0:
        # Blender "shade smooth" + auto smooth: shared vertices get averaged
        # normals, creases sharper than SMOOTH_ANGLE stay flat.
        groups = {mat: bp.smooth_normals(tris, SMOOTH_ANGLE)
                  for mat, tris in groups.items()}

    ground_shift = 0.0
    if spec.get("ground", True):
        zmin = min(p[2] for tris in groups.values() for tri in tris for p in tri[:3])
        if abs(zmin) > 1e-6:
            ground_shift = zmin
            for mat, tris in list(groups.items()):
                groups[mat] = [((a[0], a[1], a[2] - zmin), (b[0], b[1], b[2] - zmin),
                                (c[0], c[1], c[2] - zmin), ua, ub, uc, n)
                               for a, b, c, ua, ub, uc, n in tris]

    parts, written = [], []
    for mat, tris in groups.items():
        if not tris:
            continue
        fname = f"{name}_{mat.replace('dm_', '')}.smd"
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
        fh.write(smd_text(box(tuple(size), tuple(centre), art_faces=(), chamfer=0.0),
                          f"{name}_phys"))
    with open(os.path.join(modelsrc, "idle.smd"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(smd_text([], f"{name}_idle"))

    modelname = f"gr/props/{name}/{name}.mdl"
    qc = qc_text(name, modelname, parts, CDMAT, spec.get("surfaceprop", "metal"),
                 mass=spec.get("mass", 500), solid=True, collision=True)
    with open(os.path.join(modelsrc, f"{name}.qc"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(qc)

    variants = []
    for var in spec.get("variants", []):
        vname = var["name"]
        vparts = list(parts)
        vwritten = []
        vgroups = {}
        for mat, tris in var["asm"].items:
            vgroups.setdefault(mat, []).extend(tris)
        if SMOOTH_ANGLE > 0.0:
            vgroups = {mat: bp.smooth_normals(tris, SMOOTH_ANGLE)
                       for mat, tris in vgroups.items()}
        vp = [p for tris in vgroups.values() for tri in tris for p in tri[:3]]
        vlo = [min(q[i] for q in vp) for i in range(3)]
        vhi = [max(q[i] for q in vp) for i in range(3)]
        # variants share the main model's origin: shift them exactly as the rig was
        zshift = ground_shift
        for mat, tris in vgroups.items():
            shifted = [((a[0], a[1], a[2] - zshift), (b[0], b[1], b[2] - zshift),
                        (c[0], c[1], c[2] - zshift), ua, ub, uc, nn)
                       for a, b, c, ua, ub, uc, nn in tris]
            fname = f"{vname}_{mat.replace('dm_', '')}.smd"
            with open(os.path.join(modelsrc, fname), "w", encoding="utf-8",
                      newline="\n") as fh:
                fh.write(smd_text(shifted, mat))
            vparts.append((mat, fname))
            vwritten.append({"material": mat, "smd": fname, "triangles": len(shifted)})
        vmodel = f"gr/props/{name}/{vname}.mdl"
        vqc = qc_text(vname, vmodel, vparts, CDMAT, spec.get("surfaceprop", "metal"),
                      mass=spec.get("mass", 500), solid=True, collision=True)
        with open(os.path.join(modelsrc, f"{vname}.qc"), "w", encoding="utf-8",
                  newline="\n") as fh:
            fh.write(vqc)
        allv = vp
        variants.append({"name": vname, "qc": os.path.join(modelsrc, f"{vname}.qc"),
                         "modelname": vmodel, "note": var.get("note", ""),
                         "parts": vwritten,
                         "bbox_units": [round(vhi[i] - vlo[i], 2) for i in range(3)],
                         "triangles": sum(w["triangles"] for w in vwritten)})

    return {"name": name, "qc": os.path.join(modelsrc, f"{name}.qc"), "modelname": modelname,
            "note": spec.get("note", ""), "parts": written, "variants": variants,
            "bbox_units": [round(v, 2) for v in size],
            "bbox_cm": [round(v * 2.54, 1) for v in size],
            "triangles": sum(w["triangles"] for w in written)}




def main(argv=None):
    ap = argparse.ArgumentParser(description="Build the ДМ-4 dark-matter core props")
    ap.add_argument("--out", default="/tmp/dm")
    ap.add_argument("--art", default=os.path.join("props", "darkmatter", "art"))
    ap.add_argument("--report")
    ap.add_argument("--skip-materials", action="store_true")
    ap.add_argument("--smooth-angle", type=float, default=40.0,
                    help="auto-smooth crease angle in degrees (0 = flat shading)")
    args = ap.parse_args(argv)

    global SMOOTH_ANGLE
    SMOOTH_ANGLE = float(args.smooth_angle)

    out_root = os.path.join(args.out, PACK)
    os.makedirs(out_root, exist_ok=True)
    report = {"pack": PACK, "compiled": False, "props": [], "materials": {}}
    if not args.skip_materials:
        _, report["materials"] = build_materials(MATERIALS, LIBDIR, args.art, out_root)
        print(f"[materials] {len(report['materials'])} vmt/vtf in {LIBDIR}/")

    for spec in build_props_spec():
        info = write_prop(spec, out_root)
        for var in info.pop("variants", []):
            report["props"].append(var)
            print(f"[prop] {var['name']:20s} {len(var['parts']):2d} smd  "
                  f"{var['triangles']:6d} tris  bbox {var['bbox_units']} in  (variant)")
        report["props"].append(info)
        print(f"[prop] {info['name']:20s} {len(info['parts']):2d} smd  "
              f"{info['triangles']:6d} tris  bbox {info['bbox_units']} in")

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
