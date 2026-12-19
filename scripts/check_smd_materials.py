#!/usr/bin/env python3
"""Strict SMD triangle-block checker (StudioMDL contract).

StudioMDL expects, inside "triangles":

    <material name>
    <parent bone> <x> <y> <z> <nx> <ny> <nz> <u> <v>
    ... (three vertex lines per triangle)

A material name written once for the whole block makes the compiler read vertex
lines as material names and abort with "Too many materials used, max 64".
This script parses every .smd with that per-triangle contract, so a regression
in the writers shows up before the model ever reaches StudioMDL.

Usage:
    python3 scripts/check_smd_materials.py <modelsrc root> [...]
"""

import os
import sys

MAX_MATERIALS = 64           # StudioMDL hard limit per model


def check_smd(path):
    """Return (triangles, materials) or raise ValueError on a malformed block."""
    tris = 0
    mats = []
    mode = None
    pending = 0                      # vertex lines still expected for this tri
    with open(path, "r", encoding="utf-8", errors="replace") as fh:
        for lineno, raw in enumerate(fh, 1):
            line = raw.strip()
            if not line:
                continue
            if line in ("nodes", "skeleton", "triangles"):
                mode = line
                continue
            if line == "end":
                mode, pending = None, 0
                continue
            if mode != "triangles":
                continue
            parts = line.split()
            if len(parts) == 1:
                # material name; only legal between triangles
                if pending:
                    raise ValueError(f"{path}:{lineno}: material {line!r} inside a "
                                     f"triangle ({pending} vertex lines missing)")
                mats.append(parts[0])
                pending = 3
                continue
            if len(parts) != 9:
                raise ValueError(f"{path}:{lineno}: expected 9 fields, got {len(parts)}")
            if not pending:
                raise ValueError(f"{path}:{lineno}: vertex line without a material "
                                 f"name above it (block-level material header)")
            for v in parts:
                float(v)
            pending -= 1
            if not pending:
                tris += 1
    if pending:
        raise ValueError(f"{path}: file ends mid-triangle")
    return tris, mats


def main(argv):
    roots = argv[1:] or ["."]
    bad = 0
    for root in roots:
        for dirpath, _dirnames, filenames in os.walk(root):
            smds = sorted(f for f in filenames if f.endswith(".smd"))
            if not smds:
                continue
            total_tris = 0
            mats = set()
            for f in smds:
                try:
                    tris, names = check_smd(os.path.join(dirpath, f))
                except ValueError as exc:
                    print(f"FAIL {exc}")
                    bad += 1
                    continue
                total_tris += tris
                mats.update(names)
            flag = "ok"
            if len(mats) > MAX_MATERIALS:
                flag = f"TOO MANY MATERIALS ({len(mats)} > {MAX_MATERIALS})"
                bad += 1
            print(f"{flag:>10}  {os.path.relpath(dirpath, root):<38} "
                  f"{total_tris:7d} tris  {len(mats):2d} mat  "
                  f"{', '.join(sorted(mats))[:70]}")
        # per-model limit must be checked per model directory, done above
    print("all SMDs parse with a material name per triangle" if not bad
          else f"{bad} problem(s) found")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
