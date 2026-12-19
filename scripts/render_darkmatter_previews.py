#!/usr/bin/env python3
"""Render the ДМ-4 dark-matter preview set from a fresh build.

Every image here is a Blender render of the very SMD files that go into the
pack, using the materials from `materials/models/gr/props/darkmatter/`.  The
aim is to show what changed in v6: the rebuilt access stair, the bolted
operator balcony, the deck zoning (nothing inside the glass cell) and the
raised emitters.

Usage:
  LD_LIBRARY_PATH=/tmp/xstubs /tmp/bvenv/bin/python \
      scripts/render_darkmatter_previews.py --pack /tmp/dm6/gr_darkmatter_core \
      --out previews/darkmatter_2026-12-19
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# (qc path relative to modelsrc/gr/props, tag, views, focus, size, samples)
JOBS = [
    ("dm_core_rig/dm_core_rig_sealed", "rig", "front", "full", "900x1000", 32),
    ("dm_core_rig/dm_core_rig_sealed", "rig34", "threequarter", "full", "900x1000", 32),
    ("dm_core_rig/dm_core_rig", "rigbare", "threequarter", "full", "900x1000", 32),
    ("dm_core_rig/dm_core_rig_sealed", "rigcore", "front", "240,430", "900x900", 32),
    ("dm_core_rig/dm_core_rig_sealed", "rigtop", "front", "400,680", "900x800", 32),
    ("dm_core_rig/dm_core_rig_sealed", "rigdeck", "front", "30,190", "1200x760", 32),
    ("dm_core_rig/dm_core_rig", "rigdeck2", "70", "30,150", "1200x720", 32),
    ("dm_core_rig/dm_core_rig", "rigstair", "0", "0,110", "1100x620", 32),
    ("dm_console_main", "console", "front", "full", "780x800", 40),
    ("dm_console_main", "console", "threequarter", "full", "780x800", 40),
    ("dm_console_side", "consoleside", "threequarter", "full", "740x760", 40),
    ("dm_terminal", "terminal", "front", "full", "660x720", 40),
    ("dm_terminal", "terminal34", "threequarter", "full", "660x720", 40),
    ("dm_emitter_pod", "pod", "threequarter", "full", "720x800", 40),
    ("dm_cable_run", "cablerun", "threequarter", "full", "820x400", 40),
]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--view-offset", default="-90",
                    help="azimuth offset; the ДМ-4 set faces +X, so -90 puts the "
                         "operator side (screens, deck, doors) toward the camera")
    ap.add_argument("--bloom", default="0.85")
    ap.add_argument("--emissive", default="6.0")
    a = ap.parse_args(argv)

    modelsrc = os.path.join(a.pack, "modelsrc", "gr", "props")
    matdir = os.path.join(a.pack, "materials", "models", "gr", "props", "darkmatter")
    os.makedirs(a.out, exist_ok=True)

    for rel, tag, views, focus, size, samples in JOBS:
        if "/" not in rel:                      # plain prop: <name>/<name>.qc
            rel = rel + "/" + rel
        qc = os.path.join(modelsrc, rel + ".qc")
        if not os.path.exists(qc):
            raise SystemExit("missing " + qc)
        cmd = [a.python, os.path.join(HERE, "render_smd_preview.py"),
               "--qcfile", qc, "--matdir", matdir, "--out", a.out,
               "--views", views, "--view-offset", a.view_offset,
               "--size", size, "--samples", str(samples),
               "--bloom", a.bloom, "--emissive", a.emissive,
               "--tag", tag, "--focus", focus]
        print("[render]", tag, views, focus, size, samples, flush=True)
        subprocess.run(cmd, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
