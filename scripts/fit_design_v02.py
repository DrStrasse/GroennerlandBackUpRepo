import bpy,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
s=bpy.context.scene;O=Path('/home/user/design/v02');body=next(o for o in bpy.data.objects if o.type=='MESH' and 'wehrmachtbody' in o.name);tree=BVHTree.FromObject(body,bpy.context.evaluated_depsgraph_get());count=0
# Refit the strap surface to the actual trouser cross section rather than a generic ellipse.
for o in bpy.data.objects:
 if o.type=='MESH' and 'knee_' in o.name and 'elastic_band' in o.name:
  cx=4.45 if 'knee_L' in o.name else -4.45
  for v in o.data.vertices:
   origin=Vector((cx,1.05,v.co.z));d=Vector((v.co.x-cx,v.co.y-1.05,0)).normalized();hit,normal,face,dist=tree.ray_cast(origin,d,10)
   if hit is not None:v.co=hit+d*.13;count+=1
 if o.type=='CURVE' and 'knee_' in o.name and 'band_stitch' in o.name:
  cx=4.45 if 'knee_L' in o.name else -4.45
  for sp in o.data.splines:
   for p in sp.points:
    origin=Vector((cx,1.05,p.co.z));d=Vector((p.co.x-cx,p.co.y-1.05,0)).normalized();hit,normal,face,dist=tree.ray_cast(origin,d,10)
    if hit is not None:p.co=(*(hit+d*.22),1)
 # Lower the top of the shoulder padding onto the real shoulder surface.
 if o.type=='MESH' and any(t in o.name for t in ['padded_shoulder','load_strap']):
  for v in o.data.vertices:
   if v.co.z>61.2:
    hit,normal,face,dist=tree.ray_cast(Vector((v.co.x,v.co.y,75)),Vector((0,0,-1)),25)
    if hit is not None:v.co.z=hit.z+(.38 if 'load_strap' in o.name else .18)
    else:v.co.z-=1.0
bpy.ops.wm.save_as_mainfile(filepath=str(O/'human_field_v02.blend'),compress=True);print('FITTED_STRAP_VERTICES',count,flush=True)
s.cycles.samples=32
cam=s.camera
shots=[('full',(88,-230,87),(0,0,36),85,(900,1200)),('knees',(43,-145,47),(0,0,21),27,(1200,1100)),('carrier',(48,-170,83),(0,0,54.5),28,(1200,1100)),('back',(-100,210,90),(0,0,48),54,(900,1100))]
for name,pos,target,scale,res in shots:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);print('V02_FIT_RENDERED',name,flush=True)
print('V02_FIT_DONE',flush=True)
