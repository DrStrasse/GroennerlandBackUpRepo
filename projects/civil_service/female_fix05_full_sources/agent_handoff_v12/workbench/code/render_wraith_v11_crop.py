"""Actual mesh previews, same native face/lighting for rejected V10 and Wraith-only V11.
EyeRefract preview uses the ORIGINAL iris-blue asset projected from ORIGINAL QC eye centres.
This corrects an old white-eye preview limitation; no eye/face asset is changed.
"""
from pathlib import Path
import bpy,sys,os,json,re,math
import numpy as np
from mathutils import Vector
P=Path(__file__).resolve().parent
prefix=(P/'render_headwear_dual.py').read_text().split('\ndept=')[0].replace("B=R/'baseline_FIX04'","B=R/'published_V10'")
exec(compile(prefix,'v11_original_source_render_helpers','exec'))
O=R/'wraith_short_crop_v11';D=R/os.environ.get('V11_REVIEW_DIR','wraith_v11_trial_review');D.mkdir(exist_ok=True);mods=json.loads((B/'MODELS.json').read_text());m=next(m for m in mods if m['model']=='female_wraith' and m['department']==os.environ.get('DEPT','fg'));folder=(B/m['qc']).parent;override=D/'wraith_v11_render_materials.qc';override.write_text((B/m['qc']).read_text()+'\n$cdmaterials "models/gr/female_fix05/wraith_short_crop_v11/"\n');v11_base_material=mat

def mat(name):
 material=v11_base_material(name)
 if material.get('v11_render_augmented'):return material
 nt=material.node_tree;bs=nt.nodes.get('Principled BSDF')
 if name in ['eyeball_l_blue','eyeball_r_blue']:
  source=mats.get('models/lt_c/sci_fi/humans/shared/eye-iris-blue.vtf')
  if source:
   node=nt.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(decode(source)),check_existing=True);node.image.alpha_mode='NONE';nt.links.new(node.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.28;bs.inputs['IOR'].default_value=1.38
 if name in ['female_wraith_v10_short_base','female_wraith_v11_short_crop']:
  directory='short_base_v10' if '_v10_' in name else 'wraith_short_crop_v11';tex=mats.get('models/gr/female_fix05/'+directory+'/'+name+'_n.vtf')
  if tex:
   node=nt.nodes.new('ShaderNodeTexImage');node.image=bpy.data.images.load(str(decode(tex)),check_existing=True);node.image.colorspace_settings.name='Non-Color';normal=nt.nodes.new('ShaderNodeNormalMap');normal.inputs['Strength'].default_value=.5;nt.links.new(node.outputs['Color'],normal.inputs['Color']);nt.links.new(normal.outputs['Normal'],bs.inputs['Normal'])
 material['v11_render_augmented']=True;return material
oldmesh=mesh
def mesh(path,dx,pose='rest'):
 oldmesh(path,dx,pose)
 if Path(path).name!='head.smd':return
 key=(str(path),os.environ.get('POSE',pose));me=MESH_CACHE.get(key)
 if not me or me.get('original_iris_preview_done'):return
 original_points=[tuple(map(float,v[1:4])) for ma,tr in read_smd(path)['triangles'] for v in tr]
 for poly in me.polygons:
  name=me.materials[poly.material_index].name
  if 'eyeball_r_blue' in name:cx=-1.288
  elif 'eyeball_l_blue' in name:cx=1.134
  else:continue
  for li in poly.loop_indices:
   co=original_points[me.loops[li].vertex_index];me.uv_layers.active.data[li].uv=((co[0]-cx)/1.3+.5,(co[2]-64.433018)/1.3+.5)
 me['original_iris_preview_done']=True
for view in os.environ.get('VIEWS','front,side').split(','):
 dest=D/(view+'.png')
 if dest.exists():continue
 bpy.ops.wm.read_factory_settings(use_empty=True);MESH_CACHE.clear();K=B;qcpath=override;mats={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()};mats.update({p.relative_to(O/'addon/materials').as_posix().lower():p for p in (O/'addon/materials').rglob('*') if p.is_file()});spin={'front':0,'side':math.pi/2,'left':-math.pi/2,'back':math.pi,'top':0,'threequarter':math.pi/4}[view];solo=os.environ.get('SOLO')=='1';cols=[(1,0.)] if solo else [(0,-6.5),(1,6.5)]
 for col,dx in cols:
  if os.environ.get('TORSO')=='1':mesh(folder/'upper_long.smd',dx)
  mesh(folder/'../common/head.smd',dx)
  mesh(folder/'../common/fix05_bare_scalp.smd' if col==0 else O/'modelsrc/female_wraith/common/fix05_short_hair_base.smd',dx)
  if os.environ.get('HAT'):
   hats=next(g for g in m['bodygroups'] if g['name']=='headwear');fn=hats['states'][int(os.environ['HAT'])]['file'];mesh(folder/fn,dx)
 s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=int(os.environ.get('SAMPLES','32'));s.cycles.use_denoising=False;s.render.resolution_x=1600 if not solo else 960;s.render.resolution_y=850 if not solo else 960;s.render.resolution_percentage=100;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes.get('Background').inputs[0].default_value=(.16,.18,.21,1);s.world.node_tree.nodes.get('Background').inputs[1].default_value=.6
 target=Vector((0,0,64.4 if os.environ.get('TORSO')!='1' else 63.9));direction=Vector((0,-1,.055)) if view!='top' else Vector((0,-.001,1));cam=bpy.data.cameras.new('Same native head: V10 rejected / V11 short crop');cam.type='ORTHO';cam.ortho_scale=25.7 if not solo else (13.6 if os.environ.get('TORSO')=='1' else 12.0);ob=bpy.data.objects.new('Wraith short crop review',cam);s.collection.objects.link(ob);s.camera=ob;ob.location=target+direction.normalized()*140;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
 for name,loc,power,size in [('Key',(-30,-55,100),70000,45),('Fill',(40,-20,80),40000,45),('Rim',(0,35,90),60000,40)]:
  light=bpy.data.lights.new(name,'AREA');light.energy=power;light.shape='DISK';light.size=size;ob=bpy.data.objects.new(name,light);s.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(target-ob.location).to_track_quat('-Z','Y').to_euler()
 s.view_settings.view_transform='AgX';s.render.filepath=str(dest);bpy.ops.render.render(write_still=True);print('WRAITH_V11_RENDER',view,flush=True)
