#!/usr/bin/env python3
"""Geometric fit checks for Source SMD garments (belt / holster / headwear).

The sources ship no textures and no engine, so "does it fit" has to be measured
on the geometry itself. This tool builds a cylindrical radius map of a reference
mesh set (torso, head, hair) around the model's Z axis and compares it with a
garment mesh in the same bins:

  contact  (belt, holster)  clearance = ref_outer_radius - garment_radius
                            > 0  → the garment sits inside/flush with the body
                            < 0  → air gap of |clearance| (the garment floats)
  contain  (hat vs hair)    excess    = hair_outer_radius - hat_outer_radius
                            > 0  → hair pokes out through the hat

All distances are Source units (1 unit = 1 inch = 2.54 cm) and are reported per
8 sectors (front / front-left / left / ... ) plus percentiles.

Usage:
  python check_fit.py --dept /tmp/gr/female_01/female_01/army \
      --common /tmp/gr/female_01/female_01/common --json /tmp/fit.json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys

import numpy as np

CM = 2.54
Z_BIN = 1.0            # inches
A_BIN = 3.0            # degrees
SECTORS = ["сзади", "сзади-слева", "слева", "спереди-слева",
           "спереди", "спереди-справа", "справа", "сзади-справа"]


# --------------------------------------------------------------------------- #
# SMD
# --------------------------------------------------------------------------- #
def smd_vertices(path):
    """Return an (N,3) float array of triangle vertices."""
    pts = []
    mode = None
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for raw in fh:
            line = raw.strip()
            if not line:
                continue
            if line in ("nodes", "skeleton", "triangles"):
                mode = line
                continue
            if line == "end":
                mode = None
                continue
            if mode != "triangles":
                continue
            p = line.split()
            if len(p) < 9:
                continue
            pts.append((float(p[1]), float(p[2]), float(p[3])))
    return np.asarray(pts, dtype=np.float64).reshape(-1, 3)


def gather(paths):
    arrs = [smd_vertices(p) for p in paths if p and os.path.exists(p)]
    arrs = [a for a in arrs if len(a)]
    if not arrs:
        return np.zeros((0, 3))
    return np.vstack(arrs)


# --------------------------------------------------------------------------- #
# Cylindrical radius fields
# --------------------------------------------------------------------------- #
def angles_of(pts):
    ang = np.degrees(np.arctan2(pts[:, 1], pts[:, 0])) % 360.0
    return ang


def field(pts):
    """dict[(z_bin, a_bin)] -> (rmin, rmax)"""
    out = {}
    if not len(pts):
        return out
    r = np.hypot(pts[:, 0], pts[:, 1])
    ang = angles_of(pts)
    zi = np.floor(pts[:, 2] / Z_BIN).astype(int)
    ai = np.floor(ang / A_BIN).astype(int) % int(360 / A_BIN)
    for z, a, rr in zip(zi, ai, r):
        key = (int(z), int(a))
        cur = out.get(key)
        if cur is None:
            out[key] = [rr, rr]
        else:
            if rr < cur[0]:
                cur[0] = rr
            if rr > cur[1]:
                cur[1] = rr
    return out


def lookup(fld, z, ang, which="max", zspan=1, aspan=1):
    """Nearest-bin lookup with a small neighbourhood fallback."""
    nb_a = int(360 / A_BIN)
    zi = int(math.floor(z / Z_BIN))
    ai = int(math.floor((ang % 360.0) / A_BIN)) % nb_a
    best = None
    for dz in range(0, zspan + 1):
        for da in range(0, aspan + 1):
            cand = []
            for zz in ({zi, zi + dz, zi - dz} if dz else {zi}):
                for aa in ({ai, (ai + da) % nb_a, (ai - da) % nb_a} if da else {ai}):
                    v = fld.get((zz, aa))
                    if v:
                        cand.append(v)
            if cand:
                if which == "max":
                    best = max(c[1] for c in cand)
                else:
                    best = min(c[0] for c in cand)
                return best
    return None


def profile_compare(fld_ref, pts, mode="contact"):
    """Per-vertex comparison of `pts` against the reference radius field."""
    if not len(pts) or not fld_ref:
        return None
    r = np.hypot(pts[:, 0], pts[:, 1])
    ang = angles_of(pts)
    diffs = []
    sectors = {s: [] for s in SECTORS}
    for i in range(len(pts)):
        which = "max" if mode == "contact" else "max"
        ref = lookup(fld_ref, pts[i, 2], ang[i], which=which)
        if ref is None:
            continue
        d = (ref - r[i]) if mode == "contact" else (ref - r[i])
        diffs.append(d)
        sec = SECTORS[int(((ang[i] + 22.5) % 360.0) // 45.0)]
        sectors[sec].append(d)
    if not diffs:
        return None
    d = np.asarray(diffs)
    out = {
        "n": int(len(d)),
        "min": round(float(d.min()), 2),
        "p5": round(float(np.percentile(d, 5)), 2),
        "mean": round(float(d.mean()), 2),
        "p95": round(float(np.percentile(d, 95)), 2),
        "max": round(float(d.max()), 2),
        "sectors": {k: (round(float(np.mean(v)), 2) if v else None) for k, v in sectors.items()},
    }
    return out


# --------------------------------------------------------------------------- #
# Per-department analysis
# --------------------------------------------------------------------------- #
def qc_bodygroups(qc_path):
    """Return {bodygroup: [entries]} from a QC file."""
    with open(qc_path, "r", encoding="utf-8", errors="replace") as fh:
        text = fh.read()
    text = "\n".join(line.split("//")[0] for line in text.splitlines())
    tokens = text.replace("{", " { ").replace("}", " } ").split()
    groups, i = {}, 0
    while i < len(tokens):
        if tokens[i].lower() == "$bodygroup" and i + 2 < len(tokens):
            name = tokens[i + 1].strip('"')
            i += 2
            if tokens[i] == "{":
                i += 1
                entries = []
                while i < len(tokens) and tokens[i] != "}":
                    if tokens[i].lower() == "studio":
                        entries.append(tokens[i + 1].strip('"'))
                        i += 2
                    elif tokens[i].lower() == "blank":
                        entries.append(None)
                        i += 1
                    else:
                        i += 1
                groups[name] = entries
                i += 1
                continue
        i += 1
    return groups


def find(dept, common, *names):
    for n in names:
        for base in (dept, common):
            p = os.path.join(base, n)
            if os.path.exists(p):
                return p
    return None


def analyse(dept_dir, common):
    qcs = [f for f in os.listdir(dept_dir) if f.lower().endswith(".qc")]
    if not qcs:
        return None
    qc = os.path.join(dept_dir, qcs[0])
    groups = qc_bodygroups(qc)
    dept = os.path.basename(os.path.normpath(dept_dir))

    torso = gather([find(dept_dir, common, "upper_long.smd", "upper_short.smd")])
    legs = gather([find(dept_dir, common, n) for n in (
        "native_f_pants.smd", "native_f_pants_in_boots.smd", "native_f_skirt_boots.smd",
        "native_f_skirt_pumps.smd", "lo_jb_gen.smd", "skirt.smd")])
    head = gather([os.path.join(common, "head.smd")])
    hair = gather([find(dept_dir, common, "native_f01_hair.smd", "native_hair.smd")])

    torso_field = field(torso)
    legs_field = field(legs) if len(legs) else {}
    head_field = field(head) if len(head) else {}
    hair_field = field(hair) if len(hair) else {}

    report = {"dept": dept, "qc": qc, "bodygroups": list(groups), "checks": {}}

    # ---- belt ------------------------------------------------------------- #
    belt = find(dept_dir, common, "belt.smd")
    if belt:
        pts = smd_vertices(belt)
        rep = {"file": os.path.relpath(belt, os.path.dirname(dept_dir)),
               "z_range": [round(float(pts[:, 2].min()), 2), round(float(pts[:, 2].max()), 2)],
               "contact_torso": profile_compare(torso_field, pts, "contact"),
               "contact_legs": profile_compare(legs_field, pts, "contact") if legs_field else None}
        report["checks"]["belt"] = rep

    # ---- holster ---------------------------------------------------------- #
    holsters = {}
    for name in ("holster_A.smd", "holster_B.smd", "holster_C.smd"):
        p = find(dept_dir, common, name)
        if not p:
            continue
        pts = smd_vertices(p)
        holsters[name] = {
            "z_range": [round(float(pts[:, 2].min()), 2), round(float(pts[:, 2].max()), 2)],
            "contact_torso": profile_compare(torso_field, pts, "contact"),
            "contact_legs": profile_compare(legs_field, pts, "contact") if legs_field else None,
        }
    if holsters:
        report["checks"]["holster"] = holsters

    # ---- headwear --------------------------------------------------------- #
    hats = {}
    for bg_name in ("headwear",):
        for entry in groups.get(bg_name, []):
            if not entry:
                continue
            p = os.path.join(dept_dir, entry) if not entry.startswith("..") else \
                os.path.normpath(os.path.join(dept_dir, entry))
            if not os.path.exists(p):
                continue
            pts = smd_vertices(p)
            hats[entry] = {
                "z_range": [round(float(pts[:, 2].min()), 2), round(float(pts[:, 2].max()), 2)],
                "vs_hair_excess": profile_compare(hair_field, pts, "contain") if hair_field else None,
                "vs_head_clearance": profile_compare(head_field, pts, "contact"),
            }
    if hats:
        report["checks"]["headwear"] = hats

    # ---- hair itself ------------------------------------------------------ #
    if len(hair):
        report["checks"]["hair"] = {
            "file": os.path.relpath(find(dept_dir, common, "native_f01_hair.smd", "native_hair.smd"),
                                    os.path.dirname(dept_dir)),
            "z_range": [round(float(hair[:, 2].min()), 2), round(float(hair[:, 2].max()), 2)],
            "vs_head_clearance": profile_compare(head_field, hair, "contact") if head_field else None,
        }
    return report


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", help="pack root (each subfolder with a .qc is analysed)")
    ap.add_argument("--dept", help="single department folder")
    ap.add_argument("--common", required=True)
    ap.add_argument("--json")
    args = ap.parse_args()

    reports = []
    if args.dept:
        reports.append(analyse(args.dept, args.common))
    else:
        for name in sorted(os.listdir(args.pack)):
            d = os.path.join(args.pack, name)
            if os.path.isdir(d) and any(f.lower().endswith(".qc") for f in os.listdir(d)):
                reports.append(analyse(d, os.path.join(args.pack, "common")
                                       if os.path.isdir(os.path.join(args.pack, "common")) else args.common))
    reports = [r for r in reports if r]
    blob = json.dumps(reports, indent=2, ensure_ascii=False)
    if args.json:
        with open(args.json, "w", encoding="utf-8") as fh:
            fh.write(blob)
    print(blob)
    return 0


if __name__ == "__main__":
    sys.exit(main())
