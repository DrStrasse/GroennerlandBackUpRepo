import bpy,json,hashlib,struct
from pathlib import Path
from mathutils import Vector
Q=Path('/var/tmp/gr_rail_v07_4');R=Q/'gr_railway_sources_v07_4';f=json.loads((R/'metadata/DOOR_FOUNDATION_V07_4.json').read_text());loco=[a for a in f['assets'] if 'locomotive' in a['kind']];omit={n for a in loco for l in a['leaves'] for n in l['objects']}
def hashes(file):
 bpy.ops.wm.open_mainfile(filepath=str(file));result={}
 for a in loco:
  c=bpy.data.collections[a['collection']]
  for o in c.objects:
   if o.type!='MESH' or o.name in omit:continue
   h=hashlib.sha256()
   for v in o.data.vertices:h.update(struct.pack('<3f',*v.co))
   for p in o.data.polygons:h.update(struct.pack('<'+str(len(p.vertices))+'I',*p.vertices));h.update(struct.pack('<I',p.material_index))
   for row in o.matrix_world:h.update(struct.pack('<4f',*row))
   h.update(str([m.name if m else None for m in o.data.materials]).encode());result[o.name]=h.hexdigest()
 return result
before=hashes(Q/'gr_railway_sources_v07_3/native_scene/railway_compile_v07_3.blend');after=hashes(R/'native_scene/railway_compile_v07_4.blend');assert before==after,'Non-door locomotive geometry changed'
for a in f['assets']:
 c=bpy.data.collections[a['collection']]
 if c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
 c.hide_viewport=False
 for o in c.objects:o.hide_viewport=False
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();tests=[]
def vertex(o):
 e=o.evaluated_get(dg);m=e.to_mesh();p=o.matrix_world@m.vertices[0].co;e.to_mesh_clear();return p
for a in f['assets']:
 c=bpy.data.collections[a['collection']];arm=next(o for o in c.objects if o.type=='ARMATURE')
 for l in a['leaves']:
  ob=bpy.data.objects[l['collision_panel']];bone=arm.pose.bones[l['key']];v0=vertex(ob);bone.location.x=.1;bpy.context.view_layer.update();v1=vertex(ob);bone.location.x=0;bpy.context.view_layer.update();d=v1-v0;assert (d-Vector((.1,0,0))).length<1e-4,(l['key'],list(d));tests.append({'asset':a['kind'],'bone':l['key'],'source_pose_translation_test_m':list(d),'status':'PASS'})
(R/'metadata/NATIVE_AUTHORING_RIG_QA_V07_4.json').write_text(json.dumps({'status':'PASS','unchanged_non_door_locomotive_mesh_objects':len(before),'exact_emblem_and_controls_included_in_regression':True,'rig_pose_tests':tests,'native_studiomdl_executed':False,'game_executed':False},indent=2));print('NATIVE_AUTHORING_RIG_PASS',len(tests),'UNCHANGED_LOCO_MESHES',len(before),flush=True)
