import bpy,sys,json,re
from pathlib import Path
from mathutils import Vector
R=Path('/home/user');O=R/'design/v30/qa';sys.path.insert(0,str(R/'tools/BlenderSourceTools'));import io_scene_valvesource;io_scene_valvesource.register();textures=json.loads((R/'reports/v30/general_preview_textures.json').read_text());paths={'before':R/'staging/v20/modelsrc/humans/male_04/sec/parade/rank_16.smd',**{k:R/f'staging/v30_rank_candidates/{k}/rank_16.smd' for k in ['thin','medium','bold']}}
for label,path in paths.items():
 bpy.ops.wm.read_factory_settings(use_empty=True)
 for p in [R/'staging/v20/modelsrc/humans/male_04/sec/parade/body.smd',path]:assert bpy.ops.import_scene.smd(filepath=str(p),doAnim=False,append='NEW_ARMATURE',createCollections=False,boneMode='NONE')=={'FINISHED'}
 cache={}
 for ob in bpy.data.objects:
  if ob.type!='MESH':continue
  for slot in ob.material_slots:
   name=slot.material.name
   while name not in textures and re.search(r'\.\d{3}$',name):name=name[:-4]
   if name not in textures:continue
   if name not in cache:
    m=bpy.data.materials.new('ActualVTF_'+name);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(textures[name],check_existing=True);tx.image.alpha_mode='CHANNEL_PACKED';m.node_tree.links.new(tx.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.64;p.inputs['Specular IOR Level'].default_value=.15;cache[name]=m
   slot.material=cache[name]
 s=bpy.context.scene;s.world=bpy.data.worlds.new('Neutral');s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.12,.12,.12,1)
 for pos,power,size in [((7,-12,78),5500,16),((-5,5,75),2500,12)]:
  l=bpy.data.lights.new('QA soft light','AREA');l.energy=power;l.size=size;o=bpy.data.objects.new(l.name,l);s.collection.objects.link(o);o.location=pos;o.rotation_euler=(Vector((6,2,61))-o.location).to_track_quat('-Z','Y').to_euler()
 cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));s.collection.objects.link(cam);s.camera=cam;cam.data.type='ORTHO';cam.data.ortho_scale=5.8;s.render.engine='CYCLES';s.cycles.samples=12;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=1050;s.render.resolution_y=750;s.render.resolution_percentage=100;s.view_settings.view_transform='Standard'
 for tag,loc in [('top',(9,-5,70)),('grazing',(10,-8,63.2))]:
  cam.location=loc;cam.rotation_euler=(Vector((6.2,1.8,61.25))-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/f'general16_{label}_{tag}.png');bpy.ops.render.render(write_still=True);print('V30_GENERAL_CANDIDATE_RENDERED',label,tag,flush=True)
print('V30_GENERAL_PREVIEWS_COMPLETE',flush=True)
