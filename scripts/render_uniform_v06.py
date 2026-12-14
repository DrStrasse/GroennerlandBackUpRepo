import bpy,sys
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v06');role=Path(bpy.data.filepath).stem;s=bpy.context.scene
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100
for rig in [o for o in bpy.data.objects if o.type=='ARMATURE']:
 for p in rig.pose.bones:p.rotation_euler=(0,0,0)
bpy.context.view_layer.update()
cam=s.camera;cam.data.type='ORTHO'
shots=[('front',(50,-240,84),(0,0,37),86,(800,1100)),('upper',(33,-180,78),(0,0,59),35,(1000,1100)),('awards',(10,-150,63),(3.6,-4.4,55.2),10,(1100,850)),('cap',(-27,-160,86),(0,0,70),19,(1000,900)),('back',(-75,220,85),(0,0,37),86,(800,1100)),('waist',(45,-170,60),(0,0,43),25,(1100,850))]
if '--quick' in sys.argv:shots=[p for p in shots if p[0] in ['upper','waist']]
for suffix,pos,target,scale,res in shots:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(role+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True);print('V06_RENDER',role,suffix,flush=True)
print('V06_RENDERS_READY',role,flush=True)
