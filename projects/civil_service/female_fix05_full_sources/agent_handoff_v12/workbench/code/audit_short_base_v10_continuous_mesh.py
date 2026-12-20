"""Visible-surface geometry diagnostics, NOT game acceptance.
Source V9 has overlapping UV islands, so distance tests are visibility-filtered rather than comparing UV identities.
"""
from pathlib import Path
import sys,json,struct,collections
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/'short_base_v9';O=R/'short_base_v10c';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,weights
rows=[]
def image(p):
 raw=p.read_bytes();w,h=struct.unpack_from('<HH',raw,16);return np.frombuffer(raw[-w*h*4:],np.uint8).reshape(h,w,4)
def alpha_at(im,uv):
 return im[int(((1-uv[1])%1)*im.shape[0])%im.shape[0],int((uv[0]%1)*im.shape[1])%im.shape[1],3]
def tree(tr):
 a=np.array([[list(map(float,v[1:4])) for v in t] for t in tr]);return BVHTree.FromPolygons(a.reshape(-1,3).tolist(),np.arange(a.size//3).reshape(-1,3).tolist(),all_triangles=True)
for ident in ['female_hawke','female_wraith']:
 old=read_smd(I/'modelsrc'/ident/'common/fix05_short_hair_base.smd');d=read_smd(O/'modelsrc'/ident/'common/fix05_short_hair_base.smd');ot=[t for m,t in old['triangles'] if m.endswith('short_hair')];nt=[t for m,t in d['triangles'] if min(float(v[8]) for v in t)>.12];a0=image(I/'addon/materials/models/gr/female_fix05/short_base_v9'/(ident+'_v9_short_hair.vtf'));a1=image(O/'addon/materials/models/gr/female_fix05/short_base_v10'/(ident+'_v10_short_base.vtf'));oldtree=tree(ot);newtree=tree(nt);a=[];b=[]
 for tr,im,target,dist in [(ot,a0,newtree,a),(nt,a1,oldtree,b)]:
  for t in tr:
   uv=np.mean([list(map(float,v[7:9])) for v in t],axis=0)
   if alpha_at(im,uv)<=107:continue
   q=np.mean([list(map(float,v[1:4])) for v in t],axis=0);dist.append(float(target.find_nearest(Vector(q))[3]))
 pp=np.array([[list(map(float,v[1:4])) for v in tr] for m,tr in d['triangles']]);area=np.linalg.norm(np.cross(pp[:,1]-pp[:,0],pp[:,2]-pp[:,0]),axis=1)/2;nn=np.array([[list(map(float,v[4:7])) for v in tr] for m,tr in d['triangles']]);nl=np.linalg.norm(nn,axis=2);physical_edges=collections.Counter();physical_tris=collections.Counter()
 for tr in nt:
  keys=[tuple(np.round(list(map(float,v[1:4])),5)) for v in tr];physical_tris[tuple(sorted(keys))]+=1
  for k in range(3):physical_edges[tuple(sorted((keys[k],keys[(k+1)%3])))]+=1
 row={'model':ident,'final_total_triangles':len(d['triangles']),'final_hair_triangles':len(nt),'zero_area_triangles':int((area<1e-9).sum()),'zero_normals':int((nl<.01).sum()),'normal_length_max_error':float(np.max(np.abs(nl-1))),'weight_sum_max_error':max(abs(sum(w for bi,w in weights(v))-1) for m,t in d['triangles'] for v in t),'duplicated_hair_geometric_triangles':sum(n-1 for n in physical_tris.values() if n>1),'hair_edges_with_more_than_2_faces':sum(n>2 for n in physical_edges.values()),'hair_open_boundary_edges':'Expected alpha-support outer boundary, not native skull seam','V9_visible_centroids_to_final_hair_max_su':max(a),'V9_visible_centroids_to_final_hair_p99_su':float(np.quantile(a,.99)),'final_visible_centroids_to_V9_hair_max_su':max(b),'final_visible_centroids_to_V9_hair_p99_su':float(np.quantile(b,.99)),'distance_scope':'Visible alpha-tested centroid samples, not a continuous Hausdorff proof','native_game_tested':False};assert row['zero_area_triangles']==row['zero_normals']==row['duplicated_hair_geometric_triangles']==row['hair_edges_with_more_than_2_faces']==0;rows.append(row);print('FINAL_V10_CONTINUOUS_AUDIT',row,flush=True)
(P/'SHORT_BASE_V10_FINAL_GEOMETRY_AUDIT.json').write_text(json.dumps(rows,indent=2))
