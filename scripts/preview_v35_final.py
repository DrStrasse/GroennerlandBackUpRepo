"""Render actual final geometry / selected diagnostic LBS samples.
Neutral Blender lighting; no Source renderer or native animation claim.
"""
import bpy,sys,re,struct,zlib,json,hashlib
import numpy as np
from pathlib import Path
from mathutils import Vector
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd
BASE=Path('/var/tmp/gr36/base/v35');W=Path('/var/tmp/gr36/overlay');O=Path('/var/tmp/gr36/previews');O.mkdir(exist_ok=True);P=Path('/var/tmp/gr36/posed');MODE=sys.argv[sys.argv.index('--')+1] if '--' in sys.argv else 'all'
def path(rel):return W/rel if (W/rel).exists() else BASE/rel
vmtmap={p.stem:p for p in (BASE/'addon/materials').rglob('*.vmt')};vmtmap.update({p.stem:p for p in (W/'addon/materials').rglob('*.vmt')})
def load(rel,pose=None,camo=False,before=False):
 src=BASE/rel if before else path(rel);d=read_smd(src);ps=[];fs=[];uv=[];mats=[];idx=[]
 for m,vs in d['triangles']:
  if camo and m=='fld_cloth':m='fld_wood'
  if m not in mats:mats.append(m)
  fs.append(tuple(range(len(ps),len(ps)+3)));ps.extend(tuple(map(float,v[1:4])) for v in vs);uv.extend(tuple(map(float,v[7:9])) for v in vs);idx.append(mats.index(m))
 if pose:ps=np.load(P/(pose+'.npy')).tolist();assert len(ps)==len(uv)
 me=bpy.data.meshes.new(rel);me.from_pydata(ps,[],fs);me.update();ob=bpy.data.objects.new(rel,me);bpy.context.collection.objects.link(ob);layer=me.uv_layers.new()
 for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 for m in mats:
  mat=bpy.data.materials.get(m)
  if not mat:
   mat=bpy.data.materials.new(m);mat.use_nodes=True;shader=mat.node_tree.nodes.get('Principled BSDF');shader.inputs['Roughness'].default_value=.75
   file=vmtmap.get(m);assert file,m;t=file.read_text();b=re.search(r'"\$basetexture"\s+"([^"]+)"',t,re.I)
   if b:
    vtf=path('addon/materials/'+b[1]+'.vtf');blob=vtf.read_bytes();w,h=struct.unpack_from('<HH',blob,16);fmt=struct.unpack_from('<I',blob,52)[0]
    if fmt==0:
     raw=blob[-w*h*4:];png=O/(hashlib.sha256(str(vtf).encode()).hexdigest()[:14]+'.png')
     if not png.exists():
      def ch(t,a):return struct.pack('>I',len(a))+t+a+struct.pack('>I',zlib.crc32(t+a)&0xffffffff)
      png.write_bytes(b'\x89PNG\r\n\x1a\n'+ch(b'IHDR',struct.pack('>IIBBBBB',w,h,8,6,0,0,0))+ch(b'IDAT',zlib.compress(b''.join(b'\0'+raw[y*w*4:(y+1)*w*4] for y in range(h))))+ch(b'IEND',b''))
     tx=mat.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(png),check_existing=True);tx.interpolation='Closest';mat.node_tree.links.new(tx.outputs['Color'],shader.inputs['Base Color'])
    else:shader.inputs['Base Color'].default_value=(.35,.32,.2,1)
  me.materials.append(mat)
 for poly,mi in zip(me.polygons,idx):poly.material_index=mi;poly.use_smooth=False
 return ob

def render(name,files,target,offset,scale,camo=False,before=False):
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for rel,pose in files:load(rel,pose,camo,before)
 s=bpy.context.scene;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.24,.27,.30,1)
 for off,energy in [((20,-30,30),26000),((-25,-12,12),16000),((5,25,25),22000)]:
  l=bpy.data.lights.new('Softbox','AREA');l.energy=energy;l.size=20;ob=bpy.data.objects.new('Light',l);s.collection.objects.link(ob);ob.location=Vector(target)+Vector(off);ob.rotation_euler=(Vector(target)-ob.location).to_track_quat('-Z','Y').to_euler()
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=scale;cam.location=Vector(target)+Vector(offset);cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler()
 s.render.engine='CYCLES';s.cycles.samples=6;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.view_settings.view_transform='Standard';s.render.resolution_x=650;s.render.resolution_y=650;s.render.resolution_percentage=100;s.render.image_settings.file_format='JPEG';s.render.image_settings.quality=90;s.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);print('RENDERED',name,flush=True)

if MODE in ['all','mount']:
 files=[('modelsrc/cyb/ur_'+n+'.smd',None) for n in ['body','power','svc','term']]
 render('cyborg_side_before',files,(0,-3,52),(60,-20,8),29,before=True);render('cyborg_side_after',files,(0,-3,52),(60,-20,8),29)
if MODE in ['all','human']:
 for camo in [False,True]:
  files=[('modelsrc/h/m04/army/fld/'+n+'.smd',None) for n in ['body','lo_cb_off','belt','vest','head','hand_bare']]
  render('field_wood' if camo else 'field_plain',files,(0,0,39),(35,-85,15),76,camo)
 for n in ['04','09','13']:
  files=[('modelsrc/h/m04/army/svc/'+x+'.smd',None) for x in ['body','body_of','rank_'+n]]
  render('rank_'+n,files,(0,1,60),(20,-35,16),22)
 files=[('modelsrc/h/m04/army/svc/'+x+'.smd',None) for x in ['body_of','belt','holster']]
 render('officer_holster',files,(-3,-1,42),(-27,-50,10),23)
if MODE in ['all','poses']:
 for clip in ['down','reach','crouch','twist','up']:
  files=[('modelsrc/cyb/ur_'+n+'.smd','ur_'+n+'_'+clip) for n in ['body','power','svc','term','radio']]
  render('cyborg_'+clip,files,(0,0,39),(35,-85,15),78)
  files=[('modelsrc/h/m04/army/fld/'+n+'.smd','m04_'+n+'_'+clip) for n in ['body','lo_cb_off','belt','vest']]
  render('field_'+clip,files,(0,0,39),(35,-85,15),78,True)
