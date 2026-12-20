from pathlib import Path
import bpy,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';A=R/'candidate';K=B;T=R/'decoded';T.mkdir(exist_ok=True);D=R/'full_pose_review';D.mkdir(exist_ok=True)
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

_source_mesh_cache={};_scene_mesh_cache={}
def mesh(path,dx,pose='rest'):
 key=(str(path),pose)
 if key in _scene_mesh_cache:
  o=bpy.data.objects.new(path.stem,_scene_mesh_cache[key]);bpy.context.collection.objects.link(o);o.location.x=dx;return
 if str(path) not in _source_mesh_cache:_source_mesh_cache[str(path)]=read_smd(path)
 d=_source_mesh_cache[str(path)]
 from diagnostic_poses import deform
 posecoords,posednormals=deform(d,pose,weights)
 cursor=0;verts=[];normals=[];uv=[];faces=[];names=[];mis=[];a=globals().get('spin',0.);cs=math.cos(a);sn=math.sin(a)
 for name,tr in d['triangles']:
  if name not in names:names.append(name)
  i=len(verts);faces.append((i,i+1,i+2));mis.append(names.index(name))
  for v in tr:
   x,y,z=map(float,v[1:4]);nx,ny,nz=map(float,v[4:7])
   if posecoords is not None:x,y,z=posecoords[cursor];nx,ny,nz=posednormals[cursor]
   cursor+=1;verts.append((x*cs-y*sn,x*sn+y*cs,z));normals.append((nx*cs-ny*sn,nx*sn+ny*cs,nz));uv.append(tuple(map(float,v[7:9])))
 if not faces:return
 me=bpy.data.meshes.new(path.stem);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(o);o.location.x=dx;_scene_mesh_cache[key]=me
 for n in names:me.materials.append(mat(n))
 layer=me.uv_layers.new();layer.data.foreach_set('uv',[x for p in uv for x in p]);me.polygons.foreach_set('material_index',mis);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.normals_split_custom_set(normals)


mods=[m for m in json.loads((A/'MODELS.json').read_text()) if m['department']==os.environ.get('DEPT','fg')];spin=0
for m in mods:
 ident=m['model'];dep=m['department'];_source_mesh_cache={}
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 for pose in os.environ.get('POSES','arms_forward,arms_up,crouch').split(','):
  dest=D/f'{ident}_{dep}_{pose}.png'
  if dest.exists():continue
  K=A;qcpath=A/m['qc'];folder=qcpath.parent;mats={p.relative_to(A/'addon/materials').as_posix().lower():p for p in (A/'addon/materials').rglob('*') if p.is_file()}
  bpy.ops.wm.read_factory_settings(use_empty=True);_scene_mesh_cache={};s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False;s.render.resolution_x=1440;s.render.resolution_y=1120;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.18,.20,.23,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
  hroot=R/('head_rochelle_tilt' if ident=='female_rochelle' else 'head_final')/'modelsrc'/ident/('party' if dep=='party' else 'fg')
  for hi,dx in enumerate([-33,-11,11,33]):
   mesh(folder/'../common/head.smd',dx,pose)
   for g in m['bodygroups']:
    name=g['name'];st=0
    if name=='headwear':
     if hi:mesh(hroot/['','hat_peaked.smd','hat_cap.smd','hat_beret.smd'][hi],dx,pose)
     continue
    if name=='Hair':
     f=hroot/f'fix05_hair_hat{hi}.smd' if hi else None
     if f and f.exists():mesh(f,dx,pose);continue
    if name=='belt':mesh(R/os.environ.get('BELT_ROOT','belt_accepted')/'modelsrc'/ident/('party' if dep=='party' else 'fg')/'belt.smd',dx,pose);continue
    if name=='holster':st=hi
    if name=='armband':st=min(1,len(g['states'])-1)
    if name=='Epaulettes':
     mesh(folder/'rank_approved_V04_blank.smd',dx,pose) if dep!='party' else None
     continue
    f=g['states'][st]['file']
    if f:mesh(folder/f,dx,pose)
  target=Vector((0,-1,39 if pose!='crouch' else 30));cam=bpy.data.cameras.new('Source skeleton pose diagnostic');cam.type='ORTHO';cam.ortho_scale=110;ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=target+Vector((0,-140,25));ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  for name,loc,power,size in [('Key',(-45,-65,110),130000,65),('Fill',(50,-20,85),90000,65),('Rim',(0,45,95),100000,60)]:
   l=bpy.data.lights.new(name,'AREA');l.energy=power;l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
  s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('FULL_SOURCE_POSE',ident,dep,pose,flush=True)
