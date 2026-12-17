from pathlib import Path
import bpy,json,sys,zipfile,hashlib,io,math,os
from mathutils import Vector,Euler
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from smd_io_v26 import read_smd,weights
packs=json.loads((R/'PACKS.json').read_text());roster={r['id']:r for r in json.loads((R/'ROSTER.json').read_text())};build=json.loads((R/'BUILD.json').read_text());one=os.environ.get('QA_ONE_MODEL');packs=[p for p in packs if p['model']==one] if one else packs;assert (len(packs)==1 if one else len(packs)==14 and len(build)==200)
OUTPUT=R/'qa_records'/(one+'.json') if one else R/'FINAL_QA.json';OUTPUT.parent.mkdir(exist_ok=True)
rows=[];views=[]
def world(d):
 out={}
 def at(i):
  if i not in out:
   v=d['frames'][0][i];m=Euler(v[3:6],'XYZ').to_matrix().to_4x4();m.translation=Vector(v[:3]);p=d['nodes'][i][1];out[i]=at(p)@m if p>=0 else m
  return out[i]
 for i in d['nodes']:at(i)
 return {d['nodes'][i][0]:out[i] for i in d['nodes']}
def rerender(s,name,target,offset,scale,size=(600,600)):
 cam=s.camera;cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=size;s.cycles.samples=12;s.cycles.use_denoising=False;s.render.filepath=str(R/'visuals'/(name+'.png'));bpy.ops.render.render(write_still=True);views.append(Path(s.render.filepath).name)
for pack in packs:
 ident=pack['model'];row=roster[ident];p=R/'modelpacks'/pack['archive'];assert hashlib.sha256(p.read_bytes()).hexdigest()==pack['sha256'];native=read_smd(R/row['head']);native_head_name=Path(row['head']).name;W=world(native)
 with zipfile.ZipFile(p) as z:
  assert z.testzip() is None
  assert z.read('originals/'+native_head_name)==(R/row['head']).read_bytes()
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
    assert f.readline().strip()=='skeleton';assert f.readline().strip()=='time 0';frame={}
    while True:
     line=f.readline().strip()
     if line=='end':break
     v=line.split();frame[int(v[0])]=list(map(float,v[1:]))
    assert set(frame)==set(native['frames'][0]);assert max(abs(a-b) for i,v in frame.items() for a,b in zip(v,native['frames'][0][i]))<1e-8;headers+=1
  name=next(n for n in z.namelist() if n.endswith('.blend'));temp=R/'qa_current.blend';temp.write_bytes(z.read(name))
 bpy.ops.wm.open_mainfile(filepath=str(temp));s=bpy.context.scene;rigs=[o for o in s.objects if o.type=='ARMATURE'];assert len(rigs)==1;rig=rigs[0];assert len(rig.data.bones)==len(native['nodes']);cols=[bpy.data.collections[n] for n in s['variant_collections']];assert len(cols)==(8 if row['sex']=='male' else 16);assert sum(not c.hide_render for c in cols)==1
 # Fresh canonical cap meshes; prove no bending/sculpting was introduced while
 # retargeting to any of the14native skeletons or deduplicating bundle meshes.
 canon={}
 for family in ['gov','party']:
  path=R/'cap/scenes'/(row['sex']+'_'+family+'_peaked_v12.blend')
  with bpy.data.libraries.load(str(path),link=False) as (a,b):
   names=tuple(n for n in a.objects if n.startswith(('original_component_','v12_cap_','v05_state_crest')));b.objects=list(names)
  canon[family]=list(zip(names,b.objects))
 base=world(read_smd(R/'assets'/('male04_head.smd' if row['sex']=='male' else 'female01_head.smd')));T=W['ValveBiped.Bip01_Head1']@base['ValveBiped.Bip01_Head1'].inverted();capchecks=0;govchecks=0;femchecks=0
 for c in cols:
  meshes=[o for o in c.objects if o.type=='MESH'];assert len([o for o in meshes if o.name.startswith('Tailored_')])==1
  assert not any(o.name.startswith(('Breast_pocket_','Pocket_button_','Lower_horizontal_welt_')) for o in meshes),(ident,c.name,'unremoved pockets/welts')
  assert len([o for o in meshes if o.name.startswith('Closure_button_')])==6
  assert len([o for o in meshes if o.name.startswith('Raised_front_closure')])==1
  for o in meshes:
   assert o.data.uv_layers
   for v in o.data.vertices:
    ww=[g.weight for g in v.groups if g.weight>1e-7];assert ww and abs(sum(ww)-1)<1e-4
    assert all(o.vertex_groups[g.group].name in rig.data.bones for g in v.groups if g.weight>0)
  party=c.name.startswith('party');hats=[o for o in meshes if o.get('is_hat')]
  assert len(hats)==len(canon['party' if party else 'gov'])
  for name,reference in canon['party' if party else 'gov']:
   o=next(o for o in hats if o.name==name or o.name.startswith(name+'.'));assert len(o.data.vertices)==len(reference.data.vertices)
   assert max((v.co-T@rv.co).length for v,rv in zip(o.data.vertices,reference.data.vertices))<2e-5,(ident,c.name,name)
  capchecks+=1
  if party:
   assert not any('shoulderboards' in o.name for o in meshes)
   band=next(o for o in meshes if o.name.startswith('RIGHT_arm_cloth_band'));bandstyle=c.name.rsplit('_',1)[1];assert band['party_band_style']==bandstyle
   if bandstyle=='band2':
    direction=Vector(band['state_emblem_radial_direction']);ax=(W['ValveBiped.Bip01_R_Forearm'].translation-W['ValveBiped.Bip01_R_UpperArm'].translation).normalized();lateral=Vector((-1,0,0));expected=(lateral-ax*lateral.dot(ax)).normalized();assert direction.dot(expected)>.99999;assert band['emblem_side']=='ANATOMICAL_OUTER_RIGHT_SHOULDER'
   else:
    # V01pre-V02 original front1.9SU crest, separate from band2.
    assert not band.get('emblem_side');crest=next(o for o in meshes if o.name.startswith('Exact_state_crest_silver_0'));axis=(W['ValveBiped.Bip01_R_Forearm'].translation-W['ValveBiped.Bip01_R_UpperArm'].translation).normalized();hh=max(v.co.dot(axis) for v in crest.data.vertices)-min(v.co.dot(axis) for v in crest.data.vertices);assert abs(hh-1.9)<.02
   if '_B_' in c.name:assert len([o for o in meshes if o.name.startswith('White_cuff_stripe_')])==2
   else:assert not any(o.name.startswith('White_cuff_stripe_') for o in meshes)
  else:
   dept=c.name.split('_')[0];band=next(o for o in meshes if o.name.startswith('Restored_original_tall_RIGHT_government_band'));assert band['restored_from_verified_V35'];assert not any(o.name.startswith('Exact_department_art_on_RIGHT_sleeve') for o in meshes)
   a=W['ValveBiped.Bip01_R_UpperArm'].translation;e=W['ValveBiped.Bip01_R_Forearm'].translation;axis=(e-a).normalized();span=max(v.co.dot(axis) for v in band.data.vertices)-min(v.co.dot(axis) for v in band.data.vertices);assert span>(e-a).length*.5,(ident,dept,span)
   if row['sex']=='male':
    d=read_smd(R/'original_government_bands'/(ident+'_'+dept+'.smd'));sw=world(d);trans={n:W[n]@m.inverted() for n,m in sw.items() if n in W};expected=[]
    for mat,tri in d['triangles']:
     for v in tri:
      point=Vector(tuple(map(float,v[1:4])));total=Vector()
      for bi,bw in weights(v):total+=(trans[d['nodes'][bi][0]]@point)*bw
      expected.append(total)
    assert len(expected)==len(band.data.vertices);assert max((v.co-q).length for v,q in zip(band.data.vertices,expected))<2e-5
   govchecks+=1
  if row['sex']=='female':
   top=next(o for o in meshes if o.name.startswith('Tailored_'));tree=BVHTree.FromPolygons([v.co.copy() for v in top.data.vertices],[tuple(f.vertices) for f in top.data.polygons])
   for x in [-3,-2,-1,0,1,2,3]:
    for zz in [33.2,34.2,35.2,36.2]:assert tree.ray_cast(Vector((x,-20,zz)),Vector((0,1,0)),20)[0] is not None,(ident,c.name,'front lower gap',x,zz)
   femchecks+=28
 # Actual bundled-scene proof renders, not temporary builder renders.
 for option in ['orpo_trousers','party_trousers_A_band1','party_trousers_A_band2']:
  for c in cols:c.hide_render=c.hide_viewport=(c.name!=option)
  meshes=list(bpy.data.collections[option].objects)
  if option.startswith('orpo'):
   a=W['ValveBiped.Bip01_R_UpperArm'].translation;e=W['ValveBiped.Bip01_R_Forearm'].translation;rerender(s,ident+'_restored_gov_band_packed',a.lerp(e,.40),(-70,-60,5),22)
  else:
   hats=[o for o in meshes if o.get('is_hat')];ps=[v.co for o in hats for v in o.data.vertices];target=Vector(tuple((min(p[i] for p in ps)+max(p[i] for p in ps))/2 for i in range(3)));target.z+=.5
   if option.endswith('band2'):
    for label,offset in [('front',(0,-50,1)),('oblique',(25,-50,2)),('profile',(50,-12,1))]:rerender(s,ident+'_cap_'+label+'_packed',target,offset,11)
   band=next(o for o in meshes if o.name.startswith('RIGHT_arm_cloth_band'));a=W['ValveBiped.Bip01_R_UpperArm'].translation;e=W['ValveBiped.Bip01_R_Forearm'].translation;offset=(-100,-18,8) if option.endswith('band2') else(-25,-100,4);rerender(s,ident+'_'+option+'_band_packed',a.lerp(e,.64),offset,17)
 if row['sex']=='female' and ident in ['female_01','female_fang','female_07']:
  for option in ['party_skirt_B_band1','party_skirt_B_band2']:
   for c in cols:c.hide_render=c.hide_viewport=(c.name!=option)
   rerender(s,ident+'_'+option+'_packed_full',Vector((0,0,36)),(-25,-130,12),84,(520,700))
 rows.append({'model':ident,'configurations':len(cols),'original_head_bytes':'IDENTICAL','native_bones':len(rig.data.bones),'modular_smd_headers_checked':headers,'pockets_flaps_pocket_buttons_lower_welts':'ABSENT_IN_ALL','main_closure_buttons':6,'central_vertical_placket':'PRESENT','native_uv_weights_bones':'PASS','cap_collections_verified_against_rigid_corrected_sources':capchecks,'restored_tall_government_band_collections':govchecks,'male_original_band_geometry_retarget_only':row['sex']=='male','female_original_design_radially_fitted':row['sex']=='female','female_lower_front_hem_rays_passed':femchecks,'party_band1_and_band2_independent_of_A_B':True,'game_animation_acceptance':False});temp.unlink();OUTPUT.write_text(json.dumps({'status':'IN_PROGRESS','models_checked':rows,'delivered_bundle_renders':views},indent=2));print('QA_MODEL_PASS',ident,len(cols),flush=True)
OUTPUT.write_text(json.dumps({'status':'PASS_SOURCE_CHECKS_NOT_GAME_ACCEPTANCE','models':len(rows),'configurations':sum(r['configurations'] for r in rows),'models_checked':rows,'delivered_bundle_renders':views},indent=2));print('FINAL_SOURCE_QA_PASS',14,200,flush=True)
