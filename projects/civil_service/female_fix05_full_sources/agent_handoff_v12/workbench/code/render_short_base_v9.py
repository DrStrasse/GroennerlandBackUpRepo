from pathlib import Path
import bpy,os,sys,json,math
from mathutils import Vector
P=Path(__file__).resolve().parent
src=(P/'render_headwear_dual.py').read_text().split('\ndept=')[0];exec(compile(src,'short_base_render_helpers','exec'))
O=R/'short_base_v9';D=R/os.environ.get('SHORT_BASE_REVIEW_DIR','short_base_v9_review');D.mkdir(exist_ok=True);mods=json.loads((A/'MODELS.json').read_text());last=None
for ident in ['female_hawke','female_wraith']:
 m=next(m for m in mods if m['model']==ident and m['department']=='fg');folder=(A/m['qc']).parent;hg=next(g for g in m['bodygroups'] if g['name']=='Hair');override=D/(ident+'_review_materials.qc');override.write_text((A/m['qc']).read_text()+'\n$cdmaterials "models/gr/female_fix05/short_base_v9/"\n')
 for view in os.environ.get('VIEWS','front,side,back,top,threequarter').split(','):
  dest=D/f'{ident}_{view}.png'
  if dest.exists():continue
  if last!=ident:bpy.ops.wm.read_factory_settings(use_empty=True);MESH_CACHE.clear();last=ident
  else:
   for ob in list(bpy.data.objects):bpy.data.objects.remove(ob,do_unlink=True)
  K=A;qcpath=override;mats={p.relative_to(A/'addon/materials').as_posix().lower():p for p in (A/'addon/materials').rglob('*') if p.is_file()};mats.update({p.relative_to(O/'addon/materials').as_posix().lower():p for p in (O/'addon/materials').rglob('*') if p.is_file()});spin={'front':0,'side':math.pi/2,'back':math.pi,'top':0,'threequarter':math.pi/4}[view]
  for col,dx in enumerate([-18,0,18]):
   mesh(folder/'../common/head.smd',dx)
   if col==0:mesh(folder/'../common/fix05_bare_scalp.smd',dx)
   if col==1:mesh(O/'modelsrc'/ident/'common/fix05_short_hair_base.smd',dx)
   if col==2:mesh(folder/hg['states'][0]['file'],dx)
  s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=16;s.cycles.use_denoising=False;s.render.resolution_x=1280;s.render.resolution_y=480;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.18,.21,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.6
  target=Vector((0,0,64.6));direction=Vector((0,-1,.06)) if view!='top' else Vector((0,-.001,1));cam=bpy.data.cameras.new('Rejected scalp / corrected short base / original external hairstyle');cam.type='ORTHO';cam.ortho_scale=54;ob=bpy.data.objects.new('Short base review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=target+direction.normalized()*140;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  for name,loc,power,size in [('Key',(-30,-55,100),70000,45),('Fill',(40,-20,80),40000,45),('Rim',(0,35,90),60000,40)]:
   light=bpy.data.lights.new(name,'AREA');light.energy=power;light.shape='DISK';light.size=size;ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
  s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('SHORT_BASE_REVIEW',ident,view,flush=True)
