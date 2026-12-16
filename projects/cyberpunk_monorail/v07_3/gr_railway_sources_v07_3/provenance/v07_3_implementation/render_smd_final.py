import bpy,json,math
from pathlib import Path
from mathutils import Vector
R=Path('/var/tmp/gr_rail_v07_3/release');bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;mats={}
for name,row in json.loads((R/'metadata/materials.json').read_text()).items():
 m=bpy.data.materials.new(name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=row['roughness'];p.inputs['Metallic'].default_value=row['metallic'];im=m.node_tree.nodes.new('ShaderNodeTexImage');im.image=bpy.data.images.load(str(R/'texture_sources'/(name+'.png')));m.node_tree.links.new(im.outputs['Color'],p.inputs['Base Color'])
 if row['image'] or row['emission_strength']:m.node_tree.links.new(im.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=.65
 if row['transparent']:p.inputs['Transmission Weight'].default_value=.7
 mats[name]=m

def load(name,offset):
 for f in sorted((R/'modelsrc'/name).glob('part_*.smd')):
  if '_lod' in f.stem:continue
  ls=f.read_text().split('triangles\n')[1].splitlines();vs=[];fs=[];uv=[];norm=[];mi=[];names=[]
  for i in range(0,len(ls)-1,4):
   n=ls[i]
   if n not in names:names.append(n)
   mi.append(names.index(n));face=[]
   for l in ls[i+1:i+4]:
    v=[float(x) for x in l.split()[1:9]];face.append(len(vs));vs.append(tuple(v[k]*.0254+offset[k] for k in range(3)));norm.append(v[3:6]);uv.append(v[6:8])
   fs.append(face)
  me=bpy.data.meshes.new(name+'_'+f.stem);me.from_pydata(vs,[],fs);me.update();ob=bpy.data.objects.new(me.name,me);s.collection.objects.link(ob)
  for n in names:me.materials.append(mats[n])
  layer=me.uv_layers.new()
  for p,t in zip(layer.data,uv):p.uv=t
  for p,idx in zip(me.polygons,mi):p.material_index=idx;p.use_smooth=True
  me.normals_split_custom_set(norm)

load('gr_locomotive_straight_v07',(0,0,0))
s.world=bpy.data.worlds.new('World');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.1,.14,.19,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.6
for loc,power,size in [((35,-18,24),17000,18),((25,16,16),13000,16),((0,-10,24),19000,20)]:
 d=bpy.data.lights.new('Softbox','AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(d.name,d);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(Vector((15,0,4))-o.location).to_track_quat('-Z','Y').to_euler()
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1360;s.render.resolution_y=1080;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=93;s.view_settings.view_transform='AgX'
for name,loc,target,scale in [('front_exact_emblem',(40,0,4.15),(20,0,4.15),12.1),('locomotive_front_quarter',(50,-55,25),(0,0,3.5),55)]:
 cam.location=loc;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=scale;s.render.filepath='/var/tmp/gr_rail_v07_3/visuals/'+name+'.jpg';bpy.ops.render.render(write_still=True)
print('FINAL_EXPORTED_SMD_FRONT_AND_HERO_DONE',flush=True)
