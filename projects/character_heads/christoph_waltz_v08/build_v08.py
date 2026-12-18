from pathlib import Path
import bpy,numpy as np,json,hashlib,math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;S=P.parent/'christoph_waltz_v07/delivery/Christoph_Waltz_Landa_HEAD_WIP_v07.blend';source_hash=hashlib.sha256(S.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(S));scene=bpy.context.scene;scene.frame_set(1);head=bpy.data.objects['CW_Head_Cage_WIP'];G=np.load(P.parent/'christoph_waltz_v05/work/V04_GEOMETRY.npz');protected=G['protected'];q=np.array([p.co[:] for p in head.data.shape_keys.key_blocks['Basis'].data]);old=G['head'];x,y,z=q.T
# Identify the original exposed neck surface, NOT all low vertices of the face.
V04=P.parent/'christoph_waltz_v04/delivery/Christoph_Waltz_Landa_HEAD_WIP_v04.blend'
with bpy.data.libraries.load(str(V04),link=False) as (src,dst):
 assert 'SOURCE v03 neck' in src.objects;dst.objects=['SOURCE v03 neck']
necksource=dst.objects[0];tree=BVHTree.FromPolygons([v.co for v in necksource.data.vertices],[p.vertices[:] for p in necksource.data.polygons])
dist=np.full(len(q),100.)
for i,p in enumerate(old):
 if p[2]<8.4 and not protected[i]:
  hit,normal,idx,dd=tree.find_nearest(Vector(p));dist[i]=dd if dd is not None else 100
bpy.data.objects.remove(necksource,do_unlink=True)
def smooth(a):a=np.clip(a,0,1);return a*a*(3-2*a)
weight=np.exp(-(dist/.62)**2)*(1-smooth((z-5.5)/2.6));weight[z<0]=1;weight*=smooth((old[:,1]+1.4)/.5);weight[protected]=0;weight[z>=8.1]=0;weight[weight<.001]=0
# Anatomical width/depth, with a flared lower root, not a uniform scale of the head.
lower=1-smooth((z+6)/7.0);upper=1-smooth((z-2)/4.6)
expansion=.34+.08*lower
cy=2.85;d=np.zeros_like(q);d[:,0]=x*expansion
# Restore anterior neck and posterior mass, keeping a smooth submandibular fade.
d[:,1]=(y-cy)*(.17+.07*lower)-.14*upper
angle=np.arctan2(x,-(y-cy));course=.40+.62*smooth((z+4)/10)
scm=.115*np.exp(-((abs(angle)-course)/.23)**2)*smooth((z+6)/2)*(1-smooth((z-4.5)/2.5))
rad=np.c_[x,y-cy,np.zeros(len(q))];rad/=np.maximum(np.linalg.norm(rad,axis=1)[:,None],1e-9);d+=rad*scm[:,None]
d*=weight[:,None];d[protected]=0
report={'status':'V08_NECK_PROPORTION_CANDIDATE_REQUIRES_VISUAL_REVIEW','source_v07_sha256':source_hash,'scope':'neck width, depth, lower flare and submandibular/nuchal transitions only','protected_face_vertices':int(protected.sum()),'unchanged_entire_head_above_z_cm':8.1,'hair_and_eyes_objects_untouched':True,'chin_anterior_vertices_unchanged':True,'neck_length_unchanged':True,'native_collar_fit_tested':False,'native_gmod_tested':False,'keys':{}}
for key in head.data.shape_keys.key_blocks:
 a=np.array([p.co[:] for p in key.data]);new=a+d
 for p,co in zip(key.data,new):p.co=co
 err=float(np.linalg.norm((new-a)[protected],axis=1).max());assert err==0
 assert np.max(abs((new-a)[z>=8.1]))==0
 assert np.max(abs((new-a)[old[:,1]<=-1.4]))==0
 report['keys'][key.name]={'protected_face_max_delta_cm':err,'upper_head_max_delta_cm':0.0}
for p,co in zip(head.data.vertices,q+d):p.co=co
head.data.update();att=head.data.attributes.get('V08_NeckWeight') or head.data.attributes.new(name='V08_NeckWeight',type='FLOAT',domain='POINT')
for p,w in zip(att.data,weight):p.value=w
report['moved_vertices']=int(np.sum(np.linalg.norm(d,axis=1)>1e-6));report['max_neck_displacement_cm']=float(np.linalg.norm(d,axis=1).max());report['sample_original_neck_rings']=[]
for zz in [-6,-3.75,-1.5,.75,3.,5.25]:
 ids=(abs(old[:,2]-zz)<.015)&(weight>.5)
 if ids.sum()>4:
  a=q[ids];b=(q+d)[ids];report['sample_original_neck_rings'].append({'source_z_cm':zz,'vertices':int(ids.sum()),'width_before_cm':float(np.ptp(a[:,0])),'width_after_cm':float(np.ptp(b[:,0])),'depth_before_cm':float(np.ptp(a[:,1])),'depth_after_cm':float(np.ptp(b[:,1])),'not_actor_measurement':True})
np.savez_compressed(P/'work/V08_NECK_DELTA.npz',delta=d,weight=weight,unchanged_upper_head=z>=8.1)
head['revision']='v08 neck proportions only; v07 upper head/hair preserved';head['neck_native_collar_fitted']=False
for im in bpy.data.images:
 if im.source=='FILE' and not im.packed_file:im.pack()
scene.frame_set(1);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(P/'delivery/Christoph_Waltz_Landa_HEAD_WIP_v08.blend'))
assert hashlib.sha256(S.read_bytes()).hexdigest()==source_hash
(P/'work/BUILD_VALIDATION.json').write_text(json.dumps(report,indent=2));print('V08_BUILT',json.dumps(report),flush=True)
