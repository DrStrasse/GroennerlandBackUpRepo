"""Local cloth seating for only Hawke/Wraith native-role hats. No whole-hat lift/scale.
External-hair role hat copies untouched. Faces, heads, original hairstyles immutable.
"""
from pathlib import Path
import sys,json,copy,hashlib,os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';B=R/'baseline_FIX04';O=R/'short_base_v9';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
ns={'__file__':str(P/'fit_headwear_dual.py')};exec((P/'fit_headwear_dual.py').read_text().split('mods=')[0],ns);remake=ns['remake_normals'];rows=[]
for ident in ['female_hawke','female_wraith']:
 base=read_smd(O/'modelsrc'/ident/'common/fix05_short_hair_base.smd');head=read_smd(B/'modelsrc'/ident/'common/head.smd');tri=[t for m,t in base['triangles']]+[t for m,t in head['triangles'] if m in ['hawke_face','kit_facemap_diff']];pp=np.array([[list(map(float,v[1:4])) for v in t] for t in tri]);bt=BVHTree.FromPolygons(pp.reshape(-1,3).tolist(),np.arange(pp.size//3).reshape(-1,3).tolist(),all_triangles=True);center=np.array([0 if ident=='female_hawke' else -.06,-.15,64.7])
 for dep in os.environ.get('HAT_DEPARTMENTS','fg,orpo,gestapo,komitet,army,party').split(','):
  for hat in ['peaked','cap','beret']:
   rel=Path('modelsrc')/ident/dep/f'hat_{hat}.smd';src=(R/os.environ.get('OWNER_HAT_SOURCE_ROOT','candidate'))/rel;d=read_smd(src);old=copy.deepcopy(d);cache={};mov=[]
   cp=np.array([[list(map(float,v[1:4])) for v in tr] for ma,tr in old['triangles'] if 'cloth' in ma or ma=='u_584fd7ffd1fa11a8']);ct=BVHTree.FromPolygons(cp.reshape(-1,3).tolist(),np.arange(cp.size//3).reshape(-1,3).tolist(),all_triangles=True)
   for material,tr in d['triangles']:
    for v in tr:
     key=tuple(v[1:4])
     if key not in cache:
      q=np.array(list(map(float,key)));vec=q-center;le=np.linalg.norm(vec);dr=vec/max(le,1e-12);new=q.copy()
      if q[2]>66.50:
       origin=center.copy();travel=0.;outer=0.
       for step in range(20):
        h,n,i,dist=bt.ray_cast(Vector(origin),Vector(dr),15-travel)
        if h is None:break
        travel+=dist;outer=travel;origin=np.array(h)+dr*.002;travel+=.002
       ch,cn,ci,cr=ct.ray_cast(Vector(center),Vector(dr),15.)
       if ch is not None and 1.<outer and abs(le-cr)<.65 and outer+.18>cr:
        # Move cloth, band and neighbouring trim by the SAME local radial field.
        # This preserves their existing layer order instead of pushing cloth through trim.
        new=center+dr*(le+outer+.18-cr)
      cache[key]=new
      if np.linalg.norm(new-q)>1e-8:mov.append(float(np.linalg.norm(new-q)))
     v[1:4]=[f'{x:.7f}' for x in cache[key]]
   remake(d,old);dst=O/rel;dst.parent.mkdir(parents=True,exist_ok=True);write_smd(dst,d)
   rows.append({'model':ident,'department':dep,'hat':hat,'source_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'output_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'locally_moved_unique_points':len(mov),'max_local_radial_offset_su':max(mov,default=0.),'whole_hat_lift_or_scale':False,'UV_materials_triangle_order_weights_unchanged':True,'external_hair_hat_copy_unchanged':True})
if os.environ.get('HAT_DEPARTMENTS'):
 rows=[r for r in json.loads((P/'SHORT_BASE_V9_LOCAL_OWNER_HAT_FIT.json').read_text()) if r['department'] not in os.environ['HAT_DEPARTMENTS'].split(',')]+rows
(P/'SHORT_BASE_V9_LOCAL_OWNER_HAT_FIT.json').write_text(json.dumps(rows,indent=2));print('LOCAL_OWNER_HATS_FITTED',len(rows),'max offset',max(r['max_local_radial_offset_su'] for r in rows),flush=True)
