from pathlib import Path
import sys,os,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';K=R/'candidate';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));sys.path.insert(0,str(P));from diagnostic_poses import deform,matrices
ns={'__file__':str(P/'build_ranks_v2.py')};exec((P/'build_ranks_v2.py').read_text().split('plan=')[0],ns);frame=ns['frame'];points=ns['points'];rows=[]
for dep in ['fg','army']:
 folder=K/'modelsrc/female_01'/dep;u=read_smd(folder/'upper_long.smd');blank=read_smd(folder/'rank_approved_V04_blank.smd');frames={s:frame(points(blank,s),s) for s in [-1,1]};up,_=deform(u,'rest',weights);mask=(up.reshape(-1,3,3)[:,:,2].max(1)>55)&(np.abs(up.reshape(-1,3,3)[:,:,0]).mean(1)>2.8);trees={}
 for pose in ['rest','arms_forward','arms_up']:
  posed,_=deform(u,pose,weights);tris=posed.reshape(-1,3,3)[mask];verts=tris.reshape(-1,3);trees[pose]=BVHTree.FromPolygons(verts.tolist(),[tuple(range(i,i+3)) for i in range(0,len(verts),3)],all_triangles=True)
 for grade in [0,9,16]:
  d=read_smd(folder/f'project_f_rank_{grade:02d}.smd');vv=[v for _,tr in d['triangles'] for v in tr];original=np.array([list(map(float,v[1:4])) for v in vv]);nn=np.array([frames[1 if p[0]>0 else -1][1][:,2] for p in original]);results=[]
  for lift in [0,.1,.2,.4,.6,1.]:
   for i,v in enumerate(vv):v[1:4]=[str(x) for x in original[i]+nn[i]*lift]
   for pose,bt in trees.items():
    pts,_=deform(d,pose,weights);tt=pts.reshape(-1,3,3);edges=np.concatenate([tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]]]);edges=np.unique(np.round(edges,6).reshape(-1,6),axis=0).reshape(-1,2,3);hits=0;examples=[]
    for a,b in edges:
     v=b-a;length=np.linalg.norm(v)
     if length<1e-7:continue
     hit,no,ix,dist=bt.ray_cast(Vector(a+v/length*.0001),Vector(v/length),max(0.,length-.0002))
     if hit is not None:hits+=1;examples.append(list(hit)) if len(examples)<4 else None
    rr={'department':dep,'grade':grade,'lift':lift,'pose':pose,'hits':hits,'examples':examples};results.append(rr);print('CLEARANCE_TRIAL',dep,grade,lift,pose,hits,flush=True)
  rows+=results;(P/'RANK_CLEARANCE_TRIALS.json').write_text(json.dumps(rows,indent=2))
