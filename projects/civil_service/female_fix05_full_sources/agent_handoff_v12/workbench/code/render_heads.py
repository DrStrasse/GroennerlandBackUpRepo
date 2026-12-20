from pathlib import Path
import bpy,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';A=R/'candidate';K=B;T=R/'decoded';T.mkdir(exist_ok=True);D=R/'head_review';D.mkdir(exist_ok=True)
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
  head=next(i for i,(n,p) in d['nodes'].items() if n=='ValveBiped.Bip01_Head1');headnodes=set()
  for i in d['nodes']:
   j=i
   while j>=0 and j!=head:j=d['nodes'][j][1]
   if j==head:headnodes.add(i)
  vv=[v for mat,tr in d['triangles'] for v in tr];pp=np.array([list(map(float,v[1:4])) for v in vv]);nn=np.array([list(map(float,v[4:7])) for v in vv]);ww=np.array([sum(w for i,w in weights(v) if i in headnodes) for v in vv])[:,None];pivot=world(d)['ValveBiped.Bip01_Head1'][:3,3];angle=math.radians(35 if selected_pose=='head_turn' else 20);axis='Z' if selected_pose=='head_turn' else 'Y';rot=np.array(Matrix.Rotation(angle,3,axis));posecoords=pp+( (pp-pivot)@rot.T+pivot-pp)*ww;posednormals=nn+(nn@rot.T-nn)*ww;posednormals/=np.maximum(np.linalg.norm(posednormals,axis=1)[:,None],1e-12)
 cursor=0;verts=[];normals=[];uv=[];faces=[];names=[];mis=[];a=globals().get('spin',0.);cs=math.cos(a);sn=math.sin(a)
 for name,tr in d['triangles']:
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


dept=os.environ.get('DEPT','fg')
mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department']==dept];spin=0
bare=os.environ.get('BARE')=='1'
stage=os.environ.get('STAGE','before');model_filter=os.environ.get('MODELS','').split(',')
for m in mods:
 ident=m['model']
 if model_filter!=[''] and ident not in model_filter:continue
 for view in os.environ.get('VIEWS','front,side,back,top').split(','):
  dest=D/(stage+'_'+ident+'_'+view+('_'+dept if dept!='fg' else '')+('_'+os.environ['POSE'] if os.environ.get('POSE','rest')!='rest' else '')+('_bare' if bare else '')+('_hatonly' if os.environ.get('HATONLY') else '')+('_headset'+os.environ['HEADSET'] if os.environ.get('HEADSET') else '')+'.png')
  if dest.exists():continue
  bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('SAMPLES','10'));s.cycles.use_denoising=False;s.render.resolution_x=1280;s.render.resolution_y=480;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.18,.21,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.6
  spin={'front':0,'side':math.pi/2,'back':math.pi,'top':0}[view]
  for hatidx,dx in enumerate([-19.5,-6.5,6.5,19.5]):
   K=B;qcpath=K/m['qc'];folder=qcpath.parent
   mats={p.relative_to(K/'addon/materials').as_posix().lower():p for p in (K/'addon/materials').rglob('*') if p.is_file()}
   if not os.environ.get('HATONLY'):
    mesh(folder/'../common/head.smd',dx)
    if os.environ.get('HEADSET'):
     ag=next((g for g in m['bodygroups'] if g['name']=='Headset'),None)
     if ag and int(os.environ['HEADSET'])<len(ag['states']) and ag['states'][int(os.environ['HEADSET'])]['file']:mesh(folder/ag['states'][int(os.environ['HEADSET'])]['file'],dx)
   hair=next((g for g in m['bodygroups'] if g['name']=='Hair'),None)
   if hair and not bare:
    fname=hair['states'][0]['file']
    if stage!='before' and hatidx:
     candidate=R/(os.environ.get('HEAD_ROOT')+'/modelsrc' if os.environ.get('HEAD_ROOT') else 'head_trial_v4/modelsrc' if stage=='trial4' else 'head_trial_v3/modelsrc' if stage=='trial3' else 'head_trial_v2/modelsrc' if stage=='trial2' else 'head_trial/modelsrc')/ident/dept/f'fix05_hair_hat{hatidx}.smd'
     if candidate.exists():fname=str(candidate)
    if fname:mesh(folder/fname,dx)
   hats=next(g for g in m['bodygroups'] if g['name']=='headwear')
   if hatidx:mesh((folder if stage=='before' else R/(os.environ.get('HEAD_ROOT')+'/modelsrc' if os.environ.get('HEAD_ROOT') else 'head_trial_v4/modelsrc' if stage=='trial4' else 'head_trial_v3/modelsrc' if stage=='trial3' else 'head_trial_v2/modelsrc' if stage=='trial2' else 'head_trial/modelsrc')/ident/dept)/hats['states'][hatidx]['file'],dx)
  target=Vector((0,0,66.3));direction=Vector((0,-1,.06)) if view!='top' else Vector((0,-.001,1));cam=bpy.data.cameras.new('Head fitting review');cam.type='ORTHO';cam.ortho_scale=52;ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=target+direction.normalized()*140;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  for name,loc,power,size in [('Key',(-30,-55,100),70000,45),('Fill',(40,-20,80),40000,45),('Rim',(0,35,90),60000,40)]:
   l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
  s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('HEAD_REVIEW',stage,ident,view,flush=True)
