from pathlib import Path
import sys,json,math,collections
import bpy,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix01');B=R/'baseline';K=R/'candidate';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
sys.path.insert(0,str(P));from skinning import world
reports=[]
def bary(tr,hit):
 a,b,c=np.array([list(map(float,v[1:4])) for v in tr]);ab=b-a;ac=c-a;h=hit-a;den=np.dot(ab,ab)*np.dot(ac,ac)-np.dot(ab,ac)**2
 v1=(np.dot(ac,ac)*np.dot(h,ab)-np.dot(ab,ac)*np.dot(h,ac))/den if abs(den)>1e-12 else 0;v2=(np.dot(ab,ab)*np.dot(h,ac)-np.dot(ab,ac)*np.dot(h,ab))/den if abs(den)>1e-12 else 0;ww=np.maximum([1-v1-v2,v1,v2],0);ww/=sum(ww);skin=collections.defaultdict(float)
 for coeff,tv in zip(ww,tr):
  for i,w in weights(tv):skin[i]+=coeff*w
 skin=sorted(skin.items(),key=lambda t:-t[1])[:3];total=sum(w for i,w in skin);return [(i,w/total) for i,w in skin]
for root in sorted((B/'modelsrc').glob('female_*')):
 for dep in ['fg','orpo','gestapo','komitet','party']:
  folder=root/dep;upper=read_smd(folder/'upper_long.smd');nodes=upper['nodes'];W=world(upper);a=W['ValveBiped.Bip01_R_UpperArm'][:3,3];ax=W['ValveBiped.Bip01_R_Forearm'][:3,3]-a;ax/=np.linalg.norm(ax);sel=[]
  for mat,vs in upper['triangles']:
   pp=np.array([list(map(float,v[1:4])) for v in vs]);arm=sum(w for v in vs for i,w in weights(v) if any(t in nodes[i][0] for t in ['R_UpperArm','R_Forearm','R_Clavicle','R_Shoulder','R_Elbow']))/3
   if arm>.35 and pp[:,0].mean()<-3.5:sel.append(vs)
  vv=[tuple(map(float,v[1:4])) for vs in sel for v in vs];bvh=BVHTree.FromPolygons(vv,[tuple(range(i,i+3)) for i in range(0,len(vv),3)],all_triangles=True)
  name='band2.smd' if dep=='party' else 'armband.smd';src=folder/name;d=read_smd(src);cache={};normals=collections.defaultdict(lambda:np.zeros(3))
  for mat,vs in d['triangles']:
   for v in vs:normals[tuple(v[1:4])]+=np.array(list(map(float,v[4:7])))
  misses=0;shifts=[];t_error=[]
  for mat,vs in d['triangles']:
   for v in vs:
    key=tuple(v[1:4])
    if key not in cache:
     p=np.array(list(map(float,v[1:4])));t=np.dot(p-a,ax);center=a+ax*t;dr=p-center;dr/=np.linalg.norm(dr);n=normals[key];layer=1 if np.dot(n,dr)>=0 else 0
     hit,no,ix,dist=bvh.ray_cast(Vector(center+dr*6),Vector(-dr),6.1)
     if hit is None or np.dot(np.array(hit)-center,dr)<.25:
      # Do not collapse the shoulder attachment to the torso in ambiguous ray sectors.
      near,no,ix,dist=bvh.find_nearest(Vector(p));hit=np.array(near);rad=float(np.dot(hit-center,dr));rad=max(.6,min(3.7,rad));misses+=1
     else:hit=np.array(hit);rad=float(np.dot(hit-center,dr))
     new=center+dr*(rad+.07+.06*layer);skin=bary(sel[ix],hit);cache[key]=(new,skin);shifts.append(float(np.linalg.norm(new-p)));t_error.append(abs(float(np.dot(new-p,ax))))
    new,skin=cache[key];v[0]=str(skin[0][0]);v[1:4]=[f'{x:.6f}' for x in new];v[9:]=[str(len(skin))]+[tok for i,w in skin for tok in [str(i),f'{w:.8f}']]
  # Recompute normals from changed geometry, retaining split inner/outer shells by source vertex key.
  nn=collections.defaultdict(lambda:np.zeros(3))
  for mat,vs in d['triangles']:
   pts=[np.array(list(map(float,v[1:4]))) for v in vs];normal=np.cross(pts[1]-pts[0],pts[2]-pts[0])
   for v in vs:nn[tuple(v[1:4])]+=normal
  for mat,vs in d['triangles']:
   for v in vs:
    normal=nn[tuple(v[1:4])];normal/=max(np.linalg.norm(normal),1e-10);v[4:7]=[f'{x:.6f}' for x in normal]
  ls=header(d)+['triangles']
  for mat,vs in d['triangles']:ls+=[mat]+[' '.join(v) for v in vs]
  dest=K/src.relative_to(B);dest.unlink();dest.write_text('\n'.join(ls+['end'])+'\n');reports.append({'model':root.name,'department':dep,'triangles':len(d['triangles']),'max_shift_su':max(shifts),'max_axial_shift_su':max(t_error),'ambiguous_ray_vertices':misses,'vertices':len(cache),'UV_material_triangle_order_unchanged':True,'status':'EXPERIMENTAL_RADIAL_FIT_REQUIRES_VISUAL_REVIEW'});print('BAND_REFIT',root.name,dep,misses,len(cache),flush=True)
(P/'BAND_REFIT_REPORT.json').write_text(json.dumps(reports,indent=2))
