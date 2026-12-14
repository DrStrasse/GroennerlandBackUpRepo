import bpy
from pathlib import Path
from mathutils import Vector
s=bpy.context.scene;C=s['package']=='cwtc';O=Path('/home/user/design/v01');name='cyborg_field' if C else 'human_field'
# Reject detached guard blockouts after the first render review.
if C:
 for o in list(bpy.data.objects):
  if any(n in o.name for n in ['cyborg_forearm_guard','cyborg_tibia_strip','cyborg_shoulder_id']):bpy.data.objects.remove(o,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=str(O/(name+'.blend')),compress=True)
if C:
 cam=s.camera
 for suffix,pos,target,scale,res in [('front',(95,-230,90),(0,0,37),87,(800,1100)),('detail',(-90,-180,80),(0,-1,58),40,(1000,1000))]:
  cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(name+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
