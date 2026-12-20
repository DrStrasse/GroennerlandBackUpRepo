from pathlib import Path
import bpy,sys,json,math,re,struct,io,os
from mathutils import Vector,Matrix

R=Path(__file__).resolve().parent;K=R/'kit';V=Path('/var/tmp/gr_uniform_v04');sys.path.insert(0,str(V/'source'));from smd_io_v26 import read_smd
T=R/'decoded';T.mkdir(exist_ok=True);P=K/'visuals';P.mkdir(exist_ok=True);meta=json.loads(Path('/var/tmp/gr_compile_v04/kit/MATERIAL_TRANSLATION.json').read_text());qcpath=None
mats={p.relative_to(K/'addon/materials').as_posix().lower():p for p in (K/'addon/materials').rglob('*') if p.is_file()}
def decode(p):
 import subprocess,hashlib
 dst=T/(hashlib.sha256(str(p).encode()).hexdigest()[:24]+'.png')
 if not dst.exists():subprocess.run(['/usr/local/bin/python',str(R/'decode_texture.py'),str(p),str(dst)],check=True)
 return dst

def mat(n):
 global qcpath
 key=str(qcpath)+'_'+n;m=bpy.data.materials.get(key)
 if m:return m
 m=bpy.data.materials.new(key);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Roughness'].default_value=.78
 cds=[c.replace('\\','/').strip('/') for c in re.findall(r'\$cdmaterials\s+"([^"]+)"',qcpath.read_text())];vm=next((mats[(cd+'/'+n+'.vmt').lower()] for cd in cds if (cd+'/'+n+'.vmt').lower() in mats),None)
 assert vm,(qcpath,n)
 s=vm.read_text(errors='replace');incs=re.findall(r'"?include"?\s+"([^"]+)"',s,re.I)
 if incs:
  for inc in incs:s=mats[inc.lower()].read_text()+'\n'+s
 v=re.findall(r'"?\$basetexture"?\s+"([^"]+)"',s,re.I)
 if v:
  tex=mats.get(v[-1].replace('\\','/').lower()+'.vtf')
  if tex:
   node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(decode(tex)),check_existing=True);node.image.alpha_mode='NONE';m.node_tree.links.new(node.outputs['Color'],p.inputs['Base Color'])
   if re.search(r'\$alphatest"?\s+"?1',s):node.image.alpha_mode='STRAIGHT';m.node_tree.links.new(node.outputs['Alpha'],p.inputs['Alpha']);m.surface_render_method='DITHERED'
  else:p.inputs['Base Color'].default_value=(.25,.3,.28,1)
 else:p.inputs['Base Color'].default_value=(.3,.33,.31,1)
 if n=='gl_lens':p.inputs['Base Color'].default_value=(.16,.22,.22,1);p.inputs['Alpha'].default_value=.18;m.surface_render_method='DITHERED'
 if 'iris' in n:p.inputs['Base Color'].default_value=(.15,.22,.2,1)
 return m

def mesh(path,dx,dy=0,ang=.22):
 d=read_smd(path);vs=[];ns=[];uv=[];fs=[];mn=[];mi=[];rot=Matrix.Rotation(ang,4,'Z')
 for n,tr in d['triangles']:
  if n not in mn:mn.append(n)
  face=[]
  for v in tr:
   pt=rot@Vector(tuple(map(float,v[1:4])));pt+=Vector((dx,dy,0));no=rot.to_3x3()@Vector(tuple(map(float,v[4:7])));face.append(len(vs));vs.append(pt);ns.append(no);uv.append(tuple(map(float,v[7:9])))
  fs.append(face);mi.append(mn.index(n))
 if not fs:return
 me=bpy.data.meshes.new(path.stem);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(path.stem,me);bpy.context.collection.objects.link(o)
 for n in mn:me.materials.append(mat(n))
 u=me.uv_layers.new()
 for l in me.loops:u.data[l.index].uv=uv[l.vertex_index]
 for po,i in zip(me.polygons,mi):po.material_index=i;po.use_smooth=True
 me.normals_split_custom_set(ns)

def scene(name,people,z,scale,res=(1600,800),elevation=8):
 global qcpath
 if (P/(name+'.png')).exists():return
 bpy.ops.wm.read_factory_settings(use_empty=True);s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.resolution_x=res[0];s.render.resolution_y=res[1];s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.2,.23,.26,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.65
 for qc,files,dx in people:
  qcpath=qc
  for p in files:mesh(qc.parent/p,dx)
 target=Vector((0,0,z));cam=bpy.data.cameras.new('Review');ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=(0,-170,z+elevation);ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler();cam.type='ORTHO';cam.ortho_scale=scale
 for name1,loc,power,size in [('Key',(-40,-55,110),85000,50),('Fill',(45,-30,90),55000,45),('Rim',(5,35,95),70000,40)]:
  l=bpy.data.lights.new(name1,'AREA');l.energy=power;l.shape='DISK';l.size=size;o=bpy.data.objects.new(name1,l);s.collection.objects.link(o);o.location=loc;o.rotation_euler=(target-o.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.render.filepath=str(P/(name+'.png'));bpy.ops.render.render(write_still=True);print('RENDERED',name,flush=True)
ident=os.environ.get('MODEL','male_04');D=K/'modelsrc'/ident;female=ident.startswith('female');Q=lambda dep:D/dep/('civil_service_'+ident+'_'+dep+'.qc')
if not female:
 q=Q('fg');base=['../common/head.smd','upper_long.smd','lo_sh_std.smd','hand_glove.smd','armband.smd']
 scene(ident+'_ranks_00_01_16',[(q,base+[f'rank_{i:02d}.smd'],dx) for i,dx in zip([0,1,16],[-29,0,29])],59.5,88,(1800,600))
 scene(ident+'_ranks_00_01_16_TOP',[(q,['upper_long.smd',f'rank_{i:02d}.smd'],dx) for i,dx in zip([0,1,16],[-24,0,24])],61.5,73,(1800,650),elevation=130)
 scene(ident+'_glasses_none_oval_round_dark',[(q,['../common/head.smd']+(['../common/gl_'+kind+'.smd'] if kind else []),dx) for kind,dx in zip([None,'oval','round','dark'],[-18,-6,6,18])],68.5,49,(1800,600))
 files=['lo_'+kind+'_'+g+'.smd' for kind in ['sh','jb','cb'] for g in ['std','off','gen']]
 scene(ident+'_footwear_9',[(q,[f],(i-4)*15) for i,f in enumerate(files)],21,148,(2000,700))
 scene(ident+'_uniform_short_long',[(q,[f'upper_{k}.smd','../common/head.smd','lo_sh_std.smd','hand_glove.smd','rank_00.smd','armband.smd'],dx) for k,dx in zip(['short','long'],[-26,26])],36,108,(1300,1000))
else:
 q=Q('fg');m=json.loads((q.parent/'BODYGROUPS.json').read_text());g={x['name']:x['states'] for x in m['bodygroups']};p=g['Pants'];base=['../common/head.smd','upper_long.smd','armband.smd',g['hands'][1]['file']]
 scene(ident+'_lowerbody_4',[(q,base+[st['file']],(i-1.5)*43) for i,st in enumerate(p)],34,180,(1800,850))
 scene(ident+'_epaulettes',[(q,base+[st['file']] if st['file'] else base,(i-(len(g['Epaulettes'])-1)/2)*36) for i,st in enumerate(g['Epaulettes'])],57,36*len(g['Epaulettes']),(1800,650))
print('MODULAR_RENDER_COMPLETE',ident,flush=True)
