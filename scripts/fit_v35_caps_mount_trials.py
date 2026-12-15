"""Preview-first individual m07/m09 cap fitting and rear-loop seating.
No accepted source tree edits; do not move the accepted complete holster again.
"""
from pathlib import Path
import sys,json,hashlib,copy,collections
import numpy as np
R=Path('/home/user');B=Path('/var/tmp/gr42/release/v35');Q=Path('/var/tmp/gr43');W=Q/'trial_overlay';W.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd

def triangles(data):return np.array([[list(map(float,v[1:4])) for v in vs] for m,vs in data['triangles']])
def headtri(who):
 d=read_smd(B/('modelsrc/h/'+who+'/army/svc/head.smd'));return np.array([[list(map(float,v[1:4])) for v in vs] for m,vs in d['triangles'] if 'eye' not in m and 'mouth' not in m])
def section(t,z):
 pts=[]
 for a,b in [(0,1),(1,2),(2,0)]:
  p=t[:,a];q=t[:,b];ok=(p[:,2]-z)*(q[:,2]-z)<0;p=p[ok];q=q[ok];pts.extend((p+(q-p)*((z-p[:,2])/(q[:,2]-p[:,2]))[:,None]).tolist())
 pts=np.array(pts);assert len(pts)>5;return pts[:,:2].min(0),pts[:,:2].max(0)
reference=headtri('m04');top=reference[:,:,2].max();fits={};caps=[]
for who in ['m07','m09']:
 t=headtri(who);dz=t[:,:,2].max()-top;sc=[];tr=[];sections=[]
 for drop in [1.25,1.75,2.25,2.75]:
  lo,hi=section(reference,top-drop);a,b=section(t,top+dz-drop);s=(b-a)/(hi-lo);shift=(a+b)/2-s*(lo+hi)/2;sc.append(s);tr.append(shift);sections.append({'depth_below_skull_top':drop,'scale_xy':s.tolist(),'shift_xy':shift.tolist()})
 scale=np.r_[np.median(sc,axis=0),1.];shift=np.r_[np.median(tr,axis=0),dz]
 # Median skull bounds over-weight the rear scalp on m07. Keep the lower
 # front band clear of the actual forehead after the measured Z seating.
 if who=='m07':shift[1]-=.26
 assert np.all((scale>.85)&(scale<1.2));fits[who]={'scale_xyz':scale.tolist(),'translation_SU':shift.tolist(),'translation_mm':(shift*25.4).tolist(),'method':'Independent upper-skull cross-section fit to accepted m04 cap seating; original target head unchanged','sections':sections}
 for src in sorted((B/'modelsrc/h'/who).glob('*/svc/cap_*.smd')):
  d=read_smd(src);orig=copy.deepcopy(d);metal=np.array([list(map(float,v[1:4])) for m,vs in d['triangles'] if m.endswith('_cap_metal') for v in vs]);assert len(metal)>0;center=metal.mean(0);metalshift=center*scale+shift-center
  for mat,vs in d['triangles']:
   rigid=mat.endswith('_cap_metal')
   for v in vs:
    p=np.array(list(map(float,v[1:4])));n=np.array(list(map(float,v[4:7])));p=p+metalshift if rigid else p*scale+shift
    if not rigid:n=n/scale;n/=np.linalg.norm(n)
    v[1:7]=[f'{x:.9f}' for x in [*p,*n]]
  assert d['nodes']==orig['nodes'] and d['frames']==orig['frames'];a=triangles(orig);b=triangles(d);area=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);newarea=np.linalg.norm(np.cross(b[:,1]-b[:,0],b[:,2]-b[:,0]),axis=1);valid=area>1e-7;ratio=float((newarea[valid]/area[valid]).min());assert ratio>.8
  for (m,vs),(om,ovs) in zip(d['triangles'],orig['triangles']):
   assert m==om
   for v,ov in zip(vs,ovs):assert v[0]==ov[0] and v[7:]==ov[7:]
  out=W/src.relative_to(B);out.parent.mkdir(parents=True,exist_ok=True);write_smd(out,d);caps.append({'file':str(src.relative_to(B)),'head':who,'min_face_area_ratio':ratio,'badge_geometry_rigid_not_stretched':True,'skeleton_weights_material_UV_topology_preserved':True})
assert len(caps)==16
# The visibly stand-off frame consists of the two rear mounting loops, not a
# separately named handgun mesh. Seat their attachment ends onto holster body.
ref=read_smd(B/'modelsrc/h/m04/army/svc/holster.smd');rows=json.loads((Q/'components.json').read_text())['holster'];bodyfaces=rows[4]['face_ids'];loopfaces=set(rows[8]['face_ids']+rows[12]['face_ids']);body=triangles(ref)[bodyfaces];a=body[:,0];b=body[:,1];c=body[:,2]
def bodyx(y,z):
 aa=a[:,[1,2]];u=b[:,[1,2]]-aa;v=c[:,[1,2]]-aa;q=np.array([y,z])-aa;det=u[:,0]*v[:,1]-u[:,1]*v[:,0];inv=np.divide(1,det,out=np.zeros_like(det),where=abs(det)>1e-12);s=(q[:,0]*v[:,1]-q[:,1]*v[:,0])*inv;t=(u[:,0]*q[:,1]-u[:,1]*q[:,0])*inv;ok=(s>=-1e-7)&(t>=-1e-7)&(s+t<=1+1e-7)&(abs(det)>1e-12);xx=a[:,0]+s*(b[:,0]-a[:,0])+t*(c[:,0]-a[:,0]);assert ok.any(),(y,z);return float(xx[ok].max())
changes={};anchors=[]
for ti in loopfaces:
 for v in ref['triangles'][ti][1]:
  p=tuple(map(float,v[1:4]));x,y,z=p
  if p in changes:continue
  support=bodyx(y,z);gap=x-support;anchor=(z<39.4 or z>42.75) and gap<.30;newgap=.008 if anchor else .008+.30*(gap-.008);q=np.array([support+newgap,y,z]);changes[p]=q
  if anchor:anchors.append({'old':list(p),'new':q.tolist(),'old_horizontal_gap_SU':gap,'new_horizontal_gap_SU':newgap})
assert len(anchors)>=8 and max(x['new_horizontal_gap_SU'] for x in anchors)<.01
holsters=[]
for src in sorted((B/'modelsrc/h').glob('*/*/svc/holster.smd')):
 d=read_smd(src);orig=copy.deepcopy(d);assert np.max(abs(triangles(d)-triangles(ref)))<1e-8
 # Recompute only selected loop normals, preserving original hard/smooth splits.
 normals=collections.defaultdict(lambda:np.zeros(3))
 for ti in loopfaces:
  vs=d['triangles'][ti][1];oldp=np.array([list(map(float,v[1:4])) for v in vs]);newp=np.array([changes[tuple(map(float,v[1:4]))] for v in vs]);n=np.cross(newp[1]-newp[0],newp[2]-newp[0]);oldn=np.mean([list(map(float,v[4:7])) for v in vs],axis=0)
  if n@oldn<0:n=-n
  for v in vs:normals[(tuple(map(float,v[1:4])),tuple(v[4:7]))]+=n
 for ti in loopfaces:
  for v in d['triangles'][ti][1]:
   key=(tuple(map(float,v[1:4])),tuple(v[4:7]));n=normals[key];assert np.linalg.norm(n)>1e-10;n=n/np.linalg.norm(n);v[1:7]=[f'{x:.9f}' for x in [*changes[key[0]],*n]]
 for ti,((m,vs),(om,ovs)) in enumerate(zip(d['triangles'],orig['triangles'])):
  assert m==om
  if ti not in loopfaces:assert vs==ovs
  for v,ov in zip(vs,ovs):assert v[0]==ov[0] and v[7:]==ov[7:]
 ar=triangles(orig);nr=triangles(d);aa=np.linalg.norm(np.cross(ar[:,1]-ar[:,0],ar[:,2]-ar[:,0]),axis=1);nn=np.linalg.norm(np.cross(nr[:,1]-nr[:,0],nr[:,2]-nr[:,0]),axis=1);valid=aa>1e-7;ratio=float((nn[valid]/aa[valid]).min());assert ratio>.05
 out=W/src.relative_to(B);out.parent.mkdir(parents=True,exist_ok=True);write_smd(out,d);holsters.append({'file':str(src.relative_to(B)),'changed_faces':len(loopfaces),'holster_body_flap_pistol_envelope_other_components_exact':True,'whole_assembly_translation':[0,0,0],'min_face_area_ratio':ratio})
assert len(holsters)==12
report={'status':'ISOLATED_TRIALS_PENDING_VISUAL_APPROVAL','cap_fits':fits,'cap_files':caps,'mounting_loop_anchor_checks':anchors,'loop_files':holsters,'interpretation':'Stand-off part on screenshot matches two rear mounting-loop components 8 and 12. No separately named/exposed handgun mesh is identified; do not claim a hidden pistol has been independently fitted. Main closed holster body/flap remain fixed.','all_m04_caps_unchanged':True,'accepted_holster_whole_position_unchanged':True,'accepted_full_archive_not_replaced':True,'QC_changes_separate_staging_task':True,'native_compiler_executed':False,'game_executed':False};(Q/'CAP_MOUNT_TRIAL_REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print('CAP_MOUNT_TRIALS_READY',len(caps),len(holsters),len(anchors),flush=True)
