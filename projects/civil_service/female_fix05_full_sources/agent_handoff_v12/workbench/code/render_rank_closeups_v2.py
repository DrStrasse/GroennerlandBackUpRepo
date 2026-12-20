from pathlib import Path
import bpy,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';A=R/'candidate';K=B;T=R/'decoded';T.mkdir(exist_ok=True);D=R/'rank_closeup_v2';D.mkdir(exist_ok=True)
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
 d=read_smd(path);Tpose=pose_matrices(d,pose);vs=[];ns=[];uv=[];fs=[];names=[];mis=[]
 for name,tr in d['triangles']:
  if np.mean([float(v[1]) for v in tr])<0:continue
  if name not in names:names.append(name)
  face=[]
  for v in tr:
   po=np.array([*map(float,v[1:4]),1]);no=np.array(list(map(float,v[4:7])));pos=np.zeros(4);normal=np.zeros(3)
   for i,w in weights(v):pos+=Tpose[i]@po*w;normal+=Tpose[i][:3,:3]@no*w
   if local_rotation:
    rot=np.array([[0.,-1.,0.],[1.,0.,0.],[0.,0.,1.]]);center=np.array([-8.,0.,53.]);pos[:3]=center+rot@(pos[:3]-center);normal=rot@normal
   pos[:3]+=offset
   pos[0]+=dx;face.append(len(vs));vs.append(pos[:3].tolist());ns.append((normal/max(np.linalg.norm(normal),1e-10)).tolist());uv.append(tuple(map(float,v[7:9])))
  fs.append(face);mis.append(names.index(name))
 if not fs:return
 me=bpy.data.meshes.new(path.stem);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(o)
 for n in names:me.materials.append(mat(n))
 layer=me.uv_layers.new()
 for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 for p,i in zip(me.polygons,mis):p.material_index=i;p.use_smooth=True
 me.normals_split_custom_set(ns)



K=B;mats={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()}
for grade in range(9,17):
 dest=D/f'donor_vs_female_rank_{grade:02d}.png'
 if dest.exists():continue
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.resolution_x=1200;s.render.resolution_y=500;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.12,.14,.17,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.5
 qcpath=R/'donor_FIX02/modelsrc/male_04/fg/civil_service_male_04_fg.qc';offset=np.array([-6.0825,-1.8301,-61.1287]);mesh(qcpath.parent/f'rank_{grade:02d}.smd',-3.4)
 qcpath=next((B/'modelsrc/female_01/fg').glob('*.qc'));offset=np.array([-5.3522,-1.2913,-58.6283]);mesh(R/'rank_trial_v2/modelsrc/female_01/fg'/f'project_f_rank_{grade:02d}.smd',3.4)
 target=Vector((0,0,0));cam=bpy.data.cameras.new('Donor left Female right closeup');cam.type='ORTHO';cam.ortho_scale=13;ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=(0,-20,80);ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
 for name,loc,power,size in [('Key',(-8,-10,15),3500,6),('Fill',(8,5,10),1500,8)]:
  l=bpy.data.lights.new(name,'AREA');l.energy=power;l.size=size;o=bpy.data.objects.new(name,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('RANK_CLOSEUP',grade,flush=True)
