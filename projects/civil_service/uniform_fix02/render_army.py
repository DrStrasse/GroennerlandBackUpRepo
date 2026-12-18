from pathlib import Path
import bpy,sys,os,re,json,math
import numpy as np
from mathutils import Vector,Matrix
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix02');B=Path('/var/tmp/gr_uniform_fix01/candidate');A=R/'kit';K=B;T=R/'decoded';T.mkdir(exist_ok=True);D=P/'QA';D.mkdir(exist_ok=True)
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(P));from skinning import pose_matrices
qcpath=None;mats={};local_rotation=0
helper=(P.parent/'uniform_v04_modular/render_modular.py').read_text();section=helper[helper.index('def decode(p):'):helper.index('def mesh(')];section=section.replace("str(R/'decode_texture.py')",repr(str(P.parent/'uniform_v04_modular/decode_texture.py')));exec(compile(section,'material_helpers','exec'))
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
  if name not in names:names.append(name)
  face=[]
  for v in tr:
   po=np.array([*map(float,v[1:4]),1]);no=np.array(list(map(float,v[4:7])));pos=np.zeros(4);normal=np.zeros(3)
   for i,w in weights(v):pos+=Tpose[i]@po*w;normal+=Tpose[i][:3,:3]@no*w
   if local_rotation:
    rot=np.array([[0.,-1.,0.],[1.,0.,0.],[0.,0.,1.]]);center=np.array([-8.,0.,53.]);pos[:3]=center+rot@(pos[:3]-center);normal=rot@normal
   pos[0]+=dx;face.append(len(vs));vs.append(pos[:3].tolist());ns.append((normal/max(np.linalg.norm(normal),1e-10)).tolist());uv.append(tuple(map(float,v[7:9])))
  fs.append(face);mis.append(names.index(name))
 if not fs:return
 me=bpy.data.meshes.new(path.stem);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(o)
 for n in names:me.materials.append(mat(n))
 layer=me.uv_layers.new()
 for loop in me.loops:layer.data[loop.index].uv=uv[loop.vertex_index]
 for p,i in zip(me.polygons,mis):p.material_index=i;p.use_smooth=True
 me.normals_split_custom_set(ns)

def scene(name,ident,kind,pose='rest',view='front'):
 global qcpath,mats,K,local_rotation
 local_rotation=90 if kind=='band' else 0
 dest=D/(name+'.png')
 if dest.exists():return
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.resolution_x=1400;s.render.resolution_y=850;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.15,.18,.22,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
 if kind=='glasses':spacing=10;z=65;scale=21;dept='fg'
 elif kind=='band':spacing=17;z=53;scale=36;dept='fg'
 elif kind=='pogn':spacing=22;z=59;scale=46;dept='fg'
 elif kind=='army':spacing=48;z=35;scale=120;dept='army'
 else:spacing=25;z=47;scale=55;dept='party'
 for state,dx in [(B,-spacing/2),(A,spacing/2)]:
  K=state;mats={p.relative_to(K/'addon/materials').as_posix().lower():p for p in (K/'addon/materials').rglob('*') if p.is_file()};folder=K/'modelsrc'/ident/('fg' if kind=='army' and K==B else dept);qcpath=next(folder.glob('*.qc'))
  if kind=='glasses':
   files=['../common/head.smd','../common/gl_oval.smd']
   data=json.loads((folder/'BODYGROUPS.json').read_text());g=next((g for g in data['bodygroups'] if g['name'] in ['Hair','beret']),None)
   if g and g['states'][0]['file']:files.append(g['states'][0]['file'])
  elif kind=='band':files=['upper_long.smd','armband.smd']
  elif kind=='pogn':files=['upper_long.smd',f'native_f_epaulette_{grade}.smd' if K==B else f'project_f_rank_{grade:02d}.smd']
  elif kind=='army':
   meta=json.loads((folder/'BODYGROUPS.json').read_text());groups={g['name']:g['states'] for g in meta['bodygroups']};files=['../common/head.smd','upper_long.smd',groups['Pants'][3]['file'],groups['hands'][-1]['file'],groups['Epaulettes'][0]['file']]
   hair=next((g for g in meta['bodygroups'] if g['name'] in ['Hair','beret']),None)
   if hair and hair['states'][0]['file']:files.append(hair['states'][0]['file'])
  else:files=['upper_long.smd','finish_A.smd','band1.smd' if K==B else 'band2.smd','../common/head.smd']
  for f in files:mesh(folder/f,dx,pose)
 target=Vector((-8 if kind=='band' else 0,0,z));direction=Vector((0,-1,.08)) if view=='front' else Vector((-.68,-1,.08))
 if kind=='pogn':direction=Vector((0,-.5,1))
 cam=bpy.data.cameras.new('Review');cam.type='ORTHO';cam.ortho_scale=scale;o=bpy.data.objects.new('Review',cam);s.collection.objects.link(o);s.camera=o;o.location=target+direction.normalized()*140;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
 for name1,loc,power,size in [('Key',(-35,-55,95),65000,45),('Fill',(45,-20,75),40000,40),('Rim',(0,35,90),50000,40)]:
  l=bpy.data.lights.new(name1,'AREA');l.energy=power;l.shape='DISK';l.size=size;ob=bpy.data.objects.new(name1,l);s.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('FIX_RENDER',name,flush=True)
 if name=='female_rochelle_glasses_front':
  for im in bpy.data.images:
   if im.source=='FILE':im.pack()
  bpy.ops.wm.save_as_mainfile(filepath=str(R/'EYWEAR_REVIEW.blend'))


for ident in ['female_01','female_rochelle']:
 scene(ident+'_army_service_front',ident,'army')
print('ARMY_RENDER_COMPLETE',flush=True)
