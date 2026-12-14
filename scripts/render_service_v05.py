import bpy
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v05');role=Path(bpy.data.filepath).stem;s=bpy.context.scene;cyb='cyborg' in role
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100
cam=s.camera;cam.data.type='ORTHO'
shots=[('front',(75,-240,88) if cyb else (70,-240,84),(0,0,37),87 if cyb else 86,(720,1000)),('detail',(42,-180,80) if cyb else (42,-180,78),(0,-1,59) if cyb else (0,0,59),38 if cyb else 36,(900,1000)),('back',(-80,220,88) if cyb else (-80,220,85),(0,0,37),87 if cyb else 86,(720,1000))]
for suffix,pos,target,scale,res in shots:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(role+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True);print('V05_FINAL_RENDER',role,suffix,flush=True)
print('V05_FINAL_RENDERS_READY',role,flush=True)
