#!/usr/bin/env python3
"""Render the microphone previews of the congress props pack.

The tilt of the microphone head happens around the Y axis, so a camera that
looks straight down Y (`--view-offset -90`) hides the lean completely.  The
mic previews therefore stay at offset 0: `front` (270 deg) shows the head in
profile with the full lean, `threequarter` (305 deg) keeps ~80 % of it while
also showing the face of the grille.

Usage:
  LD_LIBRARY_PATH=/tmp/xstubs /tmp/bvenv/bin/python \
      scripts/render_congress_mics.py --pack /tmp/cpfinal6/gr_congress_props_v6 \
      --out previews/props_2026-12-19
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))

# (model, tag, views, focus band in SMD units) -- several tags per model let a
# close-up reuse the very same QC instead of a separate model.
JOBS = [
    ("mic_desk", "mic_desk", "front,threequarter", "full"),
    ("mic_desk", "mic_desk_head", "front", "8,19"),
    ("mic_desk_40", "mic_desk_40", "front,threequarter", "full"),
    ("mic_desk_60", "mic_desk_60", "front,threequarter", "full"),
    ("mic_floor", "mic_floor", "front,threequarter", "full"),
    ("mic_floor", "mic_floor_head", "front", "50,64"),
    ("mic_floor", "mic_floor_base", "front", "0,10"),
    ("mic_floor_40", "mic_floor_40", "front,threequarter", "full"),
    ("mic_floor_60", "mic_floor_60", "front,threequarter", "full"),
    # 0/40/60 head close-ups: this is the crop that shows the whole head
    # (body + grille + dome) leaning together around the hinge drum.
    ("mic_desk_40", "mic_desk_40_head", "front", "8,19"),
    ("mic_desk_60", "mic_desk_60_head", "front", "8,19"),
    ("mic_floor_40", "mic_floor_40_head", "front", "46,64"),
    ("mic_floor_60", "mic_floor_60_head", "front", "46,64"),
]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--pack", required=True, help="pack dir (contains modelsrc/, materials/)")
    ap.add_argument("--out", required=True)
    ap.add_argument("--python", default=sys.executable)
    ap.add_argument("--size", default="700x780")
    ap.add_argument("--samples", type=int, default=24)
    a = ap.parse_args(argv)

    modelsrc = os.path.join(a.pack, "modelsrc", "gr", "props")
    matdir = os.path.join(a.pack, "materials", "models", "gr", "props", "congress")
    os.makedirs(a.out, exist_ok=True)

    for model, tag, views, focus in JOBS:
        qc = os.path.join(modelsrc, model, model + ".qc")
        if not os.path.exists(qc):
            raise SystemExit("missing " + qc)
        cmd = [
            a.python, os.path.join(HERE, "render_smd_preview.py"),
            "--qcfile", qc, "--matdir", matdir, "--out", a.out,
            "--views", views, "--view-offset", "0",
            "--size", a.size, "--samples", str(a.samples),
            "--bloom", "0.3", "--emissive", "1.0",
            "--tag", tag, "--focus", focus,
        ]
        print("[render]", tag, views, focus, flush=True)
        subprocess.run(cmd, check=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
