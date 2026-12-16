import bpy,math,json
from pathlib import Path
from mathutils import Vector
Q=Path('/var/tmp/gr_rail_v07_3');R=Q/'release'
bpy.ops.wm.open_mainfile(filepath=str(R/'native_scene/railway_cab_mounted_controls_v07_3.blend'))
s=bpy.context.scene
for c in list(s.collection.children):s.collection.children.unlink(c)
c=bpy.data.collections['gr_m1_locomotive_blockout'];s.collection.children.link(c)
for o in list(s.objects):
 if o.type in ('LIGHT','CAMERA') or o.instance_type=='COLLECTION':o.hide_render=True
# Deliberately isolate actual station parts for a close-up inspection, not an in-game view.
keep=('v073_','main_terminal','bridge_console','desk_','bridge_upper','brow_monitor','seat_','sculpted_seat','rounded_seat','padded_armrest','armrest_pivot','adjustable_head','headrest_post','backrest_recline')
for o in c.objects:o.hide_render=not o.name.startswith(keep)
s.world=bpy.data.worlds.new('Inspection world');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.17,.21,.26,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.55
for loc,power,size in [((-17,-4,9),600,4),((-13,1,9),700,3),((-16,4,7),450,3)]:
 d=bpy.data.lights.new('Inspection softbox','AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((-15.7,-1.2,6.1))-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Inspection camera',bpy.data.cameras.new('Inspection camera'));s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1400;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=94;s.view_settings.view_transform='AgX'
(Q/'visuals').mkdir(exist_ok=True)
def render(name,loc,target,lens):
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP';cam.data.lens=lens;s.render.filepath=str(Q/'visuals'/(name+'.jpg'));bpy.ops.render.render(write_still=True)
render('cab_controls_closeup',(-17.03,-2.18,7.22),(-15.76,-1.22,6.18),54)
render('cab_stations',(-18.65,-3.1,8.45),(-15.80,0,5.95),48)
# Actual measured coordinates for inspection QA.
report=[]
for o in c.objects:
 if o.name.startswith('v073_'):
  pts=[o.matrix_world@Vector(p) for p in o.bound_box];report.append(dict(name=o.name,min=[min(v[k] for v in pts) for k in range(3)],max=[max(v[k] for v in pts) for k in range(3)]))
(Q/'actual_new_object_bounds.json').write_text(json.dumps(report,indent=2))
print('NATIVE_GEOMETRY_CLOSEUPS_DONE',flush=True)
