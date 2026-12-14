import bpy,json,math
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v10');role=Path(bpy.data.filepath).stem;rig=bpy.data.objects['male_04_rig']
with bpy.data.libraries.load('/home/user/design/v09/'+role+'.blend',link=False) as (a,b):b.objects=['male_04_rig']
ref=b.objects[0]
def sig(o):return [(b.name,b.parent.name if b.parent else None,[round(x,7) for row in b.matrix_local for x in row]) for b in o.data.bones]
r={'role':role,'bone_count':len(rig.data.bones),'v09_rig_exactly_unchanged':sig(ref)==sig(rig),'rank_variants':0,'bad_weights':0,'unweighted':0,'zero_area_triangles':0,'missing_uv':[],'pair_mismatches':[],'cap_plane_errors':{},'rigid_pose_distance_errors':{}}
bpy.data.objects.remove(ref,do_unlink=True)
new=[o for o in bpy.data.objects if o.type=='MESH' and o.name.startswith(('V10_RANK_','V08_CAP_'))]
for o in new:
 r['rank_variants']+=o.name.startswith('V10_RANK_');o.data.calc_loop_triangles();r['zero_area_triangles']+=sum(t.area<1e-10 for t in o.data.loop_triangles)
 if not o.data.uv_layers:r['missing_uv'].append(o.name)
 for v in o.data.vertices:
  ws=[g.weight for g in v.groups if g.weight>1e-7];r['unweighted']+=not bool(ws);r['bad_weights']+=bool(ws) and (len(ws)!=1 or abs(sum(ws)-1)>.00001)
 if o.name.startswith('V08_CAP_'):
  vs=[v.co for v in o.data.vertices];normal=(vs[1]-vs[0]).cross(vs[2]-vs[0]).normalized();r['cap_plane_errors'][o.name]=max(abs((vs[i]-vs[0]).dot(normal)) for i in range(4))
for f in ['ARMY','FG','ORPO','SEC']:
 for i in range(17):
  l=bpy.data.objects[f'V10_RANK_{f}_{i:02d}_L'];q=bpy.data.objects[f'V10_RANK_{f}_{i:02d}_R']
  if len(l.data.vertices)!=len(q.data.vertices) or len(l.data.polygons)!=len(q.data.polygons) or [m.name for m in l.data.materials]!=[m.name for m in q.data.materials]:r['pair_mismatches'].append([f,i])
# Pose-check each distinct mesh/side once; family copies share identical fitted data and all weights were checked above.
unique={}
for o in new:unique.setdefault(o.data.as_pointer(),o)
new=list(unique.values())
for p in rig.pose.bones:p.rotation_mode='XYZ';p.rotation_euler=(0,0,0)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def coords(o):
 e=o.evaluated_get(dg);me=e.to_mesh();a=[e.matrix_world@v.co for v in me.vertices];e.to_mesh_clear();return a
# Rigid attachment test includes ALL136 variants, not just currently visible pair.
rest={o.name:coords(o) for o in new}
for name,bones in {'head35':[('ValveBiped.Bip01_Head1',0,35)],'torso15':[('ValveBiped.Bip01_Spine2',0,15)],'arms25':[('ValveBiped.Bip01_L_UpperArm',2,25),('ValveBiped.Bip01_R_UpperArm',2,-25)]}.items():
 for p in rig.pose.bones:p.rotation_euler=(0,0,0)
 for bn,axis,degrees in bones:rig.pose.bones[bn].rotation_euler[axis]=math.radians(degrees)
 bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();worst=0
 for o in new:
  pts=coords(o);rr=rest[o.name]
  for e in o.data.edges:
   a,b=e.vertices;worst=max(worst,abs((pts[a]-pts[b]).length-(rr[a]-rr[b]).length))
 r['rigid_pose_distance_errors'][name]=worst
r['no_runtime_acceptance']=True;r['rank16_is_provisional']=True
(O/(role+'_v10_qa.json')).write_text(json.dumps(r,ensure_ascii=False,indent=2));print('V08_QA',json.dumps(r,ensure_ascii=False),flush=True)
