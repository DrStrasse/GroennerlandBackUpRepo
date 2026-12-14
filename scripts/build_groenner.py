import bpy,sys,re,json,math,numpy as np
from pathlib import Path
from mathutils import Vector
sys.path[:0]=['/home/user/tools','/home/user/tools/BlenderSourceTools']
import io_scene_valvesource
io_scene_valvesource.register()
from SourceIO.library.source1.vtf import load_texture
from SourceIO.library.utils import FileBuffer
from SourceIO.library.utils.pylib.image import encode_png
R=Path('/home/user');SRC=R/'groenner_source/Groenner';OUT=R/'groenner_output';DEC=SRC/'groenner_dec'
qc=(DEC/'AGroenner.qc').read_text();groups={};groupmap={}
for name,body in re.findall(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]+)\}',qc,re.I):
 groups[name]=[a if a else None for a,b in re.findall(r'\bstudio\s+"([^"]+)"|\b(blank)\b',body,re.I)]
 for a in groups[name]:
  if a:groupmap[a.lower()]=name
base=re.search(r'\$model\s+"[^"]+"\s+"([^"]+)"',qc,re.I).group(1)
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
root=bpy.data.collections.new('AGroenner');bpy.context.scene.collection.children.link(root)
arm=None;obs=[];meshinfo=[]
for name in [base]+[x for vs in groups.values() for x in vs if x]:
 bpy.ops.object.select_all(action='DESELECT')
 if arm:arm.select_set(True);bpy.context.view_layer.objects.active=arm
 before=set(bpy.data.objects)
 bpy.ops.import_scene.smd(filepath=str(DEC/name),doAnim=False,append='NEW_ARMATURE' if not arm else 'APPEND',createCollections=False,boneMode='NONE')
 new=set(bpy.data.objects)-before
 if not arm:arm=next(o for o in new if o.type=='ARMATURE');arm.name='AGroenner_rig';arm.show_in_front=True
 group=groupmap.get(name.lower(),'Head')
 col=bpy.data.collections.new(f'{group} | {Path(name).stem}');root.children.link(col)
 for o in new:
  if o.type not in {'MESH','ARMATURE'}:continue
  for c in list(o.users_collection):c.objects.unlink(o)
  col.objects.link(o)
  if o.type!='MESH':continue
  o.name=Path(name).stem;o['source_smd']=name;o['bodygroup']=group
  for p in o.data.polygons:p.use_smooth=True
  obs.append(o)
  coords=np.array([tuple(v.co) for v in o.data.vertices]);info={'smd':name,'group':group,'vertices':len(o.data.vertices),'triangles':sum(len(p.vertices)-2 for p in o.data.polygons),'materials':[m.name for m in o.data.materials],'bounds_min':coords.min(0).tolist(),'bounds_max':coords.max(0).tolist()}
  if name.lower()=='mp_armband.smd':
   totals={};top={};threshold=float(coords[:,2].max()-3)
   for v in o.data.vertices:
    for g in v.groups:
     bone=o.vertex_groups[g.group].name;totals[bone]=totals.get(bone,0)+g.weight
     if v.co.z>=threshold:top[bone]=top.get(bone,0)+g.weight
   info['weight_totals']=totals;info['top_attachment_weights']=top
  meshinfo.append(info)
print('ALL_SMD_IMPORTED',flush=True)
vmts={p.stem.lower():p for p in SRC.glob('*.vmt')};vtfs={p.stem.lower():p for p in SRC.glob('*.vtf')};cache={};matinfo={}
def texture(path,normal=False):
 stem=path.replace('\\','/').split('/')[-1].removesuffix('.vtf').lower();p=vtfs.get(stem)
 if not p:return None
 key=stem+('_normal' if normal else '')
 if key in cache:return cache[key]
 with FileBuffer(str(p)) as f: a,h,w=load_texture(f)
 a=a.reshape(h,w,4).copy()
 if normal:a[:,:,1]=1-a[:,:,1]
 target=OUT/'textures'/(key+'.png')
 target.write_bytes(encode_png((np.clip(a,0,1)*255).astype(np.uint8).tobytes(),w,h,4))
 im=bpy.data.images.load(str(target));im.name=key;im.alpha_mode='CHANNEL_PACKED';im.colorspace_settings.name='Non-Color' if normal else 'sRGB';im.pack();cache[key]=im
 return im
def vmtval(text,key):
 m=re.search(r'"?\$'+key+r'"?\s+(?:"([^"\r\n]+)"|([^\s{}]+))',text,re.I);return (m.group(1) or m.group(2)) if m else None
for mat in list(bpy.data.materials):
 p=vmts.get(mat.name.lower());text=p.read_text(errors='replace') if p else '';info={'vmt':p.name if p else None}
 mat.use_nodes=True;ns=mat.node_tree.nodes;ns.clear();ls=mat.node_tree.links
 out=ns.new('ShaderNodeOutputMaterial');out.location=(800,60);bs=ns.new('ShaderNodeBsdfPrincipled');bs.location=(520,60);ls.new(bs.outputs[0],out.inputs[0]);bs.inputs['Roughness'].default_value=.64;bs.inputs['Specular IOR Level'].default_value=.25
 basepath=vmtval(text,'basetexture');bump=vmtval(text,'bumpmap')
 if 'eyerefract' in text.lower():
  info['eye_shader']='Original iris map, approximate planar projection; not full Source EyeRefract.'
  iris=vmtval(text,'iris');im=texture(iris) if iris else None
  info['iris']=iris;info['iris_found']=bool(im)
  # QC eye origins are in the same model coordinate frame as reference vertices.
  eye=next(re.finditer(r'eyeball\s+"[^"]+"\s+"[^"]+"\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+"'+re.escape(mat.name)+'"',qc,re.I),None)
  if im and eye:
   x,y,z=map(float,eye.groups());tc=ns.new('ShaderNodeTexCoord');tc.location=(-900,200);sep=ns.new('ShaderNodeSeparateXYZ');ls.new(tc.outputs['Object'],sep.inputs[0]);sep.location=(-720,200)
   comb=ns.new('ShaderNodeCombineXYZ');comb.location=(-270,200)
   for channel,offset in [('X',x),('Z',z)]:
    sub=ns.new('ShaderNodeMath');sub.operation='MULTIPLY_ADD';sub.inputs[1].default_value=1/1.1;sub.inputs[2].default_value=.5-offset/1.1;ls.new(sep.outputs[channel],sub.inputs[0]);ls.new(sub.outputs[0],comb.inputs['X' if channel=='X' else 'Y'])
   tx=ns.new('ShaderNodeTexImage');tx.image=im;tx.extension='EXTEND';tx.location=(0,200);ls.new(comb.outputs[0],tx.inputs['Vector']);ls.new(tx.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.24
  else:bs.inputs['Base Color'].default_value=(.6,.65,.63,1)
 elif basepath:
  info['diffuse_requested']=basepath;im=texture(basepath);info['diffuse_found']=bool(im)
  if im:
   tx=ns.new('ShaderNodeTexImage');tx.image=im;tx.location=(-650,220);tx.label='Original VTF diffuse';source=tx.outputs['Color']
   tint=vmtval(text,'color2')
   if tint:
    nums=[float(x) for x in re.findall(r'[-\d.]+',tint)]
    if len(nums)>=3:
     rgb=nums[:3];rgb=[x/255 for x in rgb] if max(rgb)>1 else rgb
     mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*rgb,1);ls.new(source,mix.inputs[1]);source=mix.outputs[0];info['color2_preview']=rgb
   ls.new(source,bs.inputs['Base Color'])
  else:bs.inputs['Base Color'].default_value=(.5,.02,.5,1)
 if bump:
  im=texture(bump,True);info['normal_requested']=bump;info['normal_found']=bool(im)
  if im:
   tx=ns.new('ShaderNodeTexImage');tx.image=im;tx.location=(-650,-100);nm=ns.new('ShaderNodeNormalMap');nm.location=(150,-120);nm.inputs['Strength'].default_value=.65;ls.new(tx.outputs['Color'],nm.inputs[1]);ls.new(nm.outputs[0],bs.inputs['Normal'])
 if any(x in mat.name.lower() for x in ['metal','badge','reichfuhrer']):bs.inputs['Metallic'].default_value=.6;bs.inputs['Roughness'].default_value=.4
 emission=vmtval(text,'selfillummask')
 if vmtval(text,'selfillum')=='1' and emission:
  im=texture(emission)
  if im:
   tx=ns.new('ShaderNodeTexImage');tx.image=im;ls.new(tx.outputs['Color'],bs.inputs['Emission Color']);bs.inputs['Emission Strength'].default_value=.5
 matinfo[mat.name]=info
print('MATERIALS_READY',len(cache),flush=True)
# Save reference assembly as an explicit selection of existing bodygroups, never edit source meshes.
full={k:(next((v for v in vs if v),None)) for k,vs in groups.items()}
full['Gloves']='hands_ger_gloves_white.smd'
for o in obs:
 g=o['bodygroup'];visible=g=='Head' or full.get(g)==o['source_smd'];o.hide_render=not visible;o.hide_set(not visible)
s=bpy.context.scene;s.render.engine='CYCLES';s.cycles.samples=32;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024'
s.render.resolution_x=850;s.render.resolution_y=1100;s.render.resolution_percentage=100
s.world.use_nodes=True;s.world.node_tree.nodes['Background'].inputs[0].default_value=(.14,.17,.21,1);s.world.node_tree.nodes['Background'].inputs[1].default_value=.45;s.view_settings.view_transform='AgX'
studio=bpy.data.collections.new('STUDIO');s.collection.children.link(studio)
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
def area(name,pos,energy,size):
 d=bpy.data.lights.new(name,'AREA');d.energy=energy;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=pos;point(o,(0,0,42))
area('Key',(55,-85,115),180000,75);area('Fill',(-65,-45,70),100000,65);area('Rim',(15,60,100),200000,50)
bpy.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-.9));floor=bpy.context.object;floor.name='Studio floor'
for c in list(floor.users_collection):c.objects.unlink(floor)
studio.objects.link(floor);m=bpy.data.materials.new('Studio floor');m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.05,.06,.075,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.95;floor.data.materials.append(m)
d=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',d);studio.objects.link(cam);s.camera=cam;d.type='ORTHO';d.ortho_scale=84;cam.location=(95,-210,85);point(cam,(0,0,35))
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_distance=115;ar.spaces.active.region_3d.view_location=Vector((0,0,36));ar.spaces.active.clip_end=30000;ar.spaces.active.shading.type='MATERIAL'
report={'source_archive':'Groenner.zip','modelname':re.search(r'\$modelname\s+"([^"]+)"',qc).group(1),'bones':len(arm.data.bones),'base_smd':base,'bodygroups':groups,'preview_selection':full,'meshes':meshinfo,'materials':matinfo,'all_vmt_files':[p.name for p in SRC.glob('*.vmt')],'unused_vmt_files':[p.name for k,p in vmts.items() if k not in {m.lower() for m in matinfo}],'qc_skinfamilies_present':bool(re.search(r'\$texturegroup',qc,re.I)),'notes':['Input archive has flattened materials; texture paths were resolved by exact basename ignoring case. No Drive source files changed.','Eye rendering uses supplied original iris with approximate model-space projection, not native EyeRefract.','VTA, animation sequences and physics are not imported in the preview.','Ranks/Rank_SS.smd is preserved with its original name and enabled in reference preview.']}
(OUT/'structure.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'AGroenner_workbench.blend'),compress=True)
print('SAVED',flush=True)
