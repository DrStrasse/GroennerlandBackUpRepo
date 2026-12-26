"""Diagnose non-manifold edges in elbow alta build: which vertices/areas."""
import sys
sys.path.insert(0, 'scripts')
from collections import Counter, defaultdict
import numpy as np
import smd_geomlib as G
import build_training_gear_v3 as B

body = G.BodySurface('compile/v16/modelsrc/humans/male_04/army/office/body.smd')
ec, enn, es, elp, er = B.build_elbow_pad_v3(body, side='L', detail=True, alta_style=True)
builders = {'cup': ec, 'neo': enn, 'strap': es, 'rivet': er}
# per-builder edge counts (each builder alone must be manifold)
def edge_nm(smd):
    cnt = Counter()
    pos = {}
    for t in smd['triangles']:
        verts = []
        for v in t[1]:
            key = (round(float(v[1]), 5), round(float(v[2]), 5), round(float(v[3]), 5))
            verts.append(key); pos[key] = (float(v[1]) * 2.54, float(v[2]) * 2.54, float(v[3]) * 2.54)
        for i in range(3):
            a, b = verts[i], verts[(i + 1) % 3]
            cnt[tuple(sorted((a, b)))] += 1
    bad = {e: c for e, c in cnt.items() if c != 2}
    return bad, pos

for nm, b in builders.items():
    smd = B.combine_with_ref(body.smd, [b])
    bad, pos = edge_nm(smd)
    nm_gt2 = {e: c for e, c in bad.items() if c > 2}
    print(f'{nm}: tris={len(smd["triangles"])} edges!=2: {len(bad)} edges>2: {len(nm_gt2)}')
    for e, c in list(nm_gt2.items())[:5]:
        print('   >2 edge', [tuple(round(x, 1) for x in pos[e[0]]), tuple(round(x, 1) for x in pos[e[1]])], 'count', c)

smd_all = B.combine_with_ref(body.smd, [ec, enn, es, er])
bad, pos = edge_nm(smd_all)
gt2 = {e: c for e, c in bad.items() if c > 2}
print(f'ALL: tris={len(smd_all["triangles"])} edges>2: {len(gt2)}')
pts = []
for e in gt2:
    pts.append(pos[e[0]]); pts.append(pos[e[1]])
if pts:
    P = np.array(pts)
    print('nm vertices cm min', P.min(axis=0).round(2), 'max', P.max(axis=0).round(2))
    for e, c in list(gt2.items())[:20]:
        print('  edge', tuple(round(x, 2) for x in pos[e[0]]), tuple(round(x, 2) for x in pos[e[1]]), 'x', c)
