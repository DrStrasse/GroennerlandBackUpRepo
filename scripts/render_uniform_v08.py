import bpy,sys
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v08');s=bpy.context.scene;role=Path(bpy.data.filepath).stem
for o in bpy.data.objects:
 if o.type=='ARMATURE':
  for p in o.pose.bones:p.rotation_euler=(0,0,0)
bpy.context.view_layer.update();s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';cam=s.camera;cam.data.type='ORTHO'
def rank(n):
 for o in bpy.data.objects:
  if o.name.startswith('V08_RANK_'):visible=o.get('family')=='ARMY' and o.get('rank_id')==n;o.hide_render=not visible;o.hide_set(not visible)
shots=[('cap_front',(0,-160,78),(0,-.3,71.65),11.8,9),('cap_quarter',(-85,-150,80),(0,-.1,71.65),12.5,9),('shoulders_09',(-10,-36,85),(0,1.8,60.5),24,9),('shoulder_16',(8,-10,80),(6.2,1.8,61.0),7.7,16),('upper_09',(-30,-140,87),(0,0,60),36,9)]
if '--shoulders-only' in sys.argv:shots=[p for p in shots if not p[0].startswith('cap_')]
for name,pos,target,scale,n in shots:
 rank(n);cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x=1200;s.render.resolution_y=950;s.render.filepath=str(O/(role+'_'+name+'.png'));bpy.ops.render.render(write_still=True);print('V08_UNIFORM_RENDER',role,name,flush=True)
print('V08_UNIFORM_RENDERS_COMPLETE',role,flush=True)
