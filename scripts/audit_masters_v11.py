import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
R=Path('/home/user');O=R/'design/v11'
def rigsig(o):
 return [(b.name,b.parent.name if b.parent else None,[round(v,7) for row in b.matrix_local for v in row]) for b in o.data.bones]
def head(o):
 keys=o.data.shape_keys
 return {'vertices':hashlib.sha256(str([tuple(v.co) for v in o.data.vertices]).encode()).hexdigest(),'shape_keys':[(k.name,hashlib.sha256(str([tuple(v.co) for v in k.data]).encode()).hexdigest()) for k in keys.key_blocks] if keys else []}
refs={}
for role in ['office','parade']:
 bpy.ops.wm.open_mainfile(filepath=str(R/f'design/v10/human_{role}.blend'));refs[role]=(rigsig(bpy.data.objects['male_04_rig']),head(bpy.data.objects['04_male_04']))
results=[]
for family in ['fg','orpo','army','sec']:
 for role in ['office','parade']:
  tag=f'{family}_{role}';p=O/(tag+'.blend');bpy.ops.wm.open_mainfile(filepath=str(p));rig=bpy.data.objects['male_04_rig'];hs=head(bpy.data.objects['04_male_04']);r={'variant':tag,'bones':len(rig.data.bones),'v10_bind_pose_and_hierarchy_unchanged':rigsig(rig)==refs[role][0],'v10_head_vertices_and_all_shape_keys_unchanged':hs==refs[role][1],'head_shape_keys':len(hs['shape_keys']),'no_old_throat_cords':not any(o.name.startswith('V05_collar_edge') for o in bpy.data.objects),'rank_objects':len([o for o in bpy.data.objects if o.name.startswith('V10_RANK_')]),'not_runtime_acceptance':True}
  cam=bpy.context.scene.camera;cam.data.type='ORTHO';cam.location=(75,-230,92);cam.rotation_euler=(Vector((0,0,37))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=86;s=bpy.context.scene;s.render.resolution_x=850;s.render.resolution_y=1150;s.render.resolution_percentage=100
  for o in bpy.data.objects:
   if o.type=='ARMATURE':o.hide_set(True)
  bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(p),compress=True)
  r['pass']=r['v10_bind_pose_and_hierarchy_unchanged'] and r['v10_head_vertices_and_all_shape_keys_unchanged'] and r['no_old_throat_cords'] and r['rank_objects']==136
  results.append(r);print('V11_MASTER_AUDIT',tag,r['pass'],flush=True)
(O/'MASTER_VERIFICATION.json').write_text(json.dumps(results,indent=2));assert all(r['pass'] for r in results);print('V11_MASTERS_VERIFIED',flush=True)
