#!/usr/bin/env python3
"""Headwear V14: builds the new SMDs from V13 SMDs (only vertex positions change). Needs Python + numpy.

  python apply_v14.py --sources <modelsrc with V13 applied> --out <where to write>
  --sources must contain female_XX/{fg,army,party,gestapo,komitet,orpo}/*.smd
  Use --out equal to --sources to overwrite in place (make a copy first).
"""
import argparse, hashlib, json, os
import numpy as np

ap = argparse.ArgumentParser(); ap.add_argument("--sources", required=True); ap.add_argument("--out", required=True)
a = ap.parse_args()
here = os.path.dirname(os.path.abspath(__file__))
P = np.load(os.path.join(here, "positions_v14.npz")); index = json.load(open(os.path.join(here, "index_v14.json")))
written, problems = 0, []
for rel, (key, want) in index.items():
    src = os.path.join(a.sources, rel + ".smd")
    if not os.path.exists(src):
        problems.append((rel, "missing")); continue
    lines = open(src, errors="replace").read().split("\n")
    i = next(k for k, s in enumerate(lines) if s.strip() == "triangles") + 1
    at = []
    while lines[i].strip() != "end":
        at += [i + 1, i + 2, i + 3]; i += 4
    old = np.array([lines[k].split()[1:4] for k in at], float).reshape(-1, 3, 3)
    new = P[key].reshape(-1, 3)
    if len(new) != len(at) or hashlib.sha1(np.round(old * 100).astype(np.int32).tobytes()).hexdigest() != want:
        problems.append((rel, "not the expected V13 source")); continue
    for k, xyz in zip(at, new):
        v = lines[k].split(); v[1:4] = ["%.6f" % x for x in xyz]; lines[k] = " ".join(v)
    dst = os.path.join(a.out, rel + ".smd"); os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w").write("\n".join(lines)); written += 1
print("written", written, "of", len(index), "problems", len(problems))
for p in problems:
    print(*p)
