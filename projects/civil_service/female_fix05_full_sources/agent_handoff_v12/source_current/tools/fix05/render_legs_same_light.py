from pathlib import Path
import bpy,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';A=R/'candidate';K=B;T=R/'decoded';T.mkdir(exist_ok=True);D=R/'leg_same_light_review';D.mkdir(exist_ok=True)
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(P));sys.path.insert(0,str(P.parent/'uniform_fix02'));from skinning import pose_matrices
qcpath=None;mats={};local_rotation=0
helper=(P.parent/'uniform_v04_modular/render_modular.py').read_text();section=helper[helper.index('def decode(p):'):helper.index('def mesh(')];section=section.replace("str(R/'decode_texture.py')",repr(str(P.parent/'uniform_v04_modular/decode_texture.py')));section=section.replace("str(p).encode()","(str(p)+str(p.stat().st_mtime_ns)).encode()");exec(compile(section,'material_helpers','exec'))
oldmat=mat
def mat(n):
 m=oldmat(n)
 if K==A and not m.get('fix_color_applied'):
  vm=next((mats[(c.replace('\\','/').strip('/')+'/'+n+'.vmt').lower()] for c in re.findall(r'\$cdmaterials\s+"([^"]+)"',qcpath.read_text()) if (c.replace('\\','/').strip('/')+'/'+n+'.vmt').lower() in mats),None)
  if vm and '$color2' in vm.read_text():
   nt=m.node_tree;p=nt.nodes.get('Principled BSDF');link=next((l for l in nt.links if l.to_socket==p.inputs['Base Color']),None)
   if link:
    source=link.from_socket;nt.links.remove(link);node=nt.nodes.new('ShaderNodeMixRGB');node.blend_type='MULTIPLY';node.inputs[0].default_value=1;node.inputs[2].default_value=(.88,.88,.88,1);nt.links.new(source,node.inputs[1]);nt.links.new(node.outputs[0],p.inputs['Base Color'])
  m['fix_color_applied']=True
 return m

# Shared fast rest-pose render mesh builder; no Source eye shader emulation.
_scene_mesh_cache={}
def mesh(path,dx,pose='rest'):
 assert pose=='rest'
 key=str(path)
 if key in _scene_mesh_cache:
  o=bpy.data.objects.new(path.stem,_scene_mesh_cache[key]);bpy.context.collection.objects.link(o);o.location.x=dx;return
 d=read_smd(path);verts=[];normals=[];uv=[];faces=[];names=[];mis=[];a=globals().get('spin',0.);cs=math.cos(a);sn=math.sin(a)
 for name,tr in d['triangles']:
  if name not in names:names.append(name)
  i=len(verts);faces.append((i,i+1,i+2));mis.append(names.index(name))
  for v in tr:
   x,y,z=map(float,v[1:4]);nx,ny,nz=map(float,v[4:7]);verts.append((x*cs-y*sn,x*sn+y*cs,z));normals.append((nx*cs-ny*sn,nx*sn+ny*cs,nz));uv.append(tuple(map(float,v[7:9])))
 if not faces:return
 me=bpy.data.meshes.new(path.stem);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(o);o.location.x=dx;_scene_mesh_cache[key]=me
 for n in names:me.materials.append(mat(n))
 layer=me.uv_layers.new();layer.data.foreach_set('uv',[x for p in uv for x in p]);me.polygons.foreach_set('material_index',mis);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.normals_split_custom_set(normals)

base_mat=mat
def mat(n):
 if not n.endswith('_matte'):return base_mat(n)
 m=bpy.data.materials.get(n)
 if m:return m
 m=bpy.data.materials.new(n);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.95
 tex=R/'leg_trial/addon/materials/models/gr/female_fix05/legs'/(n+'.vtf');node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(decode(tex)),check_existing=True);m.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color']);return m
mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department']=='fg']
for m in mods:
 ident=m['model']
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 dest=D/(ident+'_legs_before_after.png')
 if dest.exists():continue
 qcpath=B/m['qc'];folder=qcpath.parent;K=B;mats={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()}
 bpy.ops.wm.read_factory_settings(use_empty=True);_scene_mesh_cache={};s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.resolution_x=1280;s.render.resolution_y=1000;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.18,.21,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
 pants=next(g for g in m['bodygroups'] if g['name']=='Pants');hair=next((g for g in m['bodygroups'] if g['name']=='Hair'),None);hands=next(g for g in m['bodygroups'] if g['name']=='hands');hf=next((st['file'] for st in hands['states'] if st['file'] and 'bare' in st['file']),hands['states'][0]['file'])
 for pi,after,dx in [(0,False,-37.5),(0,True,-12.5),(1,False,12.5),(1,True,37.5)]:
  mesh(folder/'../common/head.smd',dx);mesh(folder/'upper_long.smd',dx)
  if hf:mesh(folder/hf,dx)
  if hair and hair['states'][0]['file']:mesh(folder/hair['states'][0]['file'],dx)
  path=folder/pants['states'][pi]['file'];mesh((A/path.relative_to(B)) if after else path,dx)
 target=Vector((0,0,36));cam=bpy.data.cameras.new('Same light 2 skirts before after');cam.type='ORTHO';cam.ortho_scale=114;ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=(0,-170,42);ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
 for name,loc,power,size in [('Key',(-40,-65,100),2.,65),('Fill',(50,-40,60),.7,65),('Rim',(0,35,85),.7,55)]:
  l=bpy.data.lights.new(name,'SUN');l.energy=power;l.angle=.15;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('LEG_REVIEW',ident,flush=True)
