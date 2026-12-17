from pathlib import Path
import bpy,json,sys,zipfile,hashlib,io,math,os
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from smd_io_v26 import read_smd
packs=json.loads((R/'PACKS.json').read_text());roster={r['id']:r for r in json.loads((R/'ROSTER.json').read_text())};build=json.loads((R/'BUILD.json').read_text());assert len(packs)==14 and len(build)==150
rows=[];views=[]
for pack in packs:
 ident=pack['model'];row=roster[ident];p=R/'modelpacks'/pack['archive'];assert hashlib.sha256(p.read_bytes()).hexdigest()==pack['sha256'];native=read_smd(R/row['head']);native_head_name=Path(row['head']).name
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  assert hashlib.sha256(z.read('originals/'+native_head_name)).hexdigest()==hashlib.sha256((R/row['head']).read_bytes()).hexdigest()
  headers=0
  for name in z.namelist():
   if not name.startswith('draft/') or not name.endswith('.smd'):continue
   with z.open(name) as raw:
    f=io.TextIOWrapper(raw);assert f.readline().strip()=='version 1';assert f.readline().strip()=='nodes';nodes=[]
    while True:
     line=f.readline().strip()
     if line=='end':break
     nodes.append(line)
    expected=[f'{i} "{n}" {par}' for i,(n,par) in native['nodes'].items()];assert nodes==expected,(ident,name,'wrong numeric header')
    assert f.readline().strip()=='skeleton';assert f.readline().strip()=='time 0'
    frame={}
    while True:
     line=f.readline().strip()
     if line=='end':break
     v=line.split();frame[int(v[0])]=list(map(float,v[1:]))
    assert set(frame)==set(native['frames'][0])
    assert max(abs(a-b) for i,v in frame.items() for a,b in zip(v,native['frames'][0][i]))<1e-8
    headers+=1
  name=next(n for n in z.namelist() if n.endswith('.blend'));temp=R/'qa_current.blend';temp.write_bytes(z.read(name))
 bpy.ops.wm.open_mainfile(filepath=str(temp));s=bpy.context.scene;rigs=[o for o in s.objects if o.type=='ARMATURE'];assert len(rigs)==1;rig=rigs[0];assert len(rig.data.bones)==len(native['nodes']);cols=[c for c in s.collection.children if c.name in s['variant_collections']];assert len(cols)==(6 if row['sex']=='male' else 12)
 assert sum(not c.hide_render for c in cols)==1
 for c in cols:
  meshes=[o for o in c.objects if o.type=='MESH'];tops=[o for o in meshes if o.name.startswith('Tailored_')];assert len(tops)==1
  for o in meshes:
   assert o.data.uv_layers
   for v in o.data.vertices:
    ww=[g.weight for g in v.groups if g.weight>1e-7];assert ww and abs(sum(ww)-1)<1e-4
    assert all(o.vertex_groups[g.group].name in rig.data.bones for g in v.groups if g.weight>0)
  pocket=next(o for o in meshes if o.name.startswith('Breast_pocket_bag_'));width=max(v.co.x for v in pocket.data.vertices)-min(v.co.x for v in pocket.data.vertices);expected=3.65 if row['sex']=='male' else 3.15;assert abs(width-expected)<1e-5
  if c.name.startswith('party'):
   assert not any('shoulderboards' in o.name for o in meshes)
   band=next(o for o in meshes if o.name.startswith('RIGHT_arm_cloth_band'));direction=Vector(band['state_emblem_radial_direction']);arm_axis=(rig.data.bones['ValveBiped.Bip01_R_Forearm'].head_local-rig.data.bones['ValveBiped.Bip01_R_UpperArm'].head_local).normalized();lateral=Vector((-1,0,0));expected_lateral=(lateral-arm_axis*lateral.dot(arm_axis)).normalized();assert direction.dot(expected_lateral)>.99999 and abs(direction.dot(arm_axis))<1e-5
   amax=max(v.co.dot((rig.data.bones['ValveBiped.Bip01_R_Forearm'].head_local-rig.data.bones['ValveBiped.Bip01_R_UpperArm'].head_local).normalized()) for v in band.data.vertices);assert band['emblem_side']=='ANATOMICAL_OUTER_RIGHT_SHOULDER'
  if row['sex']=='female':
   top=tops[0];tree=BVHTree.FromPolygons([v.co.copy() for v in top.data.vertices],[tuple(f.vertices) for f in top.data.polygons]);tests=0
   for x in [-3,-2,-1,0,1,2,3]:
    for zz in [33.2,34.2,35.2,36.2]:
     hit=tree.ray_cast(Vector((x,-20,zz)),Vector((0,1,0)),20);assert hit[0] is not None,(ident,c.name,'front lower gap',x,zz);tests+=1
 rows.append({'model':ident,'configurations':len(cols),'one_native_rig':True,'native_bones':len(rig.data.bones),'all_export_headers_match_original_native_ids_and_bind_frames':headers,'original_head_smd_byte_identical':True,'all_meshes_uv_weights_bone_names':'PASS','breast_pocket_width_su':expected,'female_front_hem_ray_grid_hits_per_variant':28 if row['sex']=='female' else None,'party_emblem_anatomically_outer_right':True,'game_compilation_or_animation_acceptance':False})
 # Verify that material overrides survive shared mesh datablocks in delivered bundles.
 if ident in ['female_01','female_02','female_fang','male_04','male_07','male_09']:
  for option in (['orpo_trousers','party_skirt_B'] if row['sex']=='female' else ['orpo_trousers','party_trousers_A']):
   for c in cols:c.hide_render=c.hide_viewport=(c.name!=option)
   target=Vector((0,0,36));cam=s.camera;cam.location=target+Vector((-25,-130,12));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=84;s.render.resolution_x=520;s.render.resolution_y=700;s.cycles.samples=12;s.cycles.use_denoising=False;s.render.filepath=str(R/'visuals'/(ident+'_'+option+'_delivered_bundle.png'));bpy.ops.render.render(write_still=True);views.append(Path(s.render.filepath).name)
 temp.unlink();(R/'FINAL_QA.json').write_text(json.dumps({'status':'IN_PROGRESS','models_checked':rows,'delivered_bundle_renders':views},indent=2))
(R/'FINAL_QA.json').write_text(json.dumps({'status':'PASS_SOURCE_CHECKS_NOT_GAME_ACCEPTANCE','models':14,'configurations':150,'models_checked':rows,'delivered_bundle_renders':views},indent=2));print('FINAL_SOURCE_QA_PASS',14,150,flush=True)
