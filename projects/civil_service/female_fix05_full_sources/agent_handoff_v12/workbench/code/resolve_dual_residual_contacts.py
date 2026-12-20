"""Targeted residual native-scalp patches seen in actual four-view review.
Constrain the contacted OUTERMOST hat triangle, not just a raster sample. Smooth
local vertical corrections, no longitudinal stretch, global lift, head or hair editing.
"""
from pathlib import Path
import sys,json,copy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';H=R/'head_dual_v7';ns={'__file__':str(P/'fit_headwear_dual.py')};exec((P/'fit_headwear_dual.py').read_text().split('mods=')[0],ns);read_smd=ns['read_smd'];write_smd=ns['write_smd'];normals=ns['remake_normals'];rows=[]
def tree(a):return BVHTree.FromPolygons(a.tolist(),np.arange(len(a)).reshape(-1,3).tolist(),all_triangles=True)
for ident,hat in [('female_01','hat_cap'),('female_03','hat_beret')]:
 hd=read_smd(B/'modelsrc'/ident/'common/head.smd');hp=np.array([[list(map(float,v[1:4])) for v in tr] for _,tr in hd['triangles']]);samples=np.concatenate([hp.reshape(-1,3),hp.mean(1),(hp[:,0]+hp[:,1])/2,(hp[:,1]+hp[:,2])/2,(hp[:,2]+hp[:,0])/2]);samples=np.unique(np.round(samples[samples[:,2]>67.85],6),axis=0)
 for dep in ['fg','party']:
  for role in ['base','hair']:
   name=hat+('_hair' if role=='hair' else '')+'.smd';path=H/'modelsrc'/ident/dep/name;d=read_smd(path);orig=copy.deepcopy(d);vv=[v for _,tr in d['triangles'] for v in tr];p=np.array([list(map(float,v[1:4])) for v in vv]);original=p.copy();unique,inv=np.unique(np.round(p,7),axis=0,return_inverse=True);seedpos=unique.copy();kd=KDTree(len(unique))
   for i,point in enumerate(unique):kd.insert(Vector(point),i)
   kd.balance();hist=[]
   for iteration in range(4):
    bt=tree(p);seeds=np.zeros(len(unique));hits=0;worst=0.
    for sample in samples:
     h,no,ix,dist=bt.ray_cast(Vector((sample[0],sample[1],80)),Vector((0,0,-1)),20)
     if h is None or h.z<67.65:continue
     deficit=sample[2]+.12-h.z
     if deficit>.008:
      hits+=1;worst=max(worst,deficit)
      for vertex in inv[ix*3:ix*3+3]:seeds[vertex]=max(seeds[vertex],deficit+.015)
    hist.append({'iteration':iteration,'native_scalp_samples_needing_clearance':hits,'largest_vertical_deficit_su':float(worst)});print('RESIDUAL_CONTACT',ident,dep,role,iteration,hits,worst,flush=True)
    if not hits:break
    delta=seeds.copy()
    for i in np.where(seeds>0)[0]:
     for point,j,dist in kd.find_range(Vector(seedpos[i]),1.0):
      weight=1. if dist<.25 else max(0,1-((dist-.25)/.75)**2)**2;delta[j]=max(delta[j],seeds[i]*weight)
    unique[:,2]+=delta;assert (unique[:,2]-seedpos[:,2]).max()<.85,(ident,role,'unexpected large local correction');p=unique[inv]
   for j,v in enumerate(vv):v[1:4]=[f'{x:.7f}' for x in p[j]]
   normals(d,orig);path.unlink();write_smd(path,d);rows.append({'model':ident,'department':dep,'filename':name,'iterations':hist,'max_additional_local_vertical_correction_su':float((p[:,2]-original[:,2]).max()),'xy_changed':False,'global_lift_su':0.,'native_head_external_hair_and_accessories_unchanged':True})
(P/'HEADWEAR_DUAL_RESIDUAL_CONTACT_FIX.json').write_text(json.dumps(rows,indent=2));print('RESIDUAL_CONTACT_PATCHES_COMPLETE',len(rows),flush=True)
