import bpy
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'design/v13'
for role in ['office','parade']:
 bpy.ops.wm.open_mainfile(filepath=str(R/f'design/v11/fg_{role}.blend'));s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';cam=s.camera;cam.data.type='ORTHO'
 shots=[('cap',(-85,-150,80),(0,-.1,71.8),12.5,1100,850)]
 if role=='parade':shots.append(('feet',(18,-100,20),(0,-1.8,3.6),18,1100,750))
 for name,pos,target,scale,w,h in shots:
  cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(O/f'before_fg_{role}_{name}.png');bpy.ops.render.render(write_still=True);print('V13_CONTROL',role,name,flush=True)
print('V13_CONTROLS_COMPLETE',flush=True)
