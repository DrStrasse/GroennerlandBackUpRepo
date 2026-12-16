import bpy,math,json
from pathlib import Path
from mathutils import Vector
Q=Path('/var/tmp/gr_rail_v07_3');R=Q/'release'
bpy.ops.wm.open_mainfile(filepath=str(R/'native_scene/railway_compile_v07_3.blend'));s=bpy.context.scene
for c in list(s.collection.children):s.collection.children.unlink(c)
c=bpy.data.collections['gr_m1_locomotive_blockout'];s.collection.children.link(c)
for o in c.objects:o.hide_render=False
s.world=bpy.data.worlds.new('Front inspection world');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.10,.14,.19,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.6
for loc,power,size in [((35,-18,24),17000,18),((25,16,16),13000,16),((0,-10,24),19000,20)]:
 d=bpy.data.lights.new('Frontal softbox','AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((15,0,4))-o.location).to_track_quat('-Z','Y').to_euler()
# A neutral floor is a viewing aid, not part of the locomotive model.
me=bpy.data.meshes.new('Viewing floor');me.from_pydata([(-150,-150,-1.15),(150,-150,-1.15),(150,150,-1.15),(-150,150,-1.15)],[],[(0,1,2,3)]);ob=bpy.data.objects.new(me.name,me);s.collection.objects.link(ob);m=bpy.data.materials.new('Viewing floor material');m.diffuse_color=(.05,.07,.09,1);me.materials.append(m)
cam=bpy.data.objects.new('Front verification camera',bpy.data.cameras.new('Front verification camera'));s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1440;s.render.resolution_y=1100;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX';(Q/'visuals').mkdir(exist_ok=True)
def render(name,loc,target,scale):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale;s.render.filepath=str(Q/'visuals'/(name+'.jpg'));bpy.ops.render.render(write_still=True)
render('front_exact_emblem',(40,0,4.15),(20,0,4.15),12.1)
render('locomotive_front_quarter',(50,-55,25),(0,0,3.5),55)
print('FRONT_PLACEMENT_NATIVE_GEOMETRY_PREVIEWS_DONE',flush=True)
