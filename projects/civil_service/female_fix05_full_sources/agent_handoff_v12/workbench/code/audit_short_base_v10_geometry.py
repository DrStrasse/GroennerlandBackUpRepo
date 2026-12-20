from pathlib import Path
import bpy,sys,json,collections
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/'short_base_v9';O=R/'short_base_v10';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,weights
rows=[]
for ident in ['female_hawke','female_wraith']:
 old=read_smd(I/'modelsrc'/ident/'common/fix05_short_hair_base.smd');new=read_smd(O/'modelsrc'/ident/'common/fix05_short_hair_base.smd');ot=[t for m,t in old['triangles'] if m.endswith('short_hair')];nt=[t for m,t in new['triangles'] if min(float(v[8]) for v in t)>.12]
 op=np.array([[list(map(float,v[1:4])) for v in t] for t in ot]);np_=np.array([[list(map(float,v[1:4])) for v in t] for t in nt]);bt=BVHTree.FromPolygons(op.reshape(-1,3).tolist(),np.arange(op.size//3).reshape(-1,3).tolist(),all_triangles=True);newtree=BVHTree.FromPolygons(np_.reshape(-1,3).tolist(),np.arange(np_.size//3).reshape(-1,3).tolist(),all_triangles=True);dist=[];uv_err=[];uv_rows=[]
 for tr,pp in zip(nt,np_):
  uv=np.array([list(map(float,v[7:9])) for v in tr]);center=pp.mean(0);hit,no,ti,dd=bt.find_nearest(Vector(center));dist.append(dd);r=ot[ti];old_uv=barycentric_transform(hit,*[Vector(list(map(float,v[1:4]))) for v in r],*[Vector((float(v[7]),float(v[8]),0)) for v in r]);new_uv=uv.mean(0);restored=np.array([new_uv[0],(new_uv[1]-1)/.875]);delta=restored-np.array(old_uv[:2]);delta-=np.round(delta);e=float(np.linalg.norm(delta));uv_err.append(e)
  if e>.03:uv_rows.append({'center':center.tolist(),'old_uv':list(old_uv[:2]),'new_uv':restored.tolist(),'error':e})
 back=[]
 for pp in op:
  back.append(newtree.find_nearest(Vector(pp.mean(0)))[3])
 allp=np.array([[list(map(float,v[1:4])) for v in t] for m,t in new['triangles']]);area=np.linalg.norm(np.cross(allp[:,1]-allp[:,0],allp[:,2]-allp[:,0]),axis=1)/2
 rr={'model':ident,'total_triangles':len(new['triangles']),'new_to_old_hair_centroid_max_distance_su':max(dist),'new_to_old_hair_centroid_p99_su':float(np.quantile(dist,.99)),'old_to_new_hair_centroid_max_distance_su':max(back),'old_to_new_hair_centroid_p99_su':float(np.quantile(back,.99)),'UV_periodic_error_max':max(uv_err),'UV_periodic_error_p99':float(np.quantile(uv_err,.99)),'UV_errors_above_.03':uv_rows,'zero_area_triangles':int(np.sum(area<1e-9)),'max_bone_weight_sum_error':max(abs(sum(w for b,w in weights(v))-1) for m,t in new['triangles'] for v in t)};rows.append(rr);print('V10_GEOMETRY_AUDIT',ident,{k:v for k,v in rr.items() if k!='UV_errors_above_.03'},flush=True)
(P/'SHORT_BASE_V10_GEOMETRY_AUDIT.json').write_text(json.dumps(rows,indent=2))
