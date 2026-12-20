from pathlib import Path
import bpy,os,sys,json,math,re
from mathutils import Vector
P=Path(__file__).resolve().parent
src=(P/'render_headwear_dual.py').read_text().split('\ndept=')[0];exec(compile(src,'short_base_render_helpers','exec'))
I=R/'short_base_v9';O=R/os.environ.get('SHORT_BASE_GEOMETRY_ROOT','short_base_v10');D=R/os.environ.get('SHORT_BASE_REVIEW_DIR','short_base_v10_review');D.mkdir(exist_ok=True);mods=json.loads((A/'MODELS.json').read_text());last=None
base_mat=mat
def mat(name):
 m=base_mat(name)
 if os.environ.get('SHOW_NORMALS','1')=='1' and '_v10_short_base' in name and not m.get('own_normal_loaded'):
  tex=mats.get(('models/gr/female_fix05/short_base_v10/'+name+'_n.vtf').lower())
  if tex:
   nt=m.node_tree;texnode=nt.nodes.new('ShaderNodeTexImage');texnode.image=bpy.data.images.load(str(decode(tex)),check_existing=True);texnode.image.colorspace_settings.name='Non-Color';normal=nt.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.55;nt.links.new(texnode.outputs['Color'],normal.inputs['Color']);nt.links.new(normal.outputs['Normal'],nt.nodes.get('Principled BSDF').inputs['Normal']);m['own_normal_loaded']=True
 return m
for ident in ['female_hawke','female_wraith']:
 m=next(m for m in mods if m['model']==ident and m['department']=='fg');folder=(A/m['qc']).parent;hg=next(g for g in m['bodygroups'] if g['name']=='Hair');override=D/(ident+'_review_materials.qc');override.write_text((A/m['qc']).read_text()+'\n$cdmaterials "models/gr/female_fix05/short_base_v9/"\n$cdmaterials "models/gr/female_fix05/short_base_v10/"\n')
 for view in os.environ.get('VIEWS','front,side,left,back,top,threequarter').split(','):
  dest=D/f'{ident}_{view}.png'
  if dest.exists():continue
  if last!=ident:bpy.ops.wm.read_factory_settings(use_empty=True);MESH_CACHE.clear();last=ident
  else:
   for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
  K=A;qcpath=override;mats={p.relative_to(A/'addon/materials').as_posix().lower():p for p in (A/'addon/materials').rglob('*') if p.is_file()}
  for root in [I,O]:mats.update({p.relative_to(root/'addon/materials').as_posix().lower():p for p in (root/'addon/materials').rglob('*') if p.is_file()})
  spin={'front':0,'side':math.pi/2,'left':-math.pi/2,'back':math.pi,'top':0,'threequarter':math.pi/4}[view]
  for col,dx in enumerate([-18,0,18]):
   mesh(folder/'../common/head.smd',dx)
   if col==0:mesh(I/'modelsrc'/ident/'common/fix05_short_hair_base.smd',dx)
   if col==1:mesh(O/'modelsrc'/ident/'common/fix05_short_hair_base.smd',dx)
   if col<2 and os.environ.get('WIRE_REVIEW')=='1':
    import struct
    root=I if col==0 else O;sd=read_smd(root/'modelsrc'/ident/'common/fix05_short_hair_base.smd');alpha_cache={};edges={}
    for material,tr in sd['triangles']:
     if material not in alpha_cache:
      if material.endswith('skull_skin'):alpha_cache[material]=None
      else:
       dr='short_base_v9' if col==0 else 'short_base_v10';raw=(root/'addon/materials/models/gr/female_fix05'/dr/(material+'.vtf')).read_bytes();tw,th=struct.unpack_from('<HH',raw,16);alpha_cache[material]=np.frombuffer(raw[-tw*th*4:],np.uint8).reshape(th,tw,4)[:,:,3]
     al=alpha_cache[material]
     for ei in range(3):
      aa,bb=tr[ei],tr[(ei+1)%3];uvw=(np.array(list(map(float,aa[7:9])))+np.array(list(map(float,bb[7:9]))))/2
      if al is not None and al[int(((1-uvw[1])%1)*al.shape[0])%al.shape[0],int((uvw[0]%1)*al.shape[1])%al.shape[1]]<107:continue
      pa=np.array(list(map(float,aa[1:4])));pb=np.array(list(map(float,bb[1:4])));key=tuple(sorted([tuple(np.round(pa,5)),tuple(np.round(pb,5))]));pa+=np.array(list(map(float,aa[4:7])))*.012;pb+=np.array(list(map(float,bb[4:7])))*.012;edges[key]=(pa,pb)
    wm=bpy.data.materials.get('Actual topology lines')
    if wm is None:
     wm=bpy.data.materials.new('Actual topology lines');wm.use_nodes=True;nt=wm.node_tree;nt.nodes.clear();em=nt.nodes.new('ShaderNodeEmission');em.inputs['Color'].default_value=(.004,.009,.014,1);end=nt.nodes.new('ShaderNodeOutputMaterial');nt.links.new(em.outputs[0],end.inputs['Surface'])
    cu=bpy.data.curves.new('Actual source triangle edges','CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=.0022;cu.bevel_resolution=0
    for pa,pb in edges.values():
     sp=cu.splines.new('POLY');sp.points.add(1);sp.points[0].co=(*pa,1);sp.points[1].co=(*pb,1)
    cu.materials.append(wm);wire=bpy.data.objects.new('True source topology without modifier miters',cu);bpy.context.collection.objects.link(wire);wire.location.x=dx;wire.rotation_euler.z=spin
   if col==2:mesh(folder/hg['states'][0]['file'],dx)
  s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.resolution_x=1600;s.render.resolution_y=620;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.18,.21,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.6
  target=Vector((0,0,64.6));direction=Vector((0,-1,.06)) if view!='top' else Vector((0,-.001,1));cam=bpy.data.cameras.new('V9 / refined V10 / original hairstyle');cam.type='ORTHO';cam.ortho_scale=54;ob=bpy.data.objects.new('Short base review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=target+direction.normalized()*140;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  for name,loc,power,size in [('Key',(-30,-55,100),70000,45),('Fill',(40,-20,80),40000,45),('Rim',(0,35,90),60000,40)]:
   light=bpy.data.lights.new(name,'AREA');light.energy=power;light.shape='DISK';light.size=size;ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('SHORT_BASE_V10_REVIEW',ident,view,flush=True)
