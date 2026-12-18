from pathlib import Path
import bpy,numpy as np,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;S=P.parent/'christoph_waltz_v08/delivery/Christoph_Waltz_Landa_HEAD_WIP_v08.blend';srcsha=hashlib.sha256(S.read_bytes()).hexdigest();bpy.ops.wm.open_mainfile(filepath=str(S));scene=bpy.context.scene;scene.frame_set(1);head=bpy.data.objects['CW_Head_Cage_WIP'];G=np.load(P.parent/'christoph_waltz_v05/work/V04_GEOMETRY.npz');q=np.array([p.co[:] for p in head.data.shape_keys.key_blocks['Basis'].data]);q0=G['head'];x,y,z=q.T;protected_old=G['protected'];neck=np.load(P.parent/'christoph_waltz_v08/work/V08_NECK_DELTA.npz')['weight']>0

def smooth(a):a=np.clip(a,0,1);return a*a*(3-2*a)
def g(a,c,w):return np.exp(-((a-c)/w)**2)
# Source identity supplies a continuous BOTH-surface pinna mask. No cartilage
# projection or front/back classification: that failed in v07 and is not reused.
V04=P.parent/'christoph_waltz_v04/delivery/Christoph_Waltz_Landa_HEAD_WIP_v04.blend'
with bpy.data.libraries.load(str(V04),link=False) as (src,dst):dst.objects=[n for n in src.objects if n.startswith('SOURCE v03 Ear.')]
parts=dst.objects;assert len(parts)==2;trees=[BVHTree.FromPolygons([v.co for v in o.data.vertices],[p.vertices[:] for p in o.data.polygons]) for o in parts];dist=np.full(len(q),100.)
for i,p in enumerate(q0):
 if abs(p[0])>5.9 and 7.8<p[2]<15.5:
  dist[i]=min(t.find_nearest(Vector(p))[3] for t in trees)
for o in parts:bpy.data.objects.remove(o,do_unlink=True)
ew=(1-smooth((dist-.06)/.90))*smooth((abs(q0[:,0])-5.95)/.90)*smooth((q0[:,2]-7.8)/.55)*(1-smooth((q0[:,2]-14.8)/.7));ew[neck]=0;ew[ew<.001]=0
# Photographs support lower/posterior placement. Bound-hitting automated fit is
# explicitly NOT applied. Use a moderated, render-reviewed art-directed move.
params=np.array([0.,.50,-.75,6.,1.]);side=np.sign(x);yy=y-1.5;zz=z-11.4;angle=np.deg2rad(params[3]);target=q.copy();target[:,0]+=side*params[0]-.07*side*(y-1.5);target[:,1]=1.5+yy*np.cos(angle)+zz*np.sin(angle)+params[1];target[:,2]=11.4+(-yy*np.sin(angle)+zz*np.cos(angle))*params[4]+params[2]
ear_delta=(target-q)*ew[:,None]
# Fair only the moving attachment collar, not the cartilage bowl or rim.
root=.18*(4*ew*(1-ew))*g(abs(x),6.8,.9)*g(y,2.,2.2)*g(z,11.3,3.2)
root[neck|(abs(x)<3.45)|(z<7.7)|((z>12.45)&(y<0))]=0
edges=np.array([e.vertices[:] for e in head.data.edges]);src=np.r_[edges[:,0],edges[:,1]];dst=np.r_[edges[:,1],edges[:,0]];degree=np.bincount(src,minlength=len(q));start=q+ear_delta;fair=start.copy()
for _ in range(24):
 sums=np.zeros_like(fair);np.add.at(sums,src,fair[dst]);fair+=(sums/np.maximum(degree,1)[:,None]-fair)*root[:,None]
 dd=fair-start;length=np.linalg.norm(dd,axis=1);fair=start+dd*np.minimum(1,.13/np.maximum(length,1e-12))[:,None]
ear_delta=fair-q
# User now explicitly requests cheek geometry: the old broad protected face
# mask is released ONLY in the lateral cheek band. Central features stay exact.
cheek_gate=smooth((abs(x)-3.55)/1.05)*smooth((z-7.8)/.7)*(1-smooth((z-11.75)/.75))*(1-smooth((y-.8)/1.0));cheek_gate[neck]=0
arch=g(abs(x),5.25,1.35)*g(y,-1.5,2.8)*g(z,10.75,1.1)
hollow=g(abs(x),5.0,1.25)*g(y,-.65,2.5)*g(z,8.85,.85)
cheek_delta=np.zeros_like(q);cheek_delta[:,0]=side*(.30*arch-.12*hollow);cheek_delta[:,1]=-.26*arch+.085*hollow;cheek_delta[:,2]=.09*arch
cheek_delta*=cheek_gate[:,None];d=ear_delta+cheek_delta
# Exact preservation gates for neck v08 and central facial features.
central=(abs(x)<3.45)|(z<7.7)|((z>12.45)&(y<0));frozen=central|neck;d[frozen]=0;d[np.linalg.norm(d,axis=1)<1e-6]=0
report={'status':'V09_CHEEKS_EAR_PLACEMENT_HAIR_CANDIDATE','source_v08_sha256':srcsha,'scope':'requested lateral cheek/zygomatic form, ear placement and limited hair silhouette correction','old_protected_face_vertices':int(protected_old.sum()),'old_protected_cheek_vertices_intentionally_revised':int(np.sum(protected_old&(np.linalg.norm(d,axis=1)>1e-6))),'neck_v08_moved_vertices_preserved':int(neck.sum()),'ear_parameters_art_directed':dict(zip(['lateral_cm','posterior_cm','vertical_cm','upper_back_tilt_deg','height_scale'],params.tolist())),'automatic_fit_not_applied_limits_reached':True,'cartilage_relief_projection_not_used':True,'attachment_fairing_capped_cm':.13,'not_a_scan_or_exact_anthropometry':True,'native_gmod_tested':False,'keys':{}}
for key in head.data.shape_keys.key_blocks:
 before=np.array([p.co[:] for p in key.data]);after=before+d
 for p,co in zip(key.data,after):p.co=co
 assert np.max(abs((after-before)[frozen]))==0
 report['keys'][key.name]={'central_face_neck_frozen_max_delta_cm':0.0}
for p,co in zip(head.data.vertices,q+d):p.co=co
head.data.update()
for name,weights in [('V09_EarPlacementWeight',ew),('V09_LateralCheekWeight',cheek_gate)]:
 attr=head.data.attributes.get(name) or head.data.attributes.new(name=name,type='FLOAT',domain='POINT')
 for p,w in zip(attr.data,weights):p.value=w
# Shape-only refinement of the inherited v07 hair atlas and volume. Same warp
# on shell and fibre curves; no broad ribs, no new random texture detail.
def hair_delta(points):
 a=np.asarray(points);xx,yy,zz=a.T;out=np.zeros_like(a);fore=g(xx,-2.0,2.7)*g(yy,-3.3,2.7)*g(zz,20.0,3.0);fringe=g(xx,-3.0,2.0)*g(yy,-4.7,1.7)*g(zz,18.5,1.4)
 out[:,2]+=.22*fore-.16*fringe-.11*g(xx,2.,2.5)*g(yy,-1.7,3)*g(zz,21,2)
 out[:,1]-=.13*fringe+.13*g(yy,8.7,2.4)*g(zz,17.8,3.8)
 out[:,0]-=np.sign(xx)*.10*g(abs(xx),6.4,1.5)*g(zz,16.5,2.3)*g(yy,1.5,4.)
 out[:,2]-=.16*g(abs(xx),6.5,1.0)*g(yy,.2,2.4)*g(zz,14.7,1.3)
 return out
hair_report=[]
for ob in scene.objects:
 if not ob.name.startswith('Hair /'):continue
 if ob.type=='MESH':
  arr=np.array([v.co[:] for v in ob.data.vertices]);dd=hair_delta(arr)
  for v,p in zip(ob.data.vertices,arr+dd):v.co=p
  ob.data.update()
 elif ob.type=='CURVE':
  pts=[p for sp in ob.data.splines for p in sp.points];arr=np.array([p.co[:3] for p in pts]);dd=hair_delta(arr)
  for p,co in zip(pts,arr+dd):p.co=(*co,1)
 else:continue
 ob['revision']='v09 silhouette-only refinement; v07 strand atlas retained';hair_report.append({'object':ob.name,'max_shape_delta_cm':float(np.linalg.norm(dd,axis=1).max())})
report['hair']=hair_report;report['max_head_delta_cm']=float(np.linalg.norm(d,axis=1).max());report['moved_head_vertices']=int(np.sum(np.linalg.norm(d,axis=1)>0));report['central_frozen_vertices']=int(frozen.sum());report['head_central_features_not_resculpted']=True
np.savez_compressed(P/'work/V09_DEFORMATION.npz',delta=d,frozen=frozen,ear_weight=ew,cheek_weight=cheek_gate,neck_mask=neck,ear_parameters=params)
head['revision']='v09 requested zygomatic/lateral cheek geometry, lower posterior ear placement, hair silhouette; neck v08 preserved';head['likeness_user_approved']=False
for im in bpy.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
scene.frame_set(1);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v09.blend'));assert hashlib.sha256(S.read_bytes()).hexdigest()==srcsha
(P/'work/BUILD_VALIDATION.json').write_text(json.dumps(report,indent=2));print('V09_BUILT',json.dumps(report),flush=True)
