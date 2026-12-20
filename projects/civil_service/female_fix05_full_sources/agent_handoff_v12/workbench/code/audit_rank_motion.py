"""Exact segment-vs-posed-shirt surface test, representative source rank families.
Separate from native game animation acceptance. Never alters geometry.
"""
from pathlib import Path
import sys,os,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';K=R/'candidate'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));sys.path.insert(0,str(P));from diagnostic_poses import deform
mods=[m for m in json.loads((K/'MODELS.json').read_text()) if m['department'] in ['fg','army']];rows=[]
for m in mods:
 ident=m['model'];dep=m['department']
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 folder=(K/m['qc']).parent;u=read_smd(folder/'upper_long.smd');up,_=deform(u,'rest',weights);up=up.reshape(-1,3,3);mask=(up[:,:,2].max(1)>55)&(np.abs(up[:,:,0]).mean(1)>2.8)
 for pose in ['rest','arms_forward','arms_up','crouch']:
  posed,_=deform(u,pose,weights);tris=posed.reshape(-1,3,3)[mask];verts=tris.reshape(-1,3);bt=BVHTree.FromPolygons(verts.tolist(),[tuple(range(i,i+3)) for i in range(0,len(verts),3)],all_triangles=True)
  for grade in [0,9,16]:
   d=read_smd(folder/f'project_f_rank_{grade:02d}.smd');pts,_=deform(d,pose,weights);tt=pts.reshape(-1,3,3);edges=np.concatenate([tt[:,[0,1]],tt[:,[1,2]],tt[:,[2,0]]]);edges=np.unique(np.round(edges,6).reshape(-1,6),axis=0).reshape(-1,2,3);hits=0;examples=[]
   for a,b in edges:
    v=b-a;length=np.linalg.norm(v)
    if length<1e-7:continue
    direction=v/length;hit,no,ix,dist=bt.ray_cast(Vector(a+direction*.0001),Vector(direction),max(0.,length-.0002))
    if hit is not None:hits+=1;examples.append(list(hit)) if len(examples)<3 else None
   rows.append({'model':ident,'department':dep,'pose':pose,'representative_grade':grade,'unique_directed_edges_tested':len(edges),'edges_intersecting_actual_posed_tunic':hits,'intersection_examples':examples,'native_acceptance':False});print('RANK_MOTION',ident,dep,pose,grade,hits,flush=True)
(P/'RANK_REPRESENTATIVE_MOTION_AUDIT.json').write_text(json.dumps(rows,indent=2))
