#!/usr/bin/env python3
"""Write headwear V14 SMDs for all six departments (only vertex positions replaced).
  python3 scripts/export_hats_v14.py --work /tmp/w --out /tmp/w/v14smd
"""
import argparse, hashlib, json, os
import numpy as np
import render_split_parts as R
import fit_hats_v14 as H

def fingerprint(p):
    return hashlib.sha1(np.round(p * 100).astype(np.int32).tobytes()).hexdigest()

def write(src, dst, new):
    lines = open(src, errors="replace").read().split("\n")
    i = next(k for k, s in enumerate(lines) if s.strip() == "triangles") + 1
    flat, n = new.reshape(-1, 3), 0
    while lines[i].strip() != "end":
        for k in (1, 2, 3):
            v = lines[i + k].split()
            v[1:4] = ["%.6f" % x for x in flat[n]]; n += 1
            lines[i + k] = " ".join(v)
        i += 4
    assert n == len(flat), (src, n, len(flat))
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    open(dst, "w").write("\n".join(lines))

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--work", required=True); ap.add_argument("--out", required=True); ap.add_argument("--pack")
    a = ap.parse_args(); R.W = a.work
    P = np.load(R.j("v14", "positions.npz"))
    count, bad = 0, []
    pack, index = {}, {}
    def record(o, dept, name, src, key, arr):
        pack[key] = arr.astype(np.float32)
        index["%s/%s/%s" % (o, dept, name)] = [key, fingerprint(R.load(src)[2])]
    for o in R.WOMEN:
        for dept in H.DEPTS:
            part = "party" if dept == "party" else "common"
            jobs = []
            for kind in ("peaked", "cap", "beret"):
                owner = part if kind == "peaked" else "common"
                ref = "party" if owner == "party" else "fg"
                for suffix in ("", "_hair"):
                    jobs.append(("hat_%s%s" % (kind, suffix), "%s/%s/hat_%s%s" % (o, owner, kind, suffix), ref))
                hk = "%s/common/fix05_hair_hat%d%s" % (o, H.HAIR_NO[kind], "_party" if owner == "party" else "")
                if hk in P.files:
                    jobs.append(("fix05_hair_hat%d" % H.HAIR_NO[kind], hk, "fg"))
            for name, key, ref in jobs:
                src = H.v13(o, dept, name)
                if not os.path.exists(src):
                    bad.append((o, dept, name, "no source")); continue
                p, q = R.load(src)[2], R.load(H.v13(o, ref, name))[2]
                if p.shape != q.shape or np.abs(p - q).max() > 0.05:
                    if name.startswith("fix05_hair_hat"):      # this department has its own hair: tuck it itself
                        hat = P["%s/%s/hat_peaked_hair" % (o, "party" if dept == "party" else "common")].astype(float)
                        c, _, head = H.head_data(o); new = H.tuck(p, hat, c, head)
                        write(src, os.path.join(a.out, o, dept, name + ".smd"), new); count += 1
                        record(o, dept, name, src, "%s/%s/%s" % (o, dept, name), new); continue
                    bad.append((o, dept, name, "differs from %s" % ref)); continue
                write(src, os.path.join(a.out, o, dept, name + ".smd"), P[key].astype(float)); count += 1
                record(o, dept, name, src, key, P[key])
    if a.pack:
        np.savez_compressed(os.path.join(a.pack, "positions_v14.npz"), **pack)
        json.dump(index, open(os.path.join(a.pack, "index_v14.json"), "w"), indent=0)
    print("written", count, "problems", len(bad))
    for b in bad:
        print(*b)
