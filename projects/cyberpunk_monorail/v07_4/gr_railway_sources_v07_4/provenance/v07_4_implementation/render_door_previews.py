import bpy,json,math,re
from pathlib import Path
from mathutils import Vector
Q=Path('/var/tmp/gr_rail_v07_4');R=Q/'gr_railway_sources_v07_4';V=Q/'visuals';V.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.world=bpy.data.worlds.new('Study world');s.world.color=(.055,.075,.10);s.render.engine='BLENDER_WORKBENCH';s.display.shading.light='STUDIO';s.display.shading.studiolight_rotate_z=.45;s.display.shading.color_type='MATERIAL';s.display.shading.show_shadows=True;s.display.shading.show_cavity=True;s.display.shading.cavity_type='BOTH';s.display.shading.background_type='WORLD';s.display.shading.show_specular_highlight=True;s.render.resolution_x=1500;s.render.resolution_y=950;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
cam=bpy.data.objects.new('Source review camera',bpy.data.cameras.new('Source review camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.lens=40;cam.data.clip_start=.02;cam.data.clip_end=1000
meta=json.loads((R/'metadata/materials.json').read_text());mats={}
for name,row in meta.items():
 m=bpy.data.materials.new(name);m.diffuse_color=tuple(row['color_linear']);mats[name]=m
models={r['name']:r for r in json.loads((R/'metadata/models.json').read_text())}
def load(name):
 for o in list(s.objects):
  if o.type=='MESH':bpy.data.objects.remove(o,do_unlink=True)
 row=models[name];p=R/row['qc'];qc=p.read_text();files=re.findall(r'^\$body\s+"[^"]+"\s+"([^"]+)"',qc,re.M)
 for f in files:
  ls=(p.parent/f).read_text().split('triangles\n')[1].splitlines();vs=[];ns=[];fs=[];mi=[];matnames=[]
  for i in range(0,len(ls)-1,4):
   mat=ls[i]
   if mat=='end':break
   if mat not in matnames:matnames.append(mat)
   face=[]
   for l in ls[i+1:i+4]:
    a=[float(v) for v in l.split()[1:9]];face.append(len(vs));vs.append(tuple(v*.0254 for v in a[:3]));ns.append(tuple(Vector(a[3:6]).normalized()))
   fs.append(face);mi.append(matnames.index(mat))
  me=bpy.data.meshes.new(f);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(f,me);s.collection.objects.link(o)
  for mat in matnames:me.materials.append(mats[mat])
  for face,m in zip(me.polygons,mi):face.material_index=m;face.use_smooth=True
  me.normals_split_custom_set(ns)
def render(name,model,loc,target,ortho=None):
 load(model);cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO' if ortho else 'PERSP'
 if ortho:cam.data.ortho_scale=ortho
 s.render.filepath=str(V/(name+'.png'));bpy.ops.render.render(write_still=True);print('REVIEW_RENDER',name,flush=True)
render('01_wagon_open','gr_freight_wagon_v07_doors_open',(25,-31,17),(0,0,4),36)
render('02_wagon_interior','gr_freight_wagon_v07_doors_open',(-12,1.1,4.2),(6,-.8,4.5))
render('03_container_open','gr_cargo_container_24m_v07_doors_open',(24,-16,12),(0,0,2.7),29)
render('04_cab_open','gr_locomotive_straight_v07',(-23,-12,7.9),(-17.65,-1.4,4.55),8.0)
render('05_cab_closed','gr_locomotive_straight_v07_doors_closed',(-23,-12,7.9),(-17.65,-1.4,4.55),8.0)
render('06_cabinet_open','gr_relay_cabinet_v07_doors_open',(3,-3,2.7),(0,0,1.1),2.9)
print('ALL_DOOR_REVIEW_RENDERS_COMPLETE',flush=True)
