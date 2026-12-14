import bpy,json
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v11');s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100;s.render.resolution_x=900;s.render.resolution_y=700
cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=6.5;cam.location=(0,-100,64.5);cam.rotation_euler=(Vector((0,-1,62.7))-cam.location).to_track_quat('-Z','Y').to_euler()
for suffix in ['before','no_edges']:
 if suffix=='no_edges':
  for o in bpy.data.objects:
   if o.name.startswith('V05_collar_edge'):o.hide_render=True
 s.render.filepath=str(O/('neck_close_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
# components with detailed region bounds
rep=[]
for name in ['04_tunic','04_male_04','V05_collar_edge','V05_collar_edge.001']:
 o=bpy.data.objects[name];adj={v.index:set() for v in o.data.vertices}
 for e in o.data.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 unseen=set(adj);cs=[]
 while unseen:
  stack=[unseen.pop()];ids=[]
  while stack:
   i=stack.pop();ids.append(i)
   for j in adj[i]&unseen:unseen.remove(j);stack.append(j)
  vs=[o.matrix_world@o.data.vertices[i].co for i in ids]
  cs.append({'verts':len(ids),'bbox':[[min(v[k] for v in vs),max(v[k] for v in vs)] for k in range(3)],'ids':ids if len(ids)<60 else []})
 rep.append({'name':name,'components':cs})
(O/'neck_components.json').write_text(json.dumps(rep,indent=2));print('V11_NECK_DIAGNOSED',flush=True)
