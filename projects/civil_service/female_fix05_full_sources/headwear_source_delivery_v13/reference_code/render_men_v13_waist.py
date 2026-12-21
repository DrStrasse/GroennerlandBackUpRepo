"""Read-only male belt/holster visual audit. Cropping is render-only, never source geometry.
Columns: belt only, original holster, A, B, C. Rows: side and back. No asset writes.
"""
from pathlib import Path
import bpy,os,sys,json,math,copy
import numpy as np
from mathutils import Vector
P=Path(__file__).resolve().parent;code=(P/'render_headwear_dual.py').read_text().split('\ndept=')[0].replace("R=Path('/var/tmp/gr_female_fix05')","R=Path('/var/tmp/gr_pack_v13')").replace("B=R/'baseline_FIX04'","B=R/'women_published_V12'");exec(compile(code,'male_readonly_material_helpers','exec'));M=R/'men_readonly_sources';D=R/'men_readonly_review';D.mkdir(exist_ok=True);sys.path.insert(0,str(P.parent/'uniform_fix02'));from diagnostic_poses import deform
mods=[m for m in json.loads((M/'MODELS.json').read_text()) if m['department']=='fg'];meshcache={};spin=0;dz=0

def add(path,dx,body,pose):
 key=(str(path),pose)
 if key not in meshcache:
  d=read_smd(path);ids={n:i for i,(n,pa) in body['nodes'].items()};d=copy.deepcopy(d)
  for ma,tr in d['triangles']:
   for v in tr:
    w=weights(v);remap=[(ids[d['nodes'][bi][0]],bw) for bi,bw in w];v[0]=str(remap[0][0]);v[9:]=[str(len(remap))]+[x for bi,bw in remap for x in [str(bi),str(bw)]]
  d['nodes']=body['nodes'];d['frames']=body['frames'];pp,nn=deform(d,pose,weights);verts=[];uv=[];norm=[];faces=[];names=[];mis=[];j=0
  for name,tr in d['triangles']:
   orig=np.array([list(map(float,v[1:4])) for v in tr]);idx=j;j+=3
   if orig[:,2].max()<32 or orig[:,2].min()>49:continue
   if name not in names:names.append(name)
   start=len(verts);faces.append((start,start+1,start+2));mis.append(names.index(name))
   for k,v in enumerate(tr):verts.append(pp[idx+k]);norm.append(nn[idx+k]);uv.append(tuple(map(float,v[7:9])))
  me=bpy.data.meshes.new(Path(path).stem);me.from_pydata(verts,[],faces);me.update();layer=me.uv_layers.new();layer.data.foreach_set('uv',[x for t in uv for x in t]);me.polygons.foreach_set('material_index',mis);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.normals_split_custom_set(norm)
  for name in names:me.materials.append(mat(name))
  meshcache[key]=me
 ob=bpy.data.objects.new(Path(path).stem,meshcache[key]);bpy.context.collection.objects.link(ob);ob.location=(dx,0,dz);ob.rotation_euler.z=spin
for m in mods:
 f=(M/m['qc']).parent;body=read_smd(f/'upper_long.smd');lower=next(g for g in m['bodygroups'] if g['name']=='lowerbody')['states'][0]['file'];hg=next(g for g in m['bodygroups'] if g['name']=='holster')
 for pose in ['rest','crouch']:
  dest=D/f"{m['model']}_{pose}.png"
  if dest.exists():continue
  bpy.ops.wm.read_factory_settings(use_empty=True);meshcache={};K=M;qcpath=M/m['qc'];mats={p.relative_to(M/'addon/materials').as_posix().lower():p for p in (M/'addon/materials').rglob('*') if p.is_file()}
  for row in range(2):
   spin=math.pi/2 if row==0 else math.pi;dz=-17*row
   for state,dx in enumerate([-36.,-18.,0.,18.,36.]):
    add(f/'upper_long.smd',dx,body,pose);add(f/lower,dx,body,pose);add(f/'belt.smd',dx,body,pose)
    if state:add(f/hg['states'][state]['file'],dx,body,pose)
  s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False;s.render.resolution_x=2000;s.render.resolution_y=1100;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.17,.19,.22,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.7;target=Vector((0,0,32 if pose=='rest' else 24));cam=bpy.data.cameras.new('Male readonly waist placement');cam.type='ORTHO';cam.ortho_scale=100;ob=bpy.data.objects.new('Audit',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=target+Vector((0,-150,12));ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  for name,loc,energy in [('Key',(-40,-60,100),150000),('Fill',(50,-20,70),90000),('Rim',(0,45,70),90000)]:
   light=bpy.data.lights.new(name,'AREA');light.energy=energy;light.size=60;ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('MALE_READONLY_WAIST',m['model'],pose,flush=True)
