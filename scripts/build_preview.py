import bpy,sys,re,json,math
from pathlib import Path
from mathutils import Vector
sys.path[:0]=['/home/user/tools','/home/user/tools/BlenderSourceTools']
import io_scene_valvesource
io_scene_valvesource.register()
from SourceIO.library.source1.vtf import load_texture
from SourceIO.library.utils import FileBuffer
ROOT=Path('/home/user'); OUT=ROOT/'output'
MATROOT=ROOT/'models_source/GroennerOfficersUndScientists/materials'
files={str(p.relative_to(MATROOT)).replace('\\','/').lower():p for p in MATROOT.rglob('*') if p.is_file()}
vmts={p.stem.lower():p for p in MATROOT.rglob('*.vmt')}
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials): bpy.data.materials.remove(m)
models=[]; report={'models':[],'materials':{},'notes':['Blender Principled preview shaders, not exact Source shader reproduction.','EyeRefract approximated; engine cornea shader unavailable.','VTA facial flexes and animation sequences not imported in this initial preview.']}
for idx in [4,5,7,8,9]:
 folder=ROOT/f'decompiled/male{idx:02d}_dec';qc=folder/f'male_{idx:02d}.qc';text=qc.read_text()
 groups=re.findall(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]+)\}',text,re.I)
 choices={}; groupmap={}
 for name,body in groups:
  options=re.findall(r'\bstudio\s+"([^"]+)"|\b(blank)\b',body,re.I)
  choices[name]=[a if a else None for a,b in options]
  for a,b in options:
   if a: groupmap[a.lower()]=name
 root=bpy.data.collections.new(f'male_{idx:02d}');bpy.context.scene.collection.children.link(root)
 smds=[f'male_{idx:02d}.smd']+list(dict.fromkeys(a for vals in choices.values() for a in vals if a))
 arm=None; objects=[]
 for k,name in enumerate(smds):
  p=folder/name
  if not p.exists(): continue
  bpy.ops.object.select_all(action='DESELECT')
  if arm:
   arm.hide_set(False);arm.select_set(True);bpy.context.view_layer.objects.active=arm
  before=set(bpy.data.objects)
  bpy.ops.import_scene.smd(filepath=str(p),doAnim=False,append='NEW_ARMATURE' if not arm else 'APPEND',createCollections=False,boneMode='NONE')
  new=list(set(bpy.data.objects)-before)
  if not arm: arm=next(o for o in new if o.type=='ARMATURE')
  group=groupmap.get(name.lower(),'Base')
  sub=bpy.data.collections.new(f'{idx:02d} | {group} | {p.stem}');root.children.link(sub)
  visible=group=='Base' or choices[group][0]==name
  for o in new:
   if o.type not in {'MESH','ARMATURE'}: continue
   for c in list(o.users_collection):c.objects.unlink(o)
   sub.objects.link(o)
   o['source_smd']=name;o['bodygroup']=group
   if o.type=='MESH':
    o.name=f'{idx:02d}_{p.stem}';o.hide_render=not visible;o.hide_set(not visible)
    for f in o.data.polygons:f.use_smooth=True
    objects.append(o)
  if k==0: arm.name=f'male_{idx:02d}_rig';arm.show_in_front=True
 bpy.context.view_layer.update()
 models.append((idx,root,objects,arm))
 report['models'].append({'name':root.name,'smd_meshes':len(objects),'bones':len(arm.data.bones),'bodygroups':choices})
 print('IMPORTED_MODEL',idx,flush=True)
# Materials: exact original diffuse maps, basic Blender BSDF adaptation.
images={}
def texture(path,normal=False):
 key=path.replace('\\','/').lower().removeprefix('materials/').removesuffix('.vtf')+'.vtf'
 p=files.get(key)
 if not p:return None
 cache=key+('_normal' if normal else '')
 if cache in images:return images[cache]
 with FileBuffer(str(p)) as f:data,h,w=load_texture(f)
 data=data.reshape(h,w,4).copy()
 if normal:data[:,:,1]=1-data[:,:,1]
 im=bpy.data.images.new(p.stem+('_normal' if normal else ''),width=w,height=h,alpha=True)
 im.colorspace_settings.name='Non-Color' if normal else 'sRGB'
 im.pixels.foreach_set(data.ravel());im.update()
 im.filepath_raw=str(OUT/'textures'/(im.name+'.png'));im.file_format='PNG';im.save();im.pack()
 images[cache]=im;return im
for mat in list(bpy.data.materials):
 name=mat.name;vmt=vmts.get(name.lower());mat.use_nodes=True
 ns=mat.node_tree.nodes;ns.clear();out=ns.new('ShaderNodeOutputMaterial');out.location=(600,40)
 bs=ns.new('ShaderNodeBsdfPrincipled');bs.location=(270,40);bs.inputs['Roughness'].default_value=.68
 bs.inputs['Specular IOR Level'].default_value=.25
 mat.node_tree.links.new(bs.outputs['BSDF'],out.inputs['Surface'])
 info={'vmt':str(vmt.relative_to(MATROOT)) if vmt else None}
 text=vmt.read_text(errors='replace') if vmt else ''
 def val(key):
  m=re.search(r'"?\$'+key+r'"?\s+"([^"\r\n]+)"',text,re.I);return m.group(1) if m else None
 base=val('basetexture');normal=val('bumpmap')
 # EyeRefract has projected iris coordinates; do not misapply it as ordinary UV diffuse.
 if 'eyerefract' in text.lower():
  bs.inputs['Base Color'].default_value=(.65,.69,.67,1);bs.inputs['Roughness'].default_value=.23
  info['preview']='EyeRefract shader approximated; original iris projection pending.'
 elif base:
  im=texture(base);info['diffuse']=base;info['diffuse_found']=bool(im)
  if im:
   tx=ns.new('ShaderNodeTexImage');tx.image=im;tx.location=(-450,160);tx.label='ORIGINAL SOURCE DIFFUSE'
   mat.node_tree.links.new(tx.outputs['Color'],bs.inputs['Base Color'])
   if re.search(r'\$(translucent|alphatest)"?\s+"?1',text,re.I):mat.node_tree.links.new(tx.outputs['Alpha'],bs.inputs['Alpha'])
  else:bs.inputs['Base Color'].default_value=(.4,.05,.4,1)
 else:bs.inputs['Base Color'].default_value=(.45,.45,.45,1)
 if normal and 'ssbump' not in text.lower():
  im=texture(normal,True);info['normal_found']=bool(im)
  if im:
   tx=ns.new('ShaderNodeTexImage');tx.image=im;tx.location=(-450,-170)
   nm=ns.new('ShaderNodeNormalMap');nm.location=(-80,-100);nm.inputs['Strength'].default_value=.65
   mat.node_tree.links.new(tx.outputs['Color'],nm.inputs['Color']);mat.node_tree.links.new(nm.outputs['Normal'],bs.inputs['Normal'])
 report['materials'][name]=info
print('TEXTURES_READY',len(images),flush=True)
# Isolate model_04 for first saved view. Keep other models and alternatives available in file.
for idx,col,objs,arm in models:
 col.hide_render=idx!=4;col.hide_viewport=idx!=4
# Studio, in Source units.
scene=bpy.context.scene
scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=True
scene.render.resolution_x=900;scene.render.resolution_y=1100;scene.render.resolution_percentage=100
scene.world.color=(.18,.18,.18)
scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.16,.19,.24,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
scene.view_settings.view_transform='AgX'
studio=bpy.data.collections.new('STUDIO');scene.collection.children.link(studio)
def move_studio(o):
 for c in list(o.users_collection):c.objects.unlink(o)
 studio.objects.link(o)
def point(o,target):o.rotation_euler=(Vector(target)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,loc,power,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size
 o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=loc;point(o,(0,0,40))
area('Key softbox',(60,-85,115),180000,75)
area('Fill softbox',(-65,-45,70),100000,65)
area('Rim softbox',(15,60,100),200000,50)
bpy.ops.mesh.primitive_plane_add(size=2000,location=(0,0,-.8));floor=bpy.context.object;floor.name='Studio floor';move_studio(floor)
m=bpy.data.materials.new('Studio charcoal');m.diffuse_color=(.055,.067,.085,1);m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.055,.067,.085,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.9;floor.data.materials.append(m)
d=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',d);studio.objects.link(cam);scene.camera=cam;d.type='ORTHO';d.ortho_scale=85
cam.location=(100,-200,92);point(cam,(0,0,35))
# Comfortable viewport defaults.
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':
   ar.spaces.active.region_3d.view_distance=115;ar.spaces.active.region_3d.view_location=Vector((0,0,35));ar.spaces.active.clip_end=3000
   ar.spaces.active.shading.type='MATERIAL'
(OUT/'import_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Groenner_SMD_workbench.blend'),compress=True)
print('BLEND_SAVED',flush=True)
scene.render.filepath=str(OUT/'renders/male_04_threequarter.png');bpy.ops.render.render(write_still=True)
print('FIRST_RENDER_DONE',flush=True)
# Front lineup source plates, one model per image.
scene.render.resolution_x=680;scene.render.resolution_y=850;scene.cycles.samples=16
cam.location=(0,-210,48);point(cam,(0,0,36));d.ortho_scale=84
for idx,col,objs,arm in models:
 for j,c,oo,aa in models:c.hide_render=j!=idx
 scene.render.filepath=str(OUT/f'renders/male_{idx:02d}_front.png');bpy.ops.render.render(write_still=True)
 print('RENDERED',idx,flush=True)
# Rear view for first model.
for idx,col,objs,arm in models:col.hide_render=idx!=4
cam.location=(-90,200,86);point(cam,(0,0,36));scene.render.resolution_x=900;scene.render.resolution_y=1100;scene.cycles.samples=24
scene.render.filepath=str(OUT/'renders/male_04_back.png');bpy.ops.render.render(write_still=True)
print('ALL_DONE',flush=True)
