from pathlib import Path
import sys,json,numpy as np
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'head_dual_v2';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd
rows=[]
def arr(d):return np.array([[list(map(float,v[1:4])) for v in tr] for _,tr in d['triangles']])
def tree(a):return BVHTree.FromPolygons(a.reshape(-1,3).tolist(),np.arange(a.size//3).reshape(-1,3).tolist(),all_triangles=True)
for ident in ['female_06','female_07','female_rochelle','female_zoey']:
 h=arr(read_smd(B/'modelsrc'/ident/'common/head.smd'));d=read_smd(O/'modelsrc'/ident/'fg/hat_beret.smd');a=arr(d);pairs=tree(a).overlap(tree(h));ii=sorted({x for x,y in pairs});aa=a[ii].mean(1) if ii else np.empty((0,3));rr={'model':ident,'overlap_pairs':len(pairs),'hat_triangles':ii,'centers':aa.tolist()};rows.append(rr);print('BERET_DUAL_CONTACT',ident,len(pairs),aa.min(0).tolist() if len(aa) else None,aa.max(0).tolist() if len(aa) else None,flush=True)
(P/'HEADWEAR_DUAL_BERET_CONTACTS.json').write_text(json.dumps(rows,indent=2))
