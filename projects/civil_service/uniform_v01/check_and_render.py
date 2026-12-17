from pathlib import Path
import bpy,json,hashlib,math
from mathutils import Vector
R=Path(__file__).resolve().parent
rows=[]
for p in sorted((R/'scenes').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(p));rig=next(o for o in bpy.context.scene.objects if o.type=='ARMATURE');meshes=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('export_model')];bad=[]
 for o in meshes:
  if not o.data.uv_layers:bad.append(o.name+':no_uv')
  for v in o.data.vertices:
   for g in v.groups:
    if g.weight>0 and o.vertex_groups[g.group].name not in rig.data.bones:bad.append(o.name+':bad_bone')
 party='_party_' in p.stem
 if party and any('shoulderboard' in o.name for o in meshes):bad.append('party_epaulettes')
 assert not bad,(p.stem,bad)
 rows.append({'id':p.stem,'bone_count':len(rig.data.bones),'uv_present_all_meshes':True,'weights_reference_existing_named_bones':True,'party_no_epaulettes':party,'sha256_blend':hashlib.sha256(p.read_bytes()).hexdigest()})
 if p.stem in ['male_party_trousers_A','female_party_skirt_A','female_party_trousers_B','male_fg_trousers','female_orpo_trousers','female_gestapo_trousers','male_komitet_trousers','male_army_trousers']:
  scene=bpy.context.scene;cam=scene.camera;cam.data.ortho_scale=84;target=Vector((0,0,36));cam.location=target+Vector((40,130,12));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();scene.cycles.samples=16;scene.render.filepath=str(R/'visuals'/(p.stem+'_back.png'));bpy.ops.render.render(write_still=True)
(R/'SOURCE_QA.json').write_text(json.dumps(rows,indent=2));print('SOURCE_QA_COMPLETE',len(rows),flush=True)
