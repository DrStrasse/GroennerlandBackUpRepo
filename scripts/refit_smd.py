#!/usr/bin/env python3
"""Refit Source SMD accessories to the body: rigid moves and radial "wrap".

Two operations, both applied to vertex positions only (nodes / skeleton /
triangle structure, weights and UVs are preserved byte-for-byte in meaning):

  transform  --translate / --scale about a pivot
  wrap       radial shrink-wrap of a garment (belt, strap, band) onto a
             reference mesh (the tunic/body): every vertex is moved along the
             ray from the model's Z axis so that the garment's inner surface
             sits `--margin` units above the body surface, keeping the garment's
             own cross-section relief (scaled by --relief).

Usage:
  python refit_smd.py --smd belt.smd --ref upper_long.smd --wrap --margin 0.15 \
      --out belt_fixed.smd --report
  python refit_smd.py --smd hat_cap.smd --translate 0 -0.2 -1.2 --out hat_cap_fixed.smd
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
import sys

import numpy as np

Z_BIN = 0.5            # inches
A_BIN = 2.0            # degrees
N_ANG = int(360 / A_BIN)


# --------------------------------------------------------------------------- #
def read_smd(path):
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        return fh.read().splitlines()


def vertex_indices(lines):
    """Indices of the lines that carry vertex positions (inside `triangles`)."""
    idx = []
    mode = None
    for i, raw in enumerate(lines):
        line = raw.strip()
        if not line:
            continue
        if line in ("nodes", "skeleton", "triangles"):
            mode = line
            continue
        if line == "end":
            mode = None
            continue
        if mode == "triangles" and len(line.split()) >= 9:
            idx.append(i)
    return idx


def positions(lines, idx):
    pts = np.empty((len(idx), 3))
    for k, i in enumerate(idx):
        p = lines[i].split()
        pts[k] = (float(p[1]), float(p[2]), float(p[3]))
    return pts


def write_positions(lines, idx, pts):
    out = list(lines)
    for k, i in enumerate(idx):
        p = out[i].split()
        # keep the original formatting of the numeric fields
        p[1] = f"{pts[k, 0]:.6f}"
        p[2] = f"{pts[k, 1]:.6f}"
        p[3] = f"{pts[k, 2]:.6f}"
        out[i] = " ".join(p)
    return out


def radius_field(pts, max_radius=None):
    """dict[(z_bin, angle_bin)] -> (rmin, rmax) around the Z axis."""
    fld = {}
    if not len(pts):
        return fld
    r = np.hypot(pts[:, 0], pts[:, 1])
    ang = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360.0
    zi = np.floor(pts[:, 2] / Z_BIN).astype(int)
    ai = np.floor(ang / A_BIN).astype(int) % N_ANG
    for z, a, rr in zip(zi, ai, r):
        if max_radius is not None and rr > max_radius:
            continue
        key = (int(z), int(a))
        cur = fld.get(key)
        if cur is None:
            fld[key] = [rr, rr]
        else:
            cur[0] = min(cur[0], rr)
            cur[1] = max(cur[1], rr)
    return fld


def smooth_field(fld, angle_passes=3, z_passes=1):
    """Circular smoothing of the radius map: kills the single-triangle spikes
    (pockets, hem steps) that would otherwise corrugate a wrapped garment."""
    if not fld:
        return fld
    zs = sorted({k[0] for k in fld})
    grid = np.full((len(zs), N_ANG), np.nan)
    zpos = {z: i for i, z in enumerate(zs)}
    for (z, a), (rmin, rmax) in fld.items():
        grid[zpos[z], a] = rmax
    # fill gaps across the angle ring
    for i in range(grid.shape[0]):
        row = grid[i]
        good = ~np.isnan(row)
        if good.sum() < 3:
            continue
        idx = np.arange(N_ANG)
        grid[i] = np.interp(idx, idx[good], row[good], period=N_ANG)
    # angle smoothing
    for _ in range(angle_passes):
        grid = (np.roll(grid, 1, axis=1) + 2 * grid + np.roll(grid, -1, axis=1)) / 4.0
    # z smoothing
    for _ in range(z_passes):
        up = np.vstack([grid[0:1], grid[:-1]])
        dn = np.vstack([grid[1:], grid[-1:]])
        grid = (up + 2 * grid + dn) / 4.0
    out = {}
    for (z, a), (rmin, rmax) in fld.items():
        r = grid[zpos[z], a]
        if np.isnan(r):
            out[(z, a)] = (rmin, rmax)
        else:
            out[(z, a)] = (min(rmin, float(r)), float(r))
    return out


def _ring(zi, ai, rz=8, ra=10):
    """Yield bin keys ordered by distance from (zi, ai)."""
    yield zi, ai
    for d in range(1, max(rz, ra) + 1):
        for dz in range(-d, d + 1):
            for da in range(-d, d + 1):
                if max(abs(dz), abs(da)) != d:
                    continue
                if abs(dz) <= rz and abs(da) <= ra:
                    yield zi + dz, (ai + da) % N_ANG


def lookup_max(fld, z, ang):
    zi = int(math.floor(z / Z_BIN))
    ai = int(math.floor((ang % 360.0) / A_BIN)) % N_ANG
    for key in _ring(zi, ai):
        v = fld.get(key)
        if v:
            return v[1]
    return None


def lookup_min(fld, z, ang):
    zi = int(math.floor(z / Z_BIN))
    ai = int(math.floor((ang % 360.0) / A_BIN)) % N_ANG
    for key in _ring(zi, ai):
        v = fld.get(key)
        if v:
            return v[0]
    return None


# --------------------------------------------------------------------------- #
def wrap(pts, ref_pts, margin, max_ref_radius, smooth_angle=3, z_pad=1.0,
         max_shrink=3.0, by_z=False, z_step=2.0):
    """Radial offset fit: shift the garment in/out **as a whole per angle**.

    A per-vertex radial rescale shears a thin band (the belt's edges end up
    zig-zagging). Instead one offset per angular bin is computed — body radius
    at the band's height minus the garment's inner radius there — smoothed
    around the ring, and then applied to every vertex of that bin. The garment
    keeps its own cross-section (buckles, loops, pouches) untouched and only
    follows the body's silhouette.
    """
    z_lo, z_hi = float(pts[:, 2].min()), float(pts[:, 2].max())
    body_r = np.full(N_ANG, np.nan)
    body_pts = ref_pts[(ref_pts[:, 2] > z_lo - z_pad) & (ref_pts[:, 2] < z_hi + z_pad)]
    if len(body_pts):
        br = np.hypot(body_pts[:, 0], body_pts[:, 1])
        ba = np.degrees(np.arctan2(body_pts[:, 1], body_pts[:, 0])) % 360.0
        bi = np.floor(ba / A_BIN).astype(int) % N_ANG
        keep = br <= max_ref_radius
        for a, rr in zip(bi[keep], br[keep]):
            if np.isnan(body_r[a]) or rr > body_r[a]:
                body_r[a] = rr

    gar_inner = np.full(N_ANG, np.inf)
    r = np.hypot(pts[:, 0], pts[:, 1])
    ang = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360.0
    ai = np.floor(ang / A_BIN).astype(int) % N_ANG
    for a, rr in zip(ai, r):
        if rr < gar_inner[a]:
            gar_inner[a] = rr

    # interpolate the gaps across the ring, then smooth both profiles
    idx = np.arange(N_ANG)
    for arr in (body_r, gar_inner):
        good = np.isfinite(arr) & (arr > 0) & (arr < 1e6)
        if good.sum() >= 3:
            arr[:] = np.interp(idx, idx[good], arr[good], period=N_ANG)
        else:
            arr[:] = np.nan
    for _ in range(max(0, smooth_angle)):
        body_r = (np.roll(body_r, 1) + 2 * body_r + np.roll(body_r, -1)) / 4.0
        gar_inner = (np.roll(gar_inner, 1) + 2 * gar_inner + np.roll(gar_inner, -1)) / 4.0

    delta = body_r + margin - gar_inner
    delta = np.clip(delta, -abs(max_shrink), abs(max_shrink))
    delta = np.nan_to_num(delta, nan=0.0)

    delta_z = None
    if by_z:
        # one offset per (angle, z-slice): needed for long items (holster, straps)
        nz = int(math.floor((z_hi - z_lo) / z_step)) + 1
        grid = np.full((nz, N_ANG), np.nan)
        br_grid = np.full((nz, N_ANG), np.nan)
        if len(body_pts):
            bz = np.clip(((body_pts[:, 2] - z_lo) / z_step).astype(int), 0, nz - 1)
            for z_i, a, rr in zip(bz[keep], bi[keep], br[keep]):
                if np.isnan(br_grid[z_i, a]) or rr > br_grid[z_i, a]:
                    br_grid[z_i, a] = rr
        gz = np.clip(((pts[:, 2] - z_lo) / z_step).astype(int), 0, nz - 1)
        gmin = np.full((nz, N_ANG), np.inf)
        for z_i, a, rr in zip(gz, ai, r):
            if rr < gmin[z_i, a]:
                gmin[z_i, a] = rr
        for z_i in range(nz):
            row = br_grid[z_i] - gmin[z_i] + margin
            good = np.isfinite(row) & np.isfinite(gmin[z_i])
            if good.sum() >= 3:
                idx2 = np.arange(N_ANG)
                row = np.interp(idx2, idx2[good], row[good], period=N_ANG)
                for _ in range(max(0, smooth_angle)):
                    row = (np.roll(row, 1) + 2 * row + np.roll(row, -1)) / 4.0
                grid[z_i] = row
        # fill empty z rows from the closest filled one
        filled = [i for i in range(nz) if np.isfinite(grid[i]).all()]
        if filled:
            for z_i in range(nz):
                if not np.isfinite(grid[z_i]).all():
                    near = min(filled, key=lambda f: abs(f - z_i))
                    grid[z_i] = grid[near]
            for _ in range(2):
                up = np.vstack([grid[0:1], grid[:-1]])
                dn = np.vstack([grid[1:], grid[-1:]])
                grid = (up + 2 * grid + dn) / 4.0
            delta_z = np.clip(grid, -abs(max_shrink), abs(max_shrink))

    out = pts.copy()
    moved, shifts = 0, []
    for i in range(len(pts)):
        d = delta[ai[i]]
        if delta_z is not None:
            d = delta_z[gz[i], ai[i]]
        new_r = r[i] + d
        if new_r <= 0.2:
            continue
        k = new_r / r[i] if r[i] > 1e-6 else 1.0
        out[i, 0] = pts[i, 0] * k
        out[i, 1] = pts[i, 1] * k
        if abs(d) > 1e-4:
            moved += 1
            shifts.append(d)
    shifts = np.asarray(shifts) if shifts else np.zeros(1)
    stats = {"mode": "wrap-offset", "margin": margin,
             "moved": moved, "skipped": int(len(pts) - moved),
             "offset_min": round(float(shifts.min()), 3),
             "offset_max": round(float(shifts.max()), 3),
             "offset_mean": round(float(shifts.mean()), 3),
             "mean_radius_before": round(float(r.mean()), 3),
             "mean_radius_after": round(float(np.hypot(out[:, 0], out[:, 1]).mean()), 3),
             "max_shift": round(float(np.abs(out - pts).max()), 3)}
    return out, stats


def squash_z(pts, z0, factor):
    """Compress everything above z0 vertically — used to tuck hair under a cap."""
    out = pts.copy()
    m = out[:, 2] > z0
    out[m, 2] = z0 + (out[m, 2] - z0) * factor
    return out, {"mode": "squash-z", "z0": z0, "factor": factor,
                 "zmax_before": round(float(pts[:, 2].max()), 3),
                 "zmax_after": round(float(out[:, 2].max()), 3)}


def shrink_z(pts, z0, z1, factor):
    """Radial scale that ramps in with height: 1.0 at z<=z0, `factor` at z>=z1.

    Used to tuck hair (and anything else soft) under a cap: the part of the mesh
    that a hat covers gets slimmer, the part below stays untouched.
    """
    out = pts.copy()
    r = np.hypot(pts[:, 0], pts[:, 1])
    t = np.clip((pts[:, 2] - z0) / max(1e-6, z1 - z0), 0.0, 1.0)
    t = t * t * (3 - 2 * t)
    k = 1.0 + (factor - 1.0) * t
    safe = r > 1e-6
    out[safe, 0] = pts[safe, 0] * k[safe]
    out[safe, 1] = pts[safe, 1] * k[safe]
    return out, {"mode": "shrink-z", "z0": z0, "z1": z1, "factor": factor,
                 "min_k": round(float(k.min()), 3), "max_k": round(float(k.max()), 3)}


def shrink_floored(pts, ref_pts, factor, floor, z0=None, z1=None,
                    max_ref_radius=9.5, smooth_angle=2):
    """Slim a shell (hair) towards a reference surface without letting it sink in.

    new_radius = max(radius * factor, reference_radius + floor)

    The floor keeps the hair outside the skull (otherwise the scalp shows through
    when no hat is worn), while the shrink is what lets a cap enclose the hair.
    """
    body = smooth_field(radius_field(ref_pts, max_radius=max_ref_radius),
                        angle_passes=smooth_angle, z_passes=1)
    r = np.hypot(pts[:, 0], pts[:, 1])
    ang = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360.0
    out = pts.copy()
    changed, floored = 0, 0
    for i in range(len(pts)):
        if r[i] < 1e-6:
            continue
        t = 1.0
        if z0 is not None and z1 is not None:
            t = float(np.clip((pts[i, 2] - z0) / max(1e-6, z1 - z0), 0.0, 1.0))
            t = t * t * (3 - 2 * t)
        ref_r = lookup_max(body, pts[i, 2], ang[i])
        if ref_r is not None and r[i] <= ref_r + 0.10:
            # interior shell / hair roots — leave them alone, pushing them out
            # would tear the mesh apart
            continue
        target = r[i] * (1.0 + (factor - 1.0) * t)
        if ref_r is not None:
            min_r = ref_r + floor
            if target < min_r:
                target = min_r
                floored += 1
        if abs(target - r[i]) < 1e-5:
            continue
        k = target / r[i]
        out[i, 0] = pts[i, 0] * k
        out[i, 1] = pts[i, 1] * k
        changed += 1
    return out, {"mode": "shrink-floored", "factor": factor, "floor": floor,
                 "changed": changed, "floored": floored,
                 "radius_before": round(float(r.mean()), 3),
                 "radius_after": round(float(np.hypot(out[:, 0], out[:, 1]).mean()), 3)}


def wrap_graded(pts, ref_pts, margin, upto=0.45, max_ref_radius=9.5, smooth_angle=3,
                z_step=1.0, only_out=False):
    """Radial offset applied only to the lower part of the mesh, fading upwards.

    Used for headwear: the band/shell is pulled onto the head (skull and hair
    taken together) while the crown keeps its authored shape.
    """
    z0, z1 = float(pts[:, 2].min()), float(pts[:, 2].max())
    z_stop = z0 + (z1 - z0) * upto
    r = np.hypot(pts[:, 0], pts[:, 1])
    ang = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360.0
    ai = np.floor(ang / A_BIN).astype(int) % N_ANG

    rz = np.hypot(ref_pts[:, 0], ref_pts[:, 1])
    good = rz <= max_ref_radius
    ref = ref_pts[good]
    rz, rang = rz[good], np.degrees(np.arctan2(ref_pts[good, 1], ref_pts[good, 0])) % 360.0
    rai = np.floor(rang / A_BIN).astype(int) % N_ANG

    nz = max(1, int(round((z_stop - z0) / z_step)))
    grid = np.full((nz, N_ANG), np.nan)
    for zz, aa, rr in zip(ref[:, 2], rai, rz):
        if not (z0 - 1.0 <= zz <= z_stop + 1.0):
            continue
        k = int(np.clip((zz - z0) / z_step, 0, nz - 1))
        cur = grid[k, aa]
        if np.isnan(cur) or rr > cur:
            grid[k, aa] = rr
    gmin = np.full((nz, N_ANG), np.inf)
    for i in range(len(pts)):
        if pts[i, 2] > z_stop + 0.01:
            continue
        k = int(np.clip((pts[i, 2] - z0) / z_step, 0, nz - 1))
        if r[i] < gmin[k, ai[i]]:
            gmin[k, ai[i]] = r[i]

    for k in range(nz):
        row = grid[k] + margin - gmin[k]
        ok = np.isfinite(row) & np.isfinite(gmin[k])
        if ok.sum() >= 3:
            idx2 = np.arange(N_ANG)
            row = np.interp(idx2, idx2[ok], row[ok], period=N_ANG)
            for _ in range(max(0, smooth_angle)):
                row = (np.roll(row, 1) + 2 * row + np.roll(row, -1)) / 4.0
            if only_out:
                row = np.maximum(row, 0.0)
            grid[k] = row
        else:
            grid[k] = np.nan
    # carry the nearest filled row into empty ones
    filled = [k for k in range(nz) if np.isfinite(grid[k]).all()]
    if not filled:
        return pts.copy(), {"mode": "wrap-graded", "moved": 0, "note": "no reference rows"}
    for k in range(nz):
        if not np.isfinite(grid[k]).all():
            grid[k] = grid[min(filled, key=lambda f: abs(f - k))]

    out = pts.copy()
    moved = 0
    max_shift = 0.0
    for i in range(len(pts)):
        if pts[i, 2] > z_stop or r[i] < 1e-6:
            continue
        k = int(np.clip((pts[i, 2] - z0) / z_step, 0, nz - 1))
        w = 1.0 - max(0.0, min(1.0, (pts[i, 2] - z0) / max(1e-6, z_stop - z0)))
        w = w * w * (3 - 2 * w)                      # smoothstep
        d = grid[k, ai[i]] * w
        new_r = r[i] + d
        if new_r <= 0.2:
            continue
        kk = new_r / r[i]
        out[i, 0] = pts[i, 0] * kk
        out[i, 1] = pts[i, 1] * kk
        if abs(d) > 1e-4:
            moved += 1
            max_shift = max(max_shift, abs(new_r - r[i]))
    return out, {"mode": "wrap-graded", "margin": margin, "upto": upto,
                 "moved": moved, "max_shift": round(float(max_shift), 3),
                 "z_stop": round(z_stop, 2)}


def transform(pts, translate=(0, 0, 0), scale=(1, 1, 1), pivot=None):
    p = pts.copy()
    if pivot is None:
        pivot = ((p[:, 0].min() + p[:, 0].max()) / 2,
                 (p[:, 1].min() + p[:, 1].max()) / 2,
                 (p[:, 2].min() + p[:, 2].max()) / 2)
    piv = np.asarray(pivot, dtype=float)
    p = (p - piv) * np.asarray(scale, dtype=float) + piv
    p = p + np.asarray(translate, dtype=float)
    stats = {"mode": "transform", "translate": list(translate), "scale": list(scale),
             "pivot": [round(float(v), 3) for v in piv],
             "max_shift": round(float(np.abs(p - pts).max()), 3)}
    return p, stats


def sha(path):
    h = hashlib.sha1()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--smd", required=True)
    ap.add_argument("--out")
    ap.add_argument("--ref", action="append", default=[],
                    help="reference body SMD for --wrap (repeatable, vertices are merged)")
    ap.add_argument("--wrap", action="store_true")
    ap.add_argument("--margin", type=float, default=0.15, help="gap above the body surface, inches")
    ap.add_argument("--relief", type=float, default=1.0, help="keep the garment's cross-section relief")
    ap.add_argument("--max-ref-radius", type=float, default=8.5,
                    help="ignore reference vertices further than this from the axis (arms/hands)")
    ap.add_argument("--translate", nargs=3, type=float, default=(0, 0, 0))
    ap.add_argument("--scale", nargs=3, type=float, default=(1, 1, 1))
    ap.add_argument("--pivot", nargs=3, type=float)
    ap.add_argument("--no-smooth", action="store_true", help="disable reference smoothing")
    ap.add_argument("--smooth-angle", type=int, default=3)
    ap.add_argument("--smooth-z", type=int, default=1)
    ap.add_argument("--wrap-graded", action="store_true",
                    help="radial wrap only for the lower part of the mesh (headwear)")
    ap.add_argument("--wrap-upto", type=float, default=0.45)
    ap.add_argument("--only-out", action="store_true",
                    help="with --wrap-graded: only push the mesh outward, never in")
    ap.add_argument("--squash-z", nargs=2, type=float, metavar=("Z0", "FACTOR"),
                    help="compress everything above Z0 vertically")
    ap.add_argument("--shrink-floored", action="store_true",
                    help="slim towards --ref while keeping at least --floor above it")
    ap.add_argument("--floor", type=float, default=0.35)
    ap.add_argument("--shrink", type=float, default=0.86)
    ap.add_argument("--shrink-z0", type=float)
    ap.add_argument("--shrink-z1", type=float)
    ap.add_argument("--shrink-z", nargs=3, type=float, metavar=("Z0", "Z1", "FACTOR"),
                    help="radial scale ramping from 1.0 at Z0 to FACTOR at Z1")
    ap.add_argument("--by-z", action="store_true",
                    help="compute the radial offset per angle *and* z slice (long items)")
    ap.add_argument("--z-step", type=float, default=2.0)
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    lines = read_smd(args.smd)
    idx = vertex_indices(lines)
    pts = positions(lines, idx)
    if not len(pts):
        print("no vertices found", file=sys.stderr)
        return 1

    if args.shrink_floored:
        refs = []
        for rp in args.ref:
            rl = read_smd(rp)
            refs.append(positions(rl, vertex_indices(rl)))
        ref = np.vstack(refs) if refs else np.zeros((0, 3))
        new, stats = shrink_floored(pts, ref, args.shrink, args.floor,
                                    args.shrink_z0, args.shrink_z1,
                                    max_ref_radius=args.max_ref_radius)
    elif args.shrink_z:
        new, stats = shrink_z(pts, *args.shrink_z)
    elif args.squash_z:
        new, stats = squash_z(pts, args.squash_z[0], args.squash_z[1])
    elif args.wrap_graded:
        refs = []
        for rp in args.ref:
            rl = read_smd(rp)
            refs.append(positions(rl, vertex_indices(rl)))
        ref = np.vstack(refs) if refs else np.zeros((0, 3))
        new, stats = wrap_graded(pts, ref, args.margin, upto=args.wrap_upto,
                                 max_ref_radius=args.max_ref_radius,
                                 smooth_angle=args.smooth_angle, only_out=args.only_out)
    elif args.wrap:
        if not args.ref:
            print("--wrap needs --ref", file=sys.stderr)
            return 1
        refs = []
        for rp in args.ref:
            rl = read_smd(rp)
            refs.append(positions(rl, vertex_indices(rl)))
        ref = np.vstack(refs) if refs else np.zeros((0, 3))
        new, stats = wrap(pts, ref, args.margin, args.max_ref_radius,
                          smooth_angle=args.smooth_angle, by_z=args.by_z,
                          z_step=args.z_step)
    else:
        new, stats = transform(pts, tuple(args.translate), tuple(args.scale), args.pivot)

    report = {
        "smd": args.smd,
        "sha1_before": sha(args.smd),
        "vertices": int(len(pts)),
        "bbox_before": [round(float(v), 2) for v in pts.min(axis=0)] +
                       [round(float(v), 2) for v in pts.max(axis=0)],
        "bbox_after": [round(float(v), 2) for v in new.min(axis=0)] +
                      [round(float(v), 2) for v in new.max(axis=0)],
    }
    report.update(stats)

    if args.out:
        out_lines = write_positions(lines, idx, new)
        os.makedirs(os.path.dirname(os.path.abspath(args.out)), exist_ok=True)
        with open(args.out, "w", encoding="utf-8", newline="\n") as fh:
            fh.write("\n".join(out_lines) + "\n")
        report["out"] = args.out
        report["sha1_after"] = sha(args.out)

    if args.report:
        print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    sys.exit(main())
