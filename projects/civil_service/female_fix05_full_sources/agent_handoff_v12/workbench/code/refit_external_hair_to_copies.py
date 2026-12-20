"""Final external hairstyle copies fitted to final physical HAT copies.
Does not write the native head or original Hair0..3 or any accepted belt.
"""
from pathlib import Path
import sys,json,os,copy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';H=R/os.environ.get('HEAD_ROOT','head_dual_v7');ns={'__file__':str(P/'fit_headwear_dual.py')};exec((P/'fit_headwear_dual.py').read_text().split('mods=')[0],ns);read_smd=ns['read_smd'];write_smd=ns['write_smd'];normal=ns['remake_normals'];profiles=ns['PROFILES'];smooth=ns['smooth'];rows=[]
for m in json.loads((B/'MODELS.json').read_text()):
 if m['department'] not in ['fg','party']:continue
 hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None)
 if not hg or not hg['states'][0]['file']:continue
 ident=m['model'];dep=m['department'];folder=(B/m['qc']).parent;root=H/'modelsrc'/ident/dep;profile=profiles[ident]
 for hi,hat in enumerate(['hat_peaked','hat_cap','hat_beret'],1):
  d=read_smd(folder/hg['states'][0]['file']);original=copy.deepcopy(d);target=read_smd(root/(hat+'_hair.smd'));vs=[tuple(map(float,v[1:4])) for _,tr in target['triangles'] for v in tr];bt=BVHTree.FromPolygons(vs,[tuple(range(i,i+3)) for i in range(0,len(vs),3)],all_triangles=True);hc=np.array([0.,-.65+profile[1],68.+profile[2]]);cache={};before=[];after=[]
  for _,tr in d['triangles']:
   for v in tr:
    key=tuple(v[1:4]);p=np.array(list(map(float,key)))
    if key not in cache:
     q=p.copy();start=66.3+profile[2];blend=float(smooth((p[2]-start)/.65));ray=p-hc;length=np.linalg.norm(ray)
     if blend>0 and length>1e-6:
      hit,nn,ix,dist=bt.ray_cast(Vector(hc),Vector(ray/length),20)
      if hit is not None and length>dist-.18:q=p+(hc+ray/length*max(.1,dist-.18)-p)*blend
      roof,_,_,_=bt.ray_cast(Vector((q[0],q[1],80)),Vector((0,0,-1)),20)
      if roof is not None and q[2]>roof.z-.18:q[2]+=(roof.z-.18-q[2])*blend
     cache[key]=q
    v[1:4]=[f'{x:.7f}' for x in cache[key]];before.append(p);after.append(cache[key])
  normal(d,original);out=root/f'fix05_hair_hat{hi}.smd';out.unlink();write_smd(out,d);delta=np.linalg.norm(np.array(after)-before,axis=1);rows.append({'model':ident,'department':dep,'hat_copy':hat+'_hair.smd','hair_copy':out.name,'maximum_hair_copy_adjustment_su':float(delta.max()),'native_head_original_Hair_and_weights_unchanged':True});print('HAIR_TO_REAL_HAT_COPY',ident,dep,hi,flush=True)
(P/'HEADWEAR_DUAL_EXTERNAL_HAIR_FIT.json').write_text(json.dumps(rows,indent=2));print('EXTERNAL_HAIR_REFIT_COMPLETE',len(rows),flush=True)
