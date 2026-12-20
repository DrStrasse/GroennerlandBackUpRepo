from pathlib import Path
import bpy,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';A=R/'candidate';K=B;T=R/'decoded';T.mkdir(exist_ok=True);D=R/'head_dual_review';D.mkdir(exist_ok=True)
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

# Reuse native local-space mesh data across all four camera directions for each owner.
MESH_CACHE={}
def mesh(path,dx,pose='rest'):
 pose=os.environ.get('POSE',pose)
 key=(str(path),pose)
 if key not in MESH_CACHE:
  d=read_smd(path)
  if pose!='rest':
   from diagnostic_poses import deform
   pp,nn=deform(d,pose,weights)
   for j,v in enumerate(v for _,tr in d['triangles'] for v in tr):v[1:7]=[str(x) for x in (*pp[j],*nn[j])]
  verts=[];normals=[];uv=[];faces=[];names=[];mis=[]
  for name,tr in d['triangles']:
   if name not in names:names.append(name)
   i=len(verts);faces.append((i,i+1,i+2));mis.append(names.index(name))
   for v in tr:verts.append(tuple(map(float,v[1:4])));normals.append(tuple(map(float,v[4:7])));uv.append(tuple(map(float,v[7:9])))
  if not faces:return
  me=bpy.data.meshes.new(path.stem);me.from_pydata(verts,[],faces);me.update()
  for n in names:me.materials.append(mat(n))
  layer=me.uv_layers.new();layer.data.foreach_set('uv',[x for p in uv for x in p]);me.polygons.foreach_set('material_index',mis);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.normals_split_custom_set(normals);MESH_CACHE[key]=me
 o=bpy.data.objects.new(path.stem,MESH_CACHE[key]);bpy.context.collection.objects.link(o);o.location.x=dx;o.rotation_euler.z=globals().get('spin',0.)


dept=os.environ.get('DEPT','fg')
mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department']==dept];spin=0
last_ident=None
bare=os.environ.get('FIT_ROLE','base')=='base'
stage=os.environ.get('STAGE','dual_v1_'+os.environ.get('FIT_ROLE','base'));model_filter=os.environ.get('MODELS','').split(',')
for m in mods:
 ident=m['model']
 if model_filter!=[''] and ident not in model_filter:continue
 for view in os.environ.get('VIEWS','front,side,back,top').split(','):
  dest=D/(stage+'_'+ident+'_'+view+('_'+dept if dept!='fg' else '')+('_'+os.environ['POSE'] if os.environ.get('POSE','rest')!='rest' else '')+('_bare' if bare else '')+('_hatonly' if os.environ.get('HATONLY') else '')+('_headset'+os.environ['HEADSET'] if os.environ.get('HEADSET') else '')+'.png')
  if dest.exists():continue
  if last_ident!=ident:
   bpy.ops.wm.read_factory_settings(use_empty=True);MESH_CACHE.clear();last_ident=ident
  else:
   for obj in list(bpy.data.objects):bpy.data.objects.remove(obj,do_unlink=True)
  s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('SAMPLES','10'));s.cycles.use_denoising=False;s.render.resolution_x=960;s.render.resolution_y=360;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.18,.21,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.6
  spin={'front':0,'side':math.pi/2,'back':math.pi,'top':0}[view]
  for hatidx,dx in enumerate([-19.5,-6.5,6.5,19.5]):
   K=B;qcpath=K/m['qc'];folder=qcpath.parent
   mats={p.relative_to(K/'addon/materials').as_posix().lower():p for p in (K/'addon/materials').rglob('*') if p.is_file()}
   scalp_root=R/os.environ.get('BARE_COMPONENT_ROOT','scalp_sources');scalp=scalp_root/'modelsrc'/ident/'common'/os.environ.get('BARE_COMPONENT_FILE','fix05_bare_scalp.smd')
   if bare and scalp.exists():
    override=D/(ident+'_'+dept+'_scalp_materials.qc')
    override.write_text(qcpath.read_text()+'\n$cdmaterials "'+os.environ.get('BARE_COMPONENT_MATERIAL_DIR','models/gr/female_fix05/scalps/')+'"\n')
    qcpath=override;mats.update({p.relative_to(scalp_root/'addon/materials').as_posix().lower():p for p in (scalp_root/'addon/materials').rglob('*') if p.is_file()})
   if not os.environ.get('HATONLY'):
    mesh(folder/'../common/head.smd',dx)
    if bare and scalp.exists():mesh(scalp,dx)
    if os.environ.get('HEADSET'):
     ag=next((g for g in m['bodygroups'] if g['name']=='Headset'),None)
     if ag and int(os.environ['HEADSET'])<len(ag['states']) and ag['states'][int(os.environ['HEADSET'])]['file']:mesh(folder/ag['states'][int(os.environ['HEADSET'])]['file'],dx)
   hair=next((g for g in m['bodygroups'] if g['name']=='Hair'),None)
   if hair and not bare:
    fname=hair['states'][0]['file']
    if stage!='before' and hatidx:
     candidate=R/(os.environ.get('HEAD_ROOT','head_dual_v1')+'/modelsrc' if os.environ.get('HEAD_ROOT','head_dual_v1') else 'head_trial_v4/modelsrc' if stage=='trial4' else 'head_trial_v3/modelsrc' if stage=='trial3' else 'head_trial_v2/modelsrc' if stage=='trial2' else 'head_trial/modelsrc')/ident/dept/f'fix05_hair_hat{hatidx}.smd'
     if candidate.exists():fname=str(candidate)
    if fname:mesh(folder/fname,dx)
   hats=next(g for g in m['bodygroups'] if g['name']=='headwear')
   if hatidx:
    fn=hats['states'][hatidx]['file']
    if os.environ.get('FIT_ROLE','base')=='hair':fn=fn.replace('.smd','_hair.smd')
    mesh(R/os.environ.get('HEAD_ROOT','head_dual_v1')/'modelsrc'/ident/dept/fn,dx)
  target=Vector((0,0,66.3));direction=Vector((0,-1,.06)) if view!='top' else Vector((0,-.001,1));cam=bpy.data.cameras.new('Head fitting review');cam.type='ORTHO';cam.ortho_scale=52;ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=target+direction.normalized()*140;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  for name,loc,power,size in [('Key',(-30,-55,100),70000,45),('Fill',(40,-20,80),40000,45),('Rim',(0,35,90),60000,40)]:
   l=bpy.data.lights.new(name,'AREA');l.energy=power;l.shape='DISK';l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
  s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('HEAD_REVIEW',stage,ident,view,flush=True)
