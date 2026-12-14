import bpy,sys
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v10');s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
for o in bpy.data.objects:
 if o.name.startswith('V10_LIB_'):o.hide_render=True;o.hide_set(True)
cam=s.camera;cam.data.type='ORTHO'
def view(obj,name,oblique=False):
 for o in bpy.data.objects:
  if o.name.startswith('V10_LIB_'):o.hide_render=o!=obj;o.hide_set(o!=obj)
 center=Vector((obj.location.x,obj.location.y-2.425,.18));cam.location=center+Vector((3,-4,11) if oblique else (0,0,15));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=5.5;s.render.resolution_x=1250;s.render.resolution_y=1250;s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);print('V10_RENDERED',name,flush=True)
view(bpy.data.objects['V10_LIB_ARMY_16'],'gold16_detail',True)
if '--quick' not in sys.argv:
 view(bpy.data.objects['V10_LIB_ARMY_15'],'gold15_detail',True)
 view(bpy.data.objects['V10_LIB_ARMY_16'],'gold16_top',False)
 o=bpy.data.objects['V10_LIB_ARMY_16'];center=Vector((o.location.x,o.location.y-2.425,.15));cam.location=center+Vector((6,-3,1.25));cam.rotation_euler=(center-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=5.6;s.render.resolution_x=1250;s.render.resolution_y=700;s.render.filepath=str(O/'gold16_profile.png');bpy.ops.render.render(write_still=True)
if '--quick' not in sys.argv:
 view(bpy.data.objects['V10_LIB_ARMY_09'],'silver09_detail',True)
 # All affected ranks in a single true Blender catalog, 2rows×4boards.
 for i in range(9,17):
  o=bpy.data.objects[f'V10_LIB_ARMY_{i:02d}'];o.hide_render=False;o.hide_set(False);o.location=((i-9)%4*2.25,-((i-9)//4)*5.65,0)
 cam.location=(3.375,-5.25,20);cam.rotation_euler=(Vector((3.375,-5.25,0))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=11.7;s.render.resolution_x=2200;s.render.resolution_y=2400;s.cycles.samples=16;s.render.filepath=str(O/'ranks09_16.png');bpy.ops.render.render(write_still=True);print('V10_CATALOG_READY',flush=True)
