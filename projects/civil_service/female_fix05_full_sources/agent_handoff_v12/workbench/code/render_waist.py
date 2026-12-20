from pathlib import Path
import bpy,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';A=R/'candidate';K=B;T=R/'decoded';T.mkdir(exist_ok=True);D=R/'belt_review';D.mkdir(exist_ok=True)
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
def mesh(path,dx,pose='rest'):
 assert pose=='rest'
 d=read_smd(path)
 selected_pose=os.environ.get('POSE','rest');posecoords=None;posednormals=None
 if selected_pose!='rest':
  from skinning import world
  targetbone='ValveBiped.Bip01_Spine' if selected_pose=='waist_bend' else 'ValveBiped.Bip01_Head1';head=next(i for i,(n,p) in d['nodes'].items() if n==targetbone);headnodes=set()
  for i in d['nodes']:
   j=i
   while j>=0 and j!=head:j=d['nodes'][j][1]
   if j==head:headnodes.add(i)
  vv=[v for mat,tr in d['triangles'] for v in tr];pp=np.array([list(map(float,v[1:4])) for v in vv]);nn=np.array([list(map(float,v[4:7])) for v in vv]);ww=np.array([sum(w for i,w in weights(v) if i in headnodes) for v in vv])[:,None];pivot=world(d)[targetbone][:3,3];angle=math.radians(25 if selected_pose=='waist_bend' else 35 if selected_pose=='head_turn' else 20);axis='X' if selected_pose=='waist_bend' else 'Z' if selected_pose=='head_turn' else 'Y';rot=np.array(Matrix.Rotation(angle,3,axis));posecoords=pp+( (pp-pivot)@rot.T+pivot-pp)*ww;posednormals=nn+(nn@rot.T-nn)*ww;posednormals/=np.maximum(np.linalg.norm(posednormals,axis=1)[:,None],1e-12)
 cursor=0;verts=[];normals=[];uv=[];faces=[];names=[];mis=[];a=globals().get('spin',0.);cs=math.cos(a);sn=math.sin(a)
 for name,tr in d['triangles']:
  if path.name=='upper_long.smd' and (max(float(v[3]) for v in tr)>46.3 or max(abs(float(v[1])) for v in tr)>10):
   cursor+=3;continue
  if name not in names:names.append(name)
  i=len(verts);faces.append((i,i+1,i+2));mis.append(names.index(name))
  for v in tr:
   x,y,z=map(float,v[1:4]);nx,ny,nz=map(float,v[4:7])
   if posecoords is not None:x,y,z=posecoords[cursor];nx,ny,nz=posednormals[cursor]
   cursor+=1;verts.append((x*cs-y*sn+dx,x*sn+y*cs,z));normals.append((nx*cs-ny*sn,nx*sn+ny*cs,nz));uv.append(tuple(map(float,v[7:9])))
 if not faces:return
 me=bpy.data.meshes.new(path.stem);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(o)
 for n in names:me.materials.append(mat(n))
 layer=me.uv_layers.new();layer.data.foreach_set('uv',[x for p in uv for x in p]);me.polygons.foreach_set('material_index',mis);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.normals_split_custom_set(normals)


dept=os.environ.get('DEPT','fg');spin=0;stage=os.environ.get('STAGE','before');mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department']==dept]
for m in mods:
 ident=m['model']
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 for view in os.environ.get('VIEWS','front,top').split(','):
  suffix='_'+os.environ['POSE'] if os.environ.get('POSE','rest')!='rest' else '';dest=D/f'{stage}_{ident}_{view}{suffix}{"_party" if dept=="party" else ""}.png'
  if dest.exists():continue
  K=B;qcpath=B/m['qc'];folder=qcpath.parent;mats={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()}
  bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.resolution_x=1280;s.render.resolution_y=420;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.18,.20,.23,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
  for hi,dx in enumerate([-27,-9,9,27]):
   mesh(folder/'upper_long.smd',dx);belt=folder/'belt.smd' if stage=='before' else R/os.environ.get('BELT_ROOT','belt_fitted')/'modelsrc'/ident/dept/'belt.smd';mesh(belt,dx)
   if hi:mesh(folder/'../common'/('holster_'+['','A','B','C'][hi]+'.smd'),dx)
  target=Vector((0,0,42.5));cam=bpy.data.cameras.new('Waist fit cutaway diagnostic');cam.type='ORTHO';cam.ortho_scale=72;ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=(0,-100,61) if view=='front' else (0,-.001,140);ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  for name,loc,power,size in [('Key',(-35,-50,90),85000,55),('Fill',(40,-15,60),55000,55),('Rim',(0,35,70),45000,40)]:
   l=bpy.data.lights.new(name,'AREA');l.energy=power;l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
  s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('WAIST_REVIEW',stage,ident,view,flush=True)
