import bpy,json
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v11')
s=bpy.context.scene
report={'objects':[],'materials':[],'images':[]}
for o in bpy.data.objects:
 if o.type!='MESH':continue
 cs=[o.matrix_world@v.co for v in o.data.vertices]
 report['objects'].append({'name':o.name,'verts':len(cs),'faces':len(o.data.polygons),'visible':not o.hide_render,'bbox':[[min(v[i] for v in cs),max(v[i] for v in cs)] for i in range(3)],'materials':[sl.material.name if sl.material else None for sl in o.material_slots]})
for m in bpy.data.materials:
 report['materials'].append({'name':m.name,'nodes':[(n.name,n.type, n.image.name if n.type=='TEX_IMAGE' and n.image else None) for n in m.node_tree.nodes] if m.use_nodes else [],'color':list(m.diffuse_color)})
(O/'scene_inventory.json').write_text(json.dumps(report,indent=2))
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100;s.render.resolution_x=850;s.render.resolution_y=850
cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=9.8;cam.location=(0,-100,66);target=Vector((0,-.5,65.0));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/'neck_before.png');bpy.ops.render.render(write_still=True)
print('V11_INSPECT_COMPLETE',flush=True)
