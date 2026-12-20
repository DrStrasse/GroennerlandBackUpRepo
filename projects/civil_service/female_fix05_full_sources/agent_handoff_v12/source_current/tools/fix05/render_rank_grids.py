from pathlib import Path
import bpy,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';A=R/'candidate';K=B;T=R/'decoded';T.mkdir(exist_ok=True);D=R/'rank_grid_review';D.mkdir(exist_ok=True)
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

def mesh(path,dx,pose='rest'):
 assert pose=='rest'
 d=read_smd(path)
 posecoords=None;posednormals=None
 cursor=0;verts=[];normals=[];uv=[];faces=[];names=[];mis=[];a=globals().get('spin',0.);cs=math.cos(a);sn=math.sin(a)
 for name,tr in d['triangles']:
  if path.name=='upper_long.smd' and (max(float(v[3]) for v in tr)<56.2 or min(float(v[3]) for v in tr)>62.6 or sum(abs(float(v[1])) for v in tr)/3<2.8):cursor+=3;continue
  if name not in names:names.append(name)
  i=len(verts);faces.append((i,i+1,i+2));mis.append(names.index(name))
  for v in tr:
   x,y,z=map(float,v[1:4]);nx,ny,nz=map(float,v[4:7])
   if posecoords is not None:x,y,z=posecoords[cursor];nx,ny,nz=posednormals[cursor]
   cursor+=1;verts.append((x*cs-y*sn+dx,x*sn+y*cs+tile_y,z));normals.append((nx*cs-ny*sn,nx*sn+ny*cs,nz));uv.append(tuple(map(float,v[7:9])))
 if not faces:return
 me=bpy.data.meshes.new(path.stem);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(o)
 for n in names:me.materials.append(mat(n))
 layer=me.uv_layers.new();layer.data.foreach_set('uv',[x for p in uv for x in p]);me.polygons.foreach_set('material_index',mis);me.polygons.foreach_set('use_smooth',[True]*len(faces));me.normals_split_custom_set(normals)


mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department'] in os.environ.get('DEPTS','fg,army').split(',')];spin=0;tile_y=0
for m in mods:
 ident=m['model'];dep=m['department']
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 dest=D/f'{ident}_{dep}_all17_both_shoulders.png'
 if dest.exists():continue
 K=B;qcpath=B/m['qc'];folder=qcpath.parent;mats={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()}
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=8;s.cycles.use_denoising=False;s.render.resolution_x=1920;s.render.resolution_y=1200;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.12,.14,.17,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
 for grade in range(17):
  dx=(grade%6-2.5)*21;tile_y=(1-grade//6)*21
  mesh(folder/'upper_long.smd',dx);mesh(R/'rank_accepted/modelsrc'/ident/dep/f'project_f_rank_{grade:02d}.smd',dx)
  t=bpy.data.curves.new('Grade','FONT');t.body=f'{grade:02d}';t.size=2.3;t.extrude=0;o=bpy.data.objects.new(f'Grade {grade:02d}',t);s.collection.objects.link(o);o.location=(dx-8,tile_y-6,63)
  mt=bpy.data.materials.get('Label white')
  if not mt:mt=bpy.data.materials.new('Label white');mt.diffuse_color=(.9,.92,.94,1)
  t.materials.append(mt)
 target=Vector((0,0,59));cam=bpy.data.cameras.new('All17 both shoulders source diagnostic');cam.type='ORTHO';cam.ortho_scale=128;ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=(0,0,300);ob.rotation_euler=(0,0,0)
 for name,loc,power,size in [('Key',(-55,-60,135),130000,50),('Fill',(65,30,120),60000,65)]:
  l=bpy.data.lights.new(name,'AREA');l.energy=power;l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('RANK_GRID_ALL17_BOTH_SHOULDERS',ident,dep,flush=True)
