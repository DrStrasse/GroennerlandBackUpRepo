"""Per-owner hats, before/after, base/external-hair roles. Actual source mesh renders.
Read-only original heads/hair, with original QC iris projection for preview fidelity.
"""
from pathlib import Path
import bpy,os,sys,json,re,math
import numpy as np
from mathutils import Vector
P=Path(__file__).resolve().parent;prefix=(P/'render_headwear_dual.py').read_text().split('\ndept=')[0].replace("R=Path('/var/tmp/gr_female_fix05')","R=Path('/var/tmp/gr_pack_v13')").replace("B=R/'baseline_FIX04'","B=R/'women_published_V12'").replace("A=R/'candidate'","A=R/'women_candidate'");exec(compile(prefix,'v13_material_and_mesh_helpers','exec'))
D=R/os.environ.get('REVIEW_DIR','headwear_before');D.mkdir(exist_ok=True);HEAD=R/os.environ.get('HEAD_ROOT','women_published_V12');mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department']==os.environ.get('DEPT','fg')];base_material=mat;source_mesh=mesh;EYES={};ROW_OFFSET=Vector((0,0,0))
def mat(name):
 m=base_material(name)
 if m.get('v13_preview_done'):return m
 nt=m.node_tree;bs=nt.nodes.get('Principled BSDF');vm=None
 for cd in re.findall(r'\$cdmaterials\s+"([^"]+)"',qcpath.read_text()):
  key=(cd.replace('\\','/').strip('/')+'/'+name+'.vmt').lower()
  if key in mats:vm=mats[key];break
 if vm:
  text=vm.read_text(errors='replace');iris=re.search(r'\$iris"?\s+"([^"\r\n]+)"',text,re.I)
  if iris:
   key=iris[1].replace('\\','/').lower()+'.vtf';tex=mats.get(key)
   if tex:
    node=nt.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(decode(tex)),check_existing=True);node.image.alpha_mode='NONE';nt.links.new(node.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.28
  if re.search(r'\$translucent"?\s+"?1',text,re.I):
   node=next((n for n in nt.nodes if n.type=='TEX_IMAGE'),None)
   if node:node.image.alpha_mode='STRAIGHT';nt.links.new(node.outputs['Alpha'],bs.inputs['Alpha']);m.surface_render_method='DITHERED'
 if os.environ.get('FAST_REVIEW')=='1':
  colorlink=next((l for l in nt.links if l.to_node==bs and l.to_socket.name=='Base Color'),None);alphalink=next((l for l in nt.links if l.to_node==bs and l.to_socket.name=='Alpha'),None);em=nt.nodes.new('ShaderNodeEmission');geo=nt.nodes.new('ShaderNodeNewGeometry');dot=nt.nodes.new('ShaderNodeVectorMath');dot.operation='DOT_PRODUCT';dot.inputs[1].default_value=(.2,-.45,.86);nt.links.new(geo.outputs['Normal'],dot.inputs[0]);value=nt.nodes.new('ShaderNodeMath');value.operation='MULTIPLY_ADD';value.inputs[1].default_value=.4;value.inputs[2].default_value=.6;nt.links.new(dot.outputs['Value'],value.inputs[0]);mix=nt.nodes.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1.;mix.inputs[1].default_value=bs.inputs['Base Color'].default_value;nt.links.new(value.outputs[0],mix.inputs[2])
  if colorlink:nt.links.new(colorlink.from_socket,mix.inputs[1])
  nt.links.new(mix.outputs[0],em.inputs['Color']);output=nt.nodes.get('Material Output')
  if alphalink:
   trans=nt.nodes.new('ShaderNodeBsdfTransparent');blend=nt.nodes.new('ShaderNodeMixShader');nt.links.new(alphalink.from_socket,blend.inputs[0]);nt.links.new(trans.outputs[0],blend.inputs[1]);nt.links.new(em.outputs[0],blend.inputs[2]);nt.links.new(blend.outputs[0],output.inputs['Surface'])
  else:nt.links.new(em.outputs[0],output.inputs['Surface'])
 m['v13_preview_done']=True;return m

def mesh(path,dx,pose='rest'):
 source_mesh(path,dx,pose);ob=list(bpy.context.collection.objects)[-1];ob.location+=ROW_OFFSET
 if Path(path).name!='head.smd':return
 me=ob.data
 if me.get('v13_original_iris_projection'):return
 original=[list(map(float,v[1:4])) for ma,tr in read_smd(path)['triangles'] for v in tr]
 for poly in me.polygons:
  mname=me.materials[poly.material_index].name;eye=next((v for k,v in EYES.items() if mname.endswith('_'+k)),None)
  if eye is None:continue
  cx,cz,diam=eye
  for li in poly.loop_indices:
   co=original[me.loops[li].vertex_index];me.uv_layers.active.data[li].uv=((co[0]-cx)/diam+.5,(co[2]-cz)/diam+.5)
 me['v13_original_iris_projection']=True
for m in mods:
 ident=m['model'];dept=m['department']
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 qcpath=B/m['qc'];folder=qcpath.parent;EYES={}
 for match in re.finditer(r'eyeball\s+"[^"]+"\s+"[^"]+"\s+([-\d.eE]+)\s+([-\d.eE]+)\s+([-\d.eE]+)\s+"([^"]+)"\s+([-\d.eE]+)',qcpath.read_text(),re.I):EYES[match[4]]=(float(match[1]),float(match[3]),float(match[5]))
 hair=next((g for g in m['bodygroups'] if g['name']=='Hair'),None);external=hair is not None and hair['states'][0]['file'] is not None;hatgroup=next(g for g in m['bodygroups'] if g['name']=='headwear')
 for view in os.environ.get('VIEWS','front,side').split(','):
  dest=D/(f'{ident}_{dept}_{view}'+('.jpg' if os.environ.get('FAST_REVIEW')=='1' else '.png'))
  if dest.exists():continue
  bpy.ops.wm.read_factory_settings(use_empty=True);MESH_CACHE.clear();K=B;mats={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()};spin={'front':0,'side':math.pi/2,'back':math.pi,'top':0}[view]
  for row in range(2):
   ROW_OFFSET=Vector((0,9 if row==0 else -9,0)) if view=='top' else Vector((0,0,-14*row))
   for hi,dx in enumerate([-24.,-8.,8.,24.] if ident=='female_rochelle' else [-18.,-6.,6.,18.]):
    mesh(folder/'../common/head.smd',dx)
    if row==0 and ident=='female_hawke':mesh(folder/'../common/fix05_bare_scalp.smd',dx)
    if row==1 and external:
     path=folder/hair['states'][0]['file']
     if hi:
      candidate=HEAD/'modelsrc'/ident/dept/f'fix05_hair_hat{hi}.smd';path=candidate if candidate.exists() else folder/hair['states'][hi+3]['file']
     mesh(path,dx)
    if hi:
     state=hi+3 if row else hi;fn=hatgroup['states'][state]['file'];path=HEAD/'modelsrc'/ident/dept/fn;assert path.is_file(),path;mesh(path,dx)
  s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('SAMPLES','8'));s.cycles.use_denoising=False;s.render.resolution_x=1600;s.render.resolution_y=1100;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.18,.21,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.6
  target=Vector((0,0,64.6 if view=='top' else 57.5));direction=Vector((0,-.001,1)) if view=='top' else Vector((0,-1,.055));cam=bpy.data.cameras.new('Owner-specific headwear role review');cam.type='ORTHO';cam.ortho_scale=68. if ident=='female_rochelle' else 54.;ob=bpy.data.objects.new('Review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=target+direction.normalized()*140;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  for name,loc,power,size in [('Key',(-30,-55,100),70000,45),('Fill',(40,-20,80),40000,45),('Rim',(0,35,90),60000,40)]:
   light=bpy.data.lights.new(name,'AREA');light.energy=power;light.shape='DISK';light.size=size;ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  s.view_settings.view_transform='AgX'
  if os.environ.get('FAST_REVIEW')=='1':s.cycles.max_bounces=0;s.cycles.transparent_max_bounces=8;s.render.resolution_x=1280;s.render.resolution_y=880;s.render.image_settings.file_format='JPEG';s.render.image_settings.color_mode='RGB';s.render.image_settings.quality=92;s.view_settings.view_transform='Standard'
  s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('HEADWEAR_V13_VIEW',ident,dept,view,'external',external,flush=True)
