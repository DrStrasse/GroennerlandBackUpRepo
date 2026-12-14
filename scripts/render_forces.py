import bpy,json,sys
from pathlib import Path
from mathutils import Vector
K=bpy.context.scene['package'];O=Path('/home/user/forces_output')/K;r=json.loads((O/'structure.json').read_text());s=bpy.context.scene;cam=s.camera
models=r['models'];floor=bpy.data.objects['Studio floor'];firstonly='--first-only' in sys.argv

def isolate(ident):
 for m in models:
  col=bpy.data.collections[m['id']];col.hide_render=m['id']!=ident;col.hide_viewport=m['id']!=ident
 bpy.context.view_layer.update()
 return [o for o in bpy.data.objects if o.type=='MESH' and o.get('model_id')==ident and not o.hide_render]

def frame(objs):
 points=[o.matrix_world@Vector(c) for o in objs for c in o.bound_box]
 lo=Vector(tuple(min(p[i] for p in points) for i in range(3)));hi=Vector(tuple(max(p[i] for p in points) for i in range(3)));h=hi.z-lo.z
 floor.location.z=lo.z-.7;target=(lo+hi)*.5
 return target,h,max(h*1.18,(hi.x-lo.x)/.75*1.16)

def shot(fn,pos,target,scale,res=(720,960),samples=24):
 p=O/'renders'/(fn+'.png')
 if p.exists():print('EXISTS',fn,flush=True);return
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.cycles.samples=samples;s.render.filepath=str(p);bpy.ops.render.render(write_still=True);print('RENDERED',fn,flush=True)

for index,m in enumerate(models):
 if firstonly and index>0:break
 objs=isolate(m['id']);t,h,scale=frame(objs)
 shot(m['id']+'_reference',t+Vector((h*1.1,-h*3,h*.55)),t,scale)
if firstonly:sys.exit(0)
m=models[0];objs=isolate(m['id']);t,h,scale=frame(objs)
# Closer view of actual head / insignia / equipment.
upper=Vector((t.x,t.y,t.z+h*.30));shot(m['id']+'_detail',upper+Vector((-h*1.8,-h*2.2,h*.12)),upper,h*.57,(1000,900),32)
if m['skinfamilies'] and len(m['skinfamilies'])>1:
 mapping=dict(zip(m['skinfamilies'][0],m['skinfamilies'][1]))
 for o in objs:
  originals=o.get('source_materials',[])
  for i,name in enumerate(originals):
   if name in mapping and bpy.data.materials.get(mapping[name]):o.material_slots[i].material=bpy.data.materials[mapping[name]]
 shot(m['id']+'_skin1',t+Vector((h*1.1,-h*3,h*.55)),t,scale)
print('PACKAGE_RENDERS_DONE',K,flush=True)
