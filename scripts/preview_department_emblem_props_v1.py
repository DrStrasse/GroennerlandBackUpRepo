"""Render delivered SMD geometry, not AI concept images."""
import bpy,sys,json,math
from pathlib import Path
import numpy as np
from mathutils import Vector
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd
Q=Path('/var/tmp/gr_emblems_v1');O=Q/'previews';O.mkdir(exist_ok=True)
def material(name,png=None,color=None):
 m=bpy.data.materials.new(name);m.use_nodes=True;bs=m.node_tree.nodes.get('Principled BSDF');bs.inputs['Roughness'].default_value=.31 if 'edge' in name else .4;bs.inputs['Metallic'].default_value=.75 if 'edge' in name else .15
 if png:
  tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(png));m.node_tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
 elif color:bs.inputs['Base Color'].default_value=(*color,1)
 return m

def setup(key):
 bpy.ops.wm.read_factory_settings(use_empty=True);spec=json.loads((Q/'geometry'/(key+'.json')).read_text());src=Path(spec['source_root'])/('emblem_'+key+'_100cm_ref.smd');d=read_smd(src);verts=[];faces=[];uv=[];ns=[];mi=[]
 for m,vs in d['triangles']:
  faces.append(tuple(range(len(verts),len(verts)+3)));verts.extend(tuple(map(float,v[1:4])) for v in vs);ns.extend(tuple(map(float,v[4:7])) for v in vs);uv.extend(tuple(map(float,v[7:9])) for v in vs);mi.append(0 if m.endswith('_enamel') else 1)
 me=bpy.data.meshes.new(key);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(key,me);bpy.context.collection.objects.link(ob);layer=me.uv_layers.new()
 for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 for kind in ['enamel','edge']:me.materials.append(material(key+'_'+kind,spec['textures'][kind]))
 for poly,i in zip(me.polygons,mi):poly.material_index=i;poly.use_smooth=True
 me.normals_split_custom_set(ns)
 # Backing wall is scene context only, not part of model or export.
 bpy.ops.mesh.primitive_cube_add(size=1,location=(-.85,0,20));wall=bpy.context.object;wall.scale=(.7,85,90);wall.data.materials.append(material('Studio wall',color=(.095,.12,.15)))
 s=bpy.context.scene;s.world=bpy.data.worlds.new('Neutral studio');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.18,.2,.24,1)
 for loc,power,size in [((45,-35,68),42000,38),((28,42,32),30000,30),((12,-5,75),18000,18)]:
  light=bpy.data.lights.new('Softbox','AREA');light.energy=power;light.shape='DISK';light.size=size;l=bpy.data.objects.new('Softbox',light);s.collection.objects.link(l);l.location=loc;l.rotation_euler=(Vector((0,0,20))-l.location).to_track_quat('-Z','Y').to_euler()
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';s.render.engine='CYCLES';s.cycles.samples=14;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.view_settings.view_transform='Standard';s.render.resolution_x=650;s.render.resolution_y=780;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=92
 return cam,s,wall

def render(cam,s,key,view,target,offset,scale):
 target=Vector(target);cam.location=target+Vector(offset);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.filepath=str(O/(key+'_'+view+'.jpg'));bpy.ops.render.render(write_still=True);print('EMBLEM_RENDERED',key,view,flush=True)
for key in ['fg','orpo','gestapo','komitet']:
 cam,s,wall=setup(key);render(cam,s,key,'front',(0,0,19.685),(85,0,0),45);render(cam,s,key,'relief',(0,0,19.685),(85,-39,16),45)
 if key in ['fg','komitet']:render(cam,s,key,'detail',(.6,0,22),(45,-32,17),21)
 if key=='fg':
  wall.hide_render=True;render(cam,s,key,'back',(.5,0,19.685),(-85,32,8),45)
print('EMBLEM_SOURCE_PREVIEWS_DONE',flush=True)
