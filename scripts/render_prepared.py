import bpy,sys
from pathlib import Path
from mathutils import Vector
OUT=Path('/home/user/output');s=bpy.context.scene
s.render.threads_mode='FIXED';s.render.threads=2
s.cycles.use_denoising=False;s.cycles.samples=20
s.render.use_simplify=True;s.cycles.texture_limit='1024'
s.render.resolution_x=800;s.render.resolution_y=1000
s.render.filepath=str(OUT/'renders/male_04_threequarter.png')
bpy.ops.render.render(write_still=True)
print('FIRST_RENDER_DONE',flush=True)
if '--first-only' in sys.argv:sys.exit(0)
cam=s.camera
def point(t):cam.rotation_euler=(Vector(t)-cam.location).to_track_quat('-Z','Y').to_euler()
models=[(i,bpy.data.collections[f'male_{i:02d}']) for i in [4,5,7,8,9]]
s.render.resolution_x=640;s.render.resolution_y=800;s.cycles.samples=20
cam.location=(0,-210,48);point((0,0,36));cam.data.ortho_scale=84
for idx,col in models:
 for j,c in models:c.hide_render=j!=idx
 s.render.filepath=str(OUT/f'renders/male_{idx:02d}_front.png');bpy.ops.render.render(write_still=True)
 print('RENDERED',idx,flush=True)
for idx,col in models:col.hide_render=idx!=4
cam.location=(-90,200,86);point((0,0,36));s.render.resolution_x=800;s.render.resolution_y=1000;s.cycles.samples=20
s.render.filepath=str(OUT/'renders/male_04_back.png');bpy.ops.render.render(write_still=True)
print('ALL_DONE',flush=True)
