"""Diagnostic nearest-surface clearances, not a proof of all-animation collision.
Garment normals are oriented radially away from upper-arm axis in rest, then posed.
Only outer band surface is tested; the intentional inner thickness is separate.
"""
from pathlib import Path
import os,sys,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;K=Path('/var/tmp/gr_uniform_fix04/kit');sys.path.insert(0,str(K/'tools'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));from skinning import world,pose_matrices
models=['female_01','female_wraith'];reports=[]
def posed(vertices,T):
 pos=np.array([[*map(float,v[1:4]),1] for v in vertices]);out=np.zeros((len(vertices),3));bybone={}
 for j,v in enumerate(vertices):
  for i,w in weights(v):bybone.setdefault(i,[]).append((j,w))
 for i,rows in bybone.items():
  ids=np.array([j for j,w in rows]);ws=np.array([w for j,w in rows]);out[ids]+=(pos[ids]@T[i].T)[:,:3]*ws[:,None]
 return out
for ident in models:
 garment=read_smd(K/'modelsrc'/ident/'fg/upper_long.smd');gv=[v for m,tr in garment['triangles'] for v in tr];rest=np.array([list(map(float,v[1:4])) for v in gv]).reshape(-1,3,3);W=world(garment);O=W['ValveBiped.Bip01_R_UpperArm'][:3,3];A=W['ValveBiped.Bip01_R_Forearm'][:3,3]-O;A/=np.linalg.norm(A);ctr=rest.mean(1)-O;rad=ctr-np.outer(ctr@A,A);norm=np.cross(rest[:,1]-rest[:,0],rest[:,2]-rest[:,0]);flip=np.sum(norm*rad,axis=1)<0
 for pose in ['rest','elbow','raised']:
  T=pose_matrices(garment,pose);gp=posed(gv,T);faces=[(i,i+2,i+1) if flip[i//3] else (i,i+1,i+2) for i in range(0,len(gp),3)];bvh=BVHTree.FromPolygons(gp.tolist(),faces,all_triangles=True)
  for dep in ['fg','party']:
   band=read_smd(K/'modelsrc'/ident/dep/('band2.smd' if dep=='party' else 'armband.smd'));unique={tuple(v[1:4]):v for m,tr in band['triangles'][:40*128*2] for v in tr};bp=posed(list(unique.values()),T);dists=[]
   for p in bp:
    hit,no,ix,dist=bvh.find_nearest(Vector(p));dists.append(float((Vector(p)-hit).dot(no)))
   v=np.array(dists);row={'model':ident,'department':dep,'pose':pose,'outer_vertices':len(v),'signed_nearest_surface_distance_min_p01_median_max_su':[float(np.min(v)),float(np.percentile(v,1)),float(np.median(v)),float(np.max(v))],'negative_nearest_surface_fraction':float(np.mean(v<0)),'below_minus_0_05_su':int(sum(v<-.05)),'method_limit':'Nearest garment triangle radially oriented in bind pose. Diagnostic, not robust solid containment nor engine test.'};row['worst_samples']=[{'rest':list(map(float,list(unique.values())[int(i)][1:4])),'posed':bp[i].tolist(),'signed':float(v[i])} for i in np.argsort(v)[:5]];reports.append(row);print('OUTER_CLEARANCE_DIAGNOSTIC',json.dumps(row),flush=True)
(P/'WORST_CLEARANCE_SAMPLES.json').write_text(json.dumps(reports,indent=2))
