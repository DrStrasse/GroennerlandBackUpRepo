import bpy,json,math
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v03');s=bpy.context.scene;rig=bpy.data.objects['army_male_04_rig'];head=bpy.data.objects['army_male_04_male_04_reference'];cam=s.camera
s.render.engine='CYCLES';s.cycles.samples=28;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100

def pose(n):
 rig.animation_data.action=bpy.data.actions['V03_TEST_'+n]
 for k in head.data.shape_keys.key_blocks:k.value=0
 if n=='jaw_open':head.data.shape_keys.key_blocks['AU26'].value=.8
 s.frame_set(1);bpy.context.view_layer.update()
shots=[('helmet_front','neutral',(30,-150,76),(0,-.4,66.2),17,(1000,1000)),('helmet_jaw','jaw_open',(-125,-100,76),(0,-.6,65.8),18,(1000,1000)),('head_turn','head_turn',(38,-175,85),(0,0,64),25,(900,950)),('knee_flex','knee_flex',(100,-150,62),(0,8,20),52,(1000,1000)),('arms_up','arms_up',(90,-230,90),(0,0,40),86,(850,1100)),('torso_twist','torso_twist',(65,-190,85),(0,0,51),42,(1000,1000))]
for name,p,pos,t,scale,res in shots:
 pose(p);cam.location=pos;cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);print('V03_RENDER',name,flush=True)
print('V03_RENDERS_DONE',flush=True)
