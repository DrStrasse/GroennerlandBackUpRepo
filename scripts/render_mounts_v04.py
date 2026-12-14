import bpy,sys
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v04');s=bpy.context.scene;rig=bpy.data.objects['army_male_04_rig'];rig.animation_data.action=bpy.data.actions['V03_TEST_neutral'];s.frame_set(1)
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;cam=s.camera
shots=[('chest_front',(42,-180,78),(0,0,53),30,(1050,1000)),('chest_low',(-60,-160,35),(0,0,53),30,(1050,1000)),('belt_side',(160,-45,64),(0,0,45),35,(950,1000)),('knees',(35,-170,40),(0,0,19.7),24,(1050,1000)),('helmet_side',(-125,-90,78),(0,-.3,66.7),18,(1050,1000)),('back',(85,210,85),(0,0,42),64,(850,1000))]
before='--before' in sys.argv
if before:shots=[x for x in shots if x[0] in ['chest_low','belt_side']]
if '--detail-update' in sys.argv:shots=[x for x in shots if x[0] in ['chest_front','chest_low','belt_side','helmet_side']]
if '--chest-only' in sys.argv:shots=[x for x in shots if x[0] in ['chest_front','chest_low']]
for name,pos,target,scale,res in shots:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(('before_' if before else '')+name+'.png'));bpy.ops.render.render(write_still=True);print('MOUNTS_RENDERED',name,flush=True)
print('MOUNTS_RENDERS_DONE',before,flush=True)
