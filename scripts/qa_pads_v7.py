"""QA for the v7 pad SMDs: bones/weights, normals, degenerate slivers.

Usage:  python scripts/qa_pads_v7.py --work /tmp/w/pads7 --out pads_v7/qa.json
"""
import argparse, glob, json, os
import numpy as np

BONES_OK = 58


def read(path):
    L = open(path, errors="replace").read().split("\n")
    nb = 0
    i = 0
    while L[i].strip() != "nodes":
        i += 1
    i += 1
    while L[i].strip() != "end":
        nb += 1
        i += 1
    i += 1
    while L[i].strip() != "triangles":
        i += 1
    i += 1
    V, B, T = [], [], []
    n = 0
    while L[i].strip() != "end":
        if not L[i].strip():
            i += 1
            continue
        rows = []
        for k in (1, 2, 3):
            f = L[i + k].split()
            rows.append((int(f[0]), [float(x) for x in f[1:4]], [float(x) for x in f[4:7]],
                         [(f[10 + 2 * j], float(f[11 + 2 * j])) for j in range(int(f[9]) if len(f) > 9 else 0)]))
        for b, p, nn, w in rows:
            V.append(p); B.append(b); T.append(w)
            n += 1
        i += 4
    return nb, np.array(V), np.array(B), T, np.array([t[0] for t in T])


def fix_slivers(V, bidx, eps=1e-9, d=0.002):
    """a collinear needle triangle is moved 2 mm off its line so StudioMDL keeps it"""
    fixed = 0
    for n in range(len(bidx)):
        a, b, c = bidx[n]
        nrm = np.cross(V[b] - V[a], V[c] - V[a])
        if 0.5 * np.linalg.norm(nrm) >= eps:
            continue
        e = V[c] - V[a]
        e = e / (np.linalg.norm(e) + 1e-12)
        ax = np.eye(3)[int(np.argmin(np.abs(e)))]
        perp = np.cross(e, ax)
        perp /= np.linalg.norm(perp) + 1e-12
        V[b] = V[b] + perp * d
        fixed += 1
    return fixed


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--work", default="/tmp/w/pads7")
    ap.add_argument("--out", default="pads_v7/qa.json")
    ap.add_argument("--fix", action="store_true")
    a = ap.parse_args()
    rep = {}
    for p in sorted(glob.glob(os.path.join(a.work, "*", "part_*.smd"))):
        owner = os.path.basename(os.path.dirname(p))
        part = os.path.splitext(os.path.basename(p))[0]
        nb, V, tri_bone, T, vbone = read(p)
        tri = np.arange(len(V)).reshape(-1, 3)
        nv = len(V)
        # welding: identical positions share a vertex -> weight/bone per welded group
        key = np.round(V, 6)
        uniq, inv = np.unique(key, axis=0, return_inverse=True)
        nb_per_row = np.array([len([1 for _, wv in w if abs(wv) > 1e-4]) for w in T])
        bones_per_vert = [set() for _ in range(len(uniq))]
        for i, w in enumerate(T):
            for bn, wv in w:
                if abs(wv) > 1e-4:
                    bones_per_vert[inv[i]].add(bn)
        seam = int(sum(1 for s_ in bones_per_vert if len(s_) > 1))
        nrm = np.cross(V[tri[:, 1]] - V[tri[:, 0]], V[tri[:, 2]] - V[tri[:, 0]])
        area = 0.5 * np.linalg.norm(nrm, axis=1)
        degen = int((area < 1e-9).sum())
        fixed = 0
        if a.fix and degen:
            fixed = fix_slivers(V, tri)
            if fixed:
                with open(p, "r", errors="replace") as f:
                    src = f.read().split("\n")
                # rewrite coordinates back into the triangle block
                i0 = max(k for k, s in enumerate(src) if s.strip() == "triangles") + 1
                k = 0
                idx = i0
                while src[idx].strip() != "end":
                    for j in (1, 2, 3):
                        f = src[idx + j].split()
                        f[1:4] = ["%.6f" % x for x in V[k]]
                        src[idx + j] = " ".join(f)
                        k += 1
                    idx += 4
                open(p, "w").write("\n".join(src))
            degen = int((0.5 * np.linalg.norm(np.cross(V[tri[:, 1]] - V[tri[:, 0]],
                                                     V[tri[:, 2]] - V[tri[:, 0]]), axis=1) < 1e-9).sum())
        weights_ok = bool(np.all([abs(sum(w for _, w in t) - 1.0) < 1e-3 for t in T]))
        rep.setdefault(owner, {})[part] = {
            "bones_in_palette": nb,
            "palette_ok": nb == BONES_OK,
            "verts": nv, "tris": len(tri),
            "max_bones_per_row": int(nb_per_row.max()) if len(nb_per_row) else 0,
            "seam_verts": seam,
            "weights_sum_ok": weights_ok,
            "degenerate": degen, "slivers_fixed": fixed,
            "ok": bool(nb == BONES_OK and weights_ok and degen == 0 and
                       (len(nb_per_row) == 0 or nb_per_row.max() <= 3)),
        }
    os.makedirs(os.path.dirname(a.out) or ".", exist_ok=True)
    json.dump(rep, open(a.out, "w"), indent=1, sort_keys=True)
    bad = [(o, q) for o in rep for q, v in rep[o].items() if not v["ok"]]
    print(json.dumps({o: {q: {k: v for k, v in d.items() if k != "weights_sum_ok"} for q, d in rep[o].items()}
                      for o in rep}, sort_keys=True)[:1200])
    print("files %d, failing %d" % (sum(len(v) for v in rep.values()), len(bad)))


main()
