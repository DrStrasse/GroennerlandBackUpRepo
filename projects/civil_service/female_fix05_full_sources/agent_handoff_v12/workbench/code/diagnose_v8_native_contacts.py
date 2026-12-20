from pathlib import Path
import sys,json,numpy as np
from mathutils.bvhtree import BVHTree
B=Path('/var/tmp/gr_female_fix05/baseline_FIX04');H=B.parent/'head_dual_v8';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd
for ident,hat in [('female_01','hat_cap'),('female_01','hat_beret'),('female_03','hat_beret'),('female_fang','hat_beret')]:
 hd=read_smd(B/'modelsrc'/ident/'common/head.smd');hp=np.array([[list(map(float,v[1:4])) for v in tr] for _,tr in hd['triangles']]);hdtri=[tuple(range(i,i+3)) for i in range(0,hp.size//3,3)];hb=BVHTree.FromPolygons(hp.reshape(-1,3).tolist(),hdtri,all_triangles=True);ht=read_smd(H/'modelsrc'/ident/'fg'/(hat+'.smd'));tp=np.array([[list(map(float,v[1:4])) for v in tr] for _,tr in ht['triangles']]);tb=BVHTree.FromPolygons(tp.reshape(-1,3).tolist(),[tuple(range(i,i+3)) for i in range(0,tp.size//3,3)],all_triangles=True);hits=hb.overlap(tb);htidx=sorted(set(b for a,b in hits));points=tp[htidx].mean(1)
 print(ident,hat,'contacts',len(hits),'hatfaces',len(htidx),'bounds',points.min(0).tolist() if len(points) else None,points.max(0).tolist() if len(points) else None,flush=True)
 if len(points):print('CONTACT_CENTROIDS',np.round(points,3).tolist(),flush=True)
