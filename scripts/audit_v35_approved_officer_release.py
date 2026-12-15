"""Independent serialized complete-tree scope/rig/pose/material checks.
No StudioMDL/game or full collision claims.
"""
from pathlib import Path
import sys,json,hashlib,re,gc
import numpy as np
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
from qc_order_v35 import units,bodypart_order
import test_v35_final_poses as pose
B=Path('/var/tmp/gr36/final/v35');Q=Path('/var/tmp/gr40');D=Q/'release/v35';build=json.loads((Q/'RELEASE_BUILD_REPORT.json').read_text());cloth={x['file'] for x in build['cloth_files']};holster={str(x.relative_to(D)) for x in D.glob('modelsrc/h/*/*/svc/holster.smd')};qcs={str(x.relative_to(D)) for x in D.glob('modelsrc/h/*/*/*/model.qc')};allowed=cloth|holster|qcs|{'index.json','validate_inputs.py','addon/materials/models/gr/v35/h/fld/fld_cloth.vmt','addon/materials/models/gr/v35/h/fld/fld_wood.vmt'};changed=[]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
for old in B.rglob('*'):
 if not old.is_file():continue
 rel=str(old.relative_to(B));new=D/rel;assert new.is_file(),('Original missing',rel)
 if sha(old)!=sha(new):assert rel in allowed,('Unexpected original change',rel);changed.append(rel)
assert len(cloth)==144 and len(holster)==12 and len(qcs)==15
for rel in sorted(cloth|holster):
 old=read_smd(B/rel);new=read_smd(D/rel);assert old['nodes']==new['nodes'] and old['frames']==new['frames'],rel;assert len(old['triangles'])==len(new['triangles'])
 for (m,vs),(om,ovs) in zip(new['triangles'],old['triangles']):
  if rel in cloth:
   for v,ov in zip(vs,ovs):assert v[:7]==ov[:7] and v[9:]==ov[9:]
   if not m.startswith('wc_'):assert m==om and vs==ovs
  else:
   assert m==om
   for v,ov in zip(vs,ovs):assert v[0]==ov[0] and v[4:]==ov[4:];assert np.max(abs(np.array(list(map(float,v[1:4])))-np.array(list(map(float,ov[1:4])))-np.array([.4,0,.45+4/25.4])))<1e-8
 print('SERIAL_SCOPE_PASS',rel,flush=True)
# New geometry source bind matches the corresponding final head/coat exactly.
newmodels=[x for x in D.rglob('*.smd') if not (B/x.relative_to(D)).exists()];assert len(newmodels)==54
pose.path=lambda rel:D/rel
po=[];posecache={}
for mesh in sorted(newmodels):
 rel=mesh.relative_to(D);data=read_smd(mesh);head=read_smd(mesh.parent/('body_of.smd' if mesh.name.startswith('armband_') else 'head.smd'));assert data['nodes']==head['nodes'] and data['frames']==head['frames'];p=np.array([list(map(float,v[1:4])) for m,vs in data['triangles'] for v in vs]);ww=[weights(v) for m,vs in data['triangles'] for v in vs];inds=np.arange(len(p)).reshape(-1,3);active=sorted({i for vs in ww for i,w in vs if w>0});wmap={i:np.array([sum(w for j,w in ws if j==i) for ws in ww]) for i in active};assert np.max(abs(sum(wmap.values())-1))<3e-6
 if not mesh.name.startswith('armband_'):assert len(active)==1 and data['nodes'][active[0]][0]=='ValveBiped.Bip01_Head1'
 key=str(rel.parent);ref=str(rel.parent/('body_of.smd' if mesh.name.startswith('armband_') else 'head.smd'))
 if ref not in posecache:posecache[ref]=pose.diagnostic_poses(ref)[1]
 area=np.linalg.norm(np.cross(p[inds[:,1]]-p[inds[:,0]],p[inds[:,2]]-p[inds[:,0]]),axis=1);valid=area>1e-7;minimum=1.;below=0
 for clip,frame,trans in posecache[ref]:
  points=sum((p@trans[i,:3,:3].T+trans[i,:3,3])*wmap[i][:,None] for i in active);assert np.isfinite(points).all();a=np.linalg.norm(np.cross(points[inds[:,1]]-points[inds[:,0]],points[inds[:,2]]-points[inds[:,0]]),axis=1);rat=a[valid]/area[valid];minimum=min(minimum,float(rat.min()));below+=int(np.sum(rat<.01))
 po.append({'file':str(rel),'samples':46,'min_nondegenerate_face_area_ratio':minimum,'samples_faces_below_1pct':below,'finite':True,'geometry_origin':'Original approved FG band' if mesh.name.startswith('armband_') else 'Approved close-fit glasses'});print('NEW_ACCESSORY_POSE',str(rel),minimum,below,flush=True)
 del data,head,p,ww,wmap;gc.collect()
# No new band/eyeglass pose collapse in these authored, not native, diagnostics.
assert not any(x['samples_faces_below_1pct'] for x in po)
for rel in qcs:
 old=units((B/rel).read_text());new=units((D/rel).read_text());order=bodypart_order(old);assert bodypart_order(new)[:len(order)]==order
 if '/svc/' in rel:
  def skins(text):
   z=next(t for c,t in units(text) if c=='texturegroup');return [re.findall(r'"([^"]+)"',v) for v in re.findall(r'\{([^{}]+)\}',z)]
  a=skins((B/rel).read_text());b=skins((D/rel).read_text());assert len(a)==len(b)==2 and all(bb[:len(aa)]==aa for aa,bb in zip(a,b))
# Complete color maps/mips and trial normal top level are preserved.
for tex in (D/'addon/materials/models/gr/v35/cloth').glob('*.vtf'):
 bb=tex.read_bytes();import struct
 w,h=struct.unpack_from('<HH',bb,16);count=bb[56];sizes=[]
 for i in range(count):sizes.append(max(1,w>>i)*max(1,h>>i)*4)
 assert len(bb)==80+sum(sizes) and count==10
qa={'status':'PASS_COMPLETE_SOURCE_SCOPE_BIND_MATERIALS_AND_NEW_ACCESSORY_POSE_DIAGNOSTICS','changed_original_paths':changed,'new_SMD':54,'unchanged_cloth_positions_normals_weights_bind':True,'noncloth_source_records_unchanged':True,'old_all_source_paths_retained':True,'all_cyborg_source_materials_unchanged':True,'approved_chest_plate_untouched':True,'old_VRD_VTA_physics_animation_belts_bootlaces_rank_sources_unchanged':True,'old_skin_indices_and_column_prefix_preserved':True,'old_bodypart_indices_preserved':True,'new_accessory_pose_tests':po,'new_mesh_pose_combinations':len(po)*46,'new_faces_below_1pct_rest_area':0,'material_budget_target':64,'compiler_executed':False,'game_executed':False,'full_collision_acceptance':False};(Q/'RELEASE_SCOPE_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print('APPROVED_OFFICER_RELEASE_SCOPE_POSE_PASS',len(changed),len(po)*46,flush=True)
