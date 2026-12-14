import bpy,sys
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v07');s=bpy.context.scene;role=Path(bpy.data.filepath).stem
for o in bpy.data.objects:
 if o.type=='ARMATURE':
  for p in o.pose.bones:p.rotation_euler=(0,0,0)
bpy.context.view_layer.update()
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100
cam=s.camera;cam.data.type='ORTHO'
shots=[('front',(0,-160,78),(0,-.3,71.65),11.8),('quarter',(-85,-150,80),(0,-.1,71.65),12.5),('side',(150,-20,78),(0,0,71.5),12.8),('visor',(24,-160,66),(0,-1,70.8),10.8)]
if '--quick' in sys.argv:shots=[p for p in shots if p[0] in ['front','quarter']]
for name,pos,target,scale in shots:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x=1100;s.render.resolution_y=850;s.render.filepath=str(O/(role+'_cap_'+name+'.png'));bpy.ops.render.render(write_still=True);print('V07_RENDER',role,name,flush=True)
print('V07_CAP_RENDERS_READY',role,flush=True)
