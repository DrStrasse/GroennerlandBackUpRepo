"""Analytic LBS seam check against original native cranial edges, NOT game acceptance."""
from pathlib import Path
import sys,json,collections,hashlib
import numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';K=R/'candidate';sys.path[:0]=[str(B/'tools'),str(P),str(P.parent/'uniform_fix02')];from smd_io_v26 import read_smd,weights
from diagnostic_poses import matrices
rows=[]
def sk(v,mm):
 p=np.r_[list(map(float,v[1:4])),1.];return sum(w*(mm[i]@p)[:3] for i,w in weights(v))
for ident,mat in [('female_hawke','hawke_face'),('female_wraith','kit_facemap_diff')]:
 source=B/'modelsrc'/ident/'common/head.smd';native=read_smd(source);d=read_smd(R/'short_base_v9/modelsrc'/ident/'common/fix05_short_hair_base.smd');vv=[v for m,t in native['triangles'] if m==mat for v in t];pp=np.array([list(map(float,v[1:4])) for v in vv]);u,iv=np.unique(np.round(pp,5),axis=0,return_inverse=True);reps={int(i):vv[j] for j,i in enumerate(iv)};edges=collections.Counter(tuple(sorted((int(t[k]),int(t[(k+1)%3])))) for t in iv.reshape(-1,3) for k in range(3));boundary=[(a,b) for (a,b),n in edges.items() if n==1];a=np.array([list(map(float,reps[i][1:4])) for i,j in boundary]);b=np.array([list(map(float,reps[j][1:4])) for i,j in boundary]);ab=b-a;den=np.sum(ab*ab,axis=1);seam={tuple(v[1:4]):v for material,tr in d['triangles'] if material.endswith('_skull_skin') for v in tr if abs(float(v[8]))<1e-8};matched=[]
 for v in seam.values():
  p=np.array(list(map(float,v[1:4])));t=np.clip(np.sum((p-a)*ab,axis=1)/np.maximum(den,1e-12),0,1);dist=np.linalg.norm(a+ab*t[:,None]-p,axis=1);j=int(np.argmin(dist));assert dist[j]<1e-4;matched.append((v,boundary[j],float(t[j])))
 for pose in ['rest','head_turn','head_tilt','arms_forward','arms_up','crouch']:
  mm=matrices(native,pose);err=[]
  for v,(a,b),t in matched:err.append(float(np.linalg.norm(sk(v,mm)-(sk(reps[a],mm)*(1-t)+sk(reps[b],mm)*t))))
  rows.append({'model':ident,'pose':pose,'native_head_unchanged_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'scalp_boundary_samples':len(matched),'max_seam_position_difference_su':max(err),'p95_seam_position_difference_su':float(np.quantile(err,.95)),'test':'analytic source LBS against immutable native boundary edges; refinement interpolation error measured, not assumed zero','native_flex_and_game_acceptance':False});print('SCALP_SEAM_LBS',ident,pose,max(err),flush=True)
(P/'SHORT_BASE_V9_SEAM_POSE_DIAGNOSTIC.json').write_text(json.dumps(rows,indent=2))
