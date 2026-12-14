import bpy,json,math,sys
from pathlib import Path
from mathutils import Vector
K=bpy.context.scene['package'];O=Path('/home/user/audit_output')/K;O.mkdir(exist_ok=True)
source=json.loads((Path('/home/user/forces_output')/K/'structure.json').read_text())
missing={n for n,v in source['materials'].items() if v.get('vmt') is None or v.get('diffuse_found') is False}
report={'package':K,'mesh_checks':[],'missing_material_usage':[],'notes':['Static Blender scene audit only; no Source compilation or game-animation test.','Zero-area triangles and UV issues require localisation before treating as defects.','Counts are on imported geometry, not original MDL LODs.']}
for o in bpy.data.objects:
 if o.type!='MESH' or not o.get('model_id'):continue
 mesh=o.data;mesh.calc_loop_triangles();zeroarea=sum(t.area<1e-10 for t in mesh.loop_triangles);nonfinite=sum(not all(math.isfinite(x) for x in v.co) for v in mesh.vertices)
 sums=[sum(g.weight for g in v.groups) for v in mesh.vertices];unweighted=sum(x<1e-6 for x in sums);badweights=sum(abs(x-1)>.002 and x>1e-6 for x in sums)
 armature=next((m.object for m in o.modifiers if m.type=='ARMATURE' and m.object),None)
 invalidgroups=[g.name for g in o.vertex_groups if armature and g.name not in armature.data.bones]
 missingusage=[]
 for i,slot in enumerate(o.material_slots):
  if slot.material and slot.material.name in missing:
   faces=[p for p in mesh.polygons if p.material_index==i];vids={v for p in faces for v in p.vertices};points=[mesh.vertices[v].co for v in vids]
   entry={'model':o['model_id'],'smd':o['source_smd'],'material':slot.material.name,'polygons':len(faces),'vertices':len(vids),'bbox_min':[min(p[j] for p in points) for j in range(3)] if points else None,'bbox_max':[max(p[j] for p in points) for j in range(3)] if points else None};report['missing_material_usage'].append(entry)
 report['mesh_checks'].append({'object':o.name,'model':o['model_id'],'smd':o['source_smd'],'vertices':len(mesh.vertices),'polygons':len(mesh.polygons),'uv_layers':len(mesh.uv_layers),'zero_area_triangles':zeroarea,'nonfinite_vertices':nonfinite,'unweighted_vertices':unweighted,'weight_sum_outside_tolerance':badweights,'max_weight_error':max((abs(x-1) for x in sums),default=0),'vertex_groups_without_matching_bone':invalidgroups})
(O/'checks.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('CHECKS_DONE',K,flush=True)
s=bpy.context.scene;cam=s.camera;s.render.threads_mode='FIXED';s.render.threads=2;s.cycles.samples=28;s.cycles.use_denoising=False;s.render.resolution_percentage=100
ident=source['models'][0]['id'];root=bpy.data.collections[ident]
for m in source['models']:
 col=bpy.data.collections[m['id']];col.hide_viewport=m['id']!=ident;col.hide_render=m['id']!=ident
objects=[o for o in bpy.data.objects if o.type=='MESH' and o.get('model_id')==ident]
def shot(name,pos,target,scale,res):
 p=O/(name+'.png')
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('RENDERED',K,name,flush=True)
# Fixed model-space diagnostic views; original reference pose remains untouched.
shot('head_front',(0,-180,68),(0,-1,65),23,(900,850))
x=150 if K=='orpo' else -150
shot('equipment_side',(x,-65,65),(3 if K=='orpo' else -3,0,49),43,(1000,950))
shot('back',(75,200,80),(0,0,43),60,(900,950))
# Isolate existing base uniform for clarity, not a redesign.
for o in objects:
 visible=o['bodygroup'] in {'Base','Body','Hands','hats','Hats'} and not o.hide_render
 o.hide_render=not visible;o.hide_set(not visible)
shot('uniform_only',(75,-210,80),(0,0,36),84,(750,1000))
print('AUDIT_DONE',K,flush=True)
