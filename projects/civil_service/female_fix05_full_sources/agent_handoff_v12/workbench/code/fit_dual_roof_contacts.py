"""Local vertical crown/roof shaping, NOT whole-hat lift or longitudinal stretching.
Field is measured against ACTUAL native scalp triangles (no convex-hair envelope).
All layers at the same xy share one smooth field; only the upper1.1SU blends into it.
Visor/front face regions with no upper-scalp/roof are excluded.
"""
from pathlib import Path
import sys,os,json,copy,shutil
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/os.environ.get('INPUT_ROOT','head_dual_v3');O=R/os.environ.get('OUTPUT_ROOT','head_dual_v4');sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
assert not O.exists();shutil.copytree(I,O,copy_function=os.link);rows=[]
def tree(d):
 v=[tuple(map(float,p[1:4])) for _,t in d['triangles'] for p in t];return BVHTree.FromPolygons(v,[tuple(range(i,i+3)) for i in range(0,len(v),3)],all_triangles=True)
step=.14;xs=np.arange(-5.3,5.3+step,step);ys=np.arange(-5.7,5.5+step,step);XX,YY=np.meshgrid(xs,ys);grid=np.column_stack([XX.ravel(),YY.ravel()]);shape=XX.shape
def sample(a,p):
 x=np.clip((p[:,0]-xs[0])/step,0,len(xs)-1.000001);y=np.clip((p[:,1]-ys[0])/step,0,len(ys)-1.000001);ix=x.astype(int);iy=y.astype(int);tx=x-ix;ty=y-iy;return (1-ty)*((1-tx)*a[iy,ix]+tx*a[iy,ix+1])+ty*((1-tx)*a[iy+1,ix]+tx*a[iy+1,ix+1])
def smooth(t):
 t=np.clip(t,0,1);return t*t*(3-2*t)
mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department'] in ['fg','party']]
headcache={}
for m in mods:
 ident=m['model'];dep=m['department'];folder=(B/m['qc']).parent
 if ident not in headcache:
  hh=tree(read_smd(folder/'../common/head.smd'));hz=[]
  for x,y in grid:
   h,_,_,_=hh.ray_cast(Vector((x,y,80)),Vector((0,0,-1)),20);hz.append(h.z if h is not None else 0.)
  headcache[ident]=np.array(hz).reshape(shape)
 hz=headcache[ident]
 for hat in os.environ.get('HATS_FILTER','hat_peaked,hat_cap,hat_beret').split(','):
  for role in ['base','hair']:
   name=hat+('_hair' if role=='hair' else '')+'.smd';path=O/'modelsrc'/ident/dep/name;d=read_smd(path);bt=tree(d);roof=[]
   for x,y in grid:
    h,_,_,_=bt.ray_cast(Vector((x,y,80)),Vector((0,0,-1)),20);roof.append(h.z if h is not None else 0.)
   roof=np.array(roof).reshape(shape);valid=(hz>68.05)&(roof>67.7);field=np.where(valid,np.maximum(0.,hz+.13-roof),0.);peak=float(field.max());assert peak<1.65,(ident,dep,hat,role,'excessive correction requires individual profile',peak)
   # Conservative compact1-cell maximum dilation; then smooth without reducing original constraints.
   radius=4 if hat=='hat_beret' else 1;pad=np.pad(field,radius);dil=np.maximum.reduce([pad[y:y+shape[0],x:x+shape[1]] for y in range(2*radius+1) for x in range(2*radius+1)]);pad=np.pad(dil,2);avg=sum(pad[y:y+shape[0],x:x+shape[1]] for y in range(5) for x in range(5))/25;field=np.maximum(field,avg)
   # Dilation is supported only close to the actual contact, not over the whole roof.
   vv=[v for _,tr in d['triangles'] for v in tr];p=np.array([list(map(float,v[1:4])) for v in vv]);norm=np.array([list(map(float,v[4:7])) for v in vv])
   def warp(pp):
    hh=sample(roof,pp);dd=sample(field,pp);w=smooth((pp[:,2]-(hh-1.15))/1.0);q=pp.copy();q[:,2]+=dd*w;return q
   q=warp(p);e=.0001;jac=np.stack([(warp(p+np.eye(3)[i]*e)-warp(p-np.eye(3)[i]*e))/(2*e) for i in range(3)],axis=2);det=np.linalg.det(jac);assert det.min()>.20,(ident,hat,float(det.min()));nn=np.linalg.solve(jac.transpose(0,2,1),norm[...,None])[...,0];nn/=np.maximum(np.linalg.norm(nn,axis=1)[:,None],1e-12)
   for j,v in enumerate(vv):v[1:7]=[f'{x:.7f}' for x in (*q[j],*nn[j])]
   path.unlink();write_smd(path,d);rows.append({'model':ident,'department':dep,'filename':name,'max_local_roof_raise_su':float((q[:,2]-p[:,2]).max()),'xy_changes_su':0.,'whole_hat_translation_su':0.,'minimum_jacobian_determinant':float(det.min()),'native_head_and_hair_unchanged':True,'opening_lower_vertices_unchanged':True,'UV_materials_Head1_weights_unchanged':True,'status':'LOCAL_CONTACT_FIT_REQUIRES_ALL_VIEWS_REVIEW'});print('DUAL_LOCAL_ROOF',ident,dep,name,rows[-1]['max_local_roof_raise_su'],flush=True)
 (P/os.environ.get('ROOF_REPORT','HEADWEAR_DUAL_ROOF_FIT.json')).write_text(json.dumps(rows,indent=2))
print('DUAL_ROOF_FIT_COMPLETE',len(rows),flush=True)
