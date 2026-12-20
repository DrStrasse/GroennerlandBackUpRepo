from pathlib import Path
import bpy,os,sys,json,math
from mathutils import Vector
P=Path(__file__).resolve().parent
src=(P/'render_headwear_dual.py').read_text().split('\ndept=')[0];exec(compile(src,'native_reference_helpers','exec'))
D=R/'short_base_reference_review';D.mkdir(exist_ok=True);models=json.loads((B/'MODELS.json').read_text());refs=['female_01','female_02','female_04','female_06','female_07']
for view in ['front','side','back','top']:
 bpy.ops.wm.read_factory_settings(use_empty=True);MESH_CACHE.clear();K=B;spin={'front':0,'side':math.pi/2,'back':math.pi,'top':0}[view]
 for ident,dx in zip(refs,[-24,-12,0,12,24]):
  m=next(m for m in models if m['model']==ident and m['department']=='fg');qcpath=B/m['qc'];mats={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()};mesh(qcpath.parent/'../common/head.smd',dx)
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=False;s.render.resolution_x=1800;s.render.resolution_y=500;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.18,.21,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.6
 target=Vector((0,0,64.6));direction=Vector((0,-1,.06)) if view!='top' else Vector((0,-.001,1));cam=bpy.data.cameras.new('Reference native heads01/02/04/06/07');cam.type='ORTHO';cam.ortho_scale=64;ob=bpy.data.objects.new('Reference camera',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=target+direction.normalized()*140;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
 for name,loc,power,size in [('Key',(-30,-55,100),70000,45),('Fill',(40,-20,80),40000,45),('Rim',(0,35,90),60000,40)]:
  light=bpy.data.lights.new(name,'AREA');light.energy=power;light.shape='DISK';light.size=size;ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.render.image_settings.file_format='PNG';s.render.filepath=str(D/f'references_{view}.png');bpy.ops.render.render(write_still=True);print('NATIVE_REFERENCE_RENDER',view,flush=True)
