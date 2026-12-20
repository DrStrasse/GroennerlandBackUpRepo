"""Identify actual isolated insignia; plan rigid outward lift above occluding braid.
Never creates replacement signs or edits a male donor. Plan feeds female trial only.
"""
from pathlib import Path
import sys,json
import numpy as np
from scipy.spatial import cKDTree
R=Path('/var/tmp/gr_female_fix05');P=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'baseline_FIX04/tools'));from smd_io_v26 import read_smd
rows=[]
for family in ['fg','army']:
 srcdir=R/'donor_FIX02/modelsrc/male_04/fg' if family=='fg' else R/'donor_V35/v35/modelsrc/h/m04/army/svc'
 blank=read_smd(srcdir/'rank_00.smd');frames={}
 for side in [-1,1]:
  pt=np.unique(np.array([list(map(float,v[1:4])) for mat,tr in blank['triangles'] for v in tr if float(v[1])*side>0]),axis=0);c=pt.mean(0);_,_,M=np.linalg.svd(pt-c,full_matrices=False);N=M[-1];N*=np.sign(N[2]);frames[side]=(c,N)
 for grade in range(9,17):
  d=read_smd(srcdir/f'rank_{grade:02d}.smd');tr=d['triangles'];allpts=np.array([[list(map(float,v[1:4])) for v in t] for mat,t in tr]);flat=allpts.reshape(-1,3);par=np.arange(len(flat))
  def root(i):
   while par[i]!=i:par[i]=par[par[i]];i=par[i]
   return i
  def join(a,b):
   a=root(a);b=root(b)
   if a!=b:par[b]=a
  for a,b in cKDTree(flat).query_pairs(.00008):join(a,b)
  for i in range(len(tr)):join(i*3,i*3+1);join(i*3,i*3+2)
  comps={}
  for i in range(len(tr)):comps.setdefault(root(i*3),[]).append(i)
  lifts={};review=[]
  for side in [-1,1]:
   c,N=frames[side];signs=[];body=[]
   for idx in comps.values():
    pp=allpts[idx].reshape(-1,3)
    if pp[:,0].mean()*side<=0:continue
    amin=min(abs(pp[:,0]));amax=max(abs(pp[:,0]))
    # Actual mid/outboard insignia, not inner fastener, tip tab or long braid.
    if amin>5 and amin<8.12 and amax-amin<1.6:signs+=idx
    elif amax-amin>3:body+=idx
   if grade<13:
    signs=[i for i,(mat,tr) in enumerate(d['triangles']) if sum(float(v[1])*side for v in tr)/3>5 and all(abs(float(v[7])-.34375)<1e-6 and abs(float(v[8])-.09375)<1e-6 for v in tr)]
   if not signs or not body:
    review.append({'side':side,'status':'NO_AUTOMATIC_PLAN_REQUIRES_REVIEW'});continue
   pp=allpts[signs].reshape(-1,3);base=allpts[body].reshape(-1,3);low=float(((pp-c)@N).min());top=float(((base-c)@N).max());lift=max(0,top+.025-low)
   assert lift<.7,(family,grade,side,lift)
   for i in signs:lifts[str(i)]=lift
   review.append({'side':side,'sign_triangles':len(signs),'source_sign_bottom_local':low,'source_board_braid_top_local':top,'planned_rigid_lift_su':lift,'source_components_unchanged':True,'selection':'actual silver-star palette UV plus outboard region' if grade<13 else 'actual connected insignia components'})
  rows.append({'family':family,'grade':grade,'triangle_lift_su':lifts,'inspection':review});print('RELIEF_PLAN',family,grade,review,flush=True)
(P/'RANK_RELIEF_CLEARANCE_PLAN.json').write_text(json.dumps(rows,indent=2))
