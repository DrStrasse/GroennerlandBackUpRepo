import bpy
from mathutils import Vector
from pathlib import Path
O=Path('/home/user/design/v02');s=bpy.context.scene
for o in list(bpy.data.objects):
 if o.name=='V02_plate_mark':bpy.data.objects.remove(o,do_unlink=True)
for side in [-1,1]:
 control=[Vector((side*x,y,z)) for x,y,z in [(4.9,-5.1,58.5),(5.3,-4.9,60.2),(5.5,-2.5,62.0),(5.5,.2,62.6),(5.4,3.3,61.8),(4.9,6.1,59.3),(4.7,6.7,57.4)]]
 samples=[]
 for i in range(len(control)-1):
  p0=control[max(0,i-1)];p1=control[i];p2=control[i+1];p3=control[min(len(control)-1,i+2)]
  for j in range(8):
   t=j/8;samples.append(.5*((2*p1)+(-p0+p2)*t+(2*p0-5*p1+4*p2-p3)*t*t+(-p0+3*p1-3*p2+p3)*t*t*t))
 samples.append(control[-1])
 for key,width,offset in [('padded_shoulder',1.7,0),('load_strap',1.0,.18)]:
  o=bpy.data.objects['V02_'+key+'_'+str(side)];vs=[]
  for v in samples:
   for dx in [-width/2,width/2]:vs.append(v+Vector((dx,-.05 if offset else 0,offset)))
  fs=[(i*2,i*2+1,i*2+3,i*2+2) for i in range(len(samples)-1)];old=o.data;me=bpy.data.meshes.new(o.name+'_smooth_path');me.from_pydata(vs,[],fs);me.materials.append(old.materials[0]);me.update();o.data=me
  for p in me.polygons:p.use_smooth=True
bpy.ops.wm.save_as_mainfile(filepath=str(O/'human_field_v02.blend'),compress=True)
s.cycles.samples=32;cam=s.camera
for name,pos,target,scale,res in [('full',(88,-230,87),(0,0,36),85,(900,1200)),('carrier',(48,-170,83),(0,0,54.5),28,(1200,1100)),('back',(-100,210,90),(0,0,48),54,(900,1100))]:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(name+'.png'));bpy.ops.render.render(write_still=True);print('V02_FINAL_RENDER',name,flush=True)
print('V02_FINAL_DONE',flush=True)
