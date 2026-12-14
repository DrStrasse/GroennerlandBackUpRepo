import bpy,sys,re,json,numpy as np
from pathlib import Path
from mathutils import Vector
sys.path[:0]=['/home/user/tools','/home/user/tools/BlenderSourceTools']
import io_scene_valvesource
io_scene_valvesource.register()
from SourceIO.library.source1.vtf import load_texture
from SourceIO.library.utils import FileBuffer
from SourceIO.library.utils.pylib.image import encode_png
K=sys.argv[-1];R=Path('/home/user');SRC=R/'forces_source'/K;O=R/'forces_output'/K;O.mkdir(exist_ok=True);(O/'textures').mkdir(exist_ok=True);(O/'renders').mkdir(exist_ok=True)
MATROOT=next(SRC.rglob('materials'));paths={str(p.relative_to(MATROOT)).lower():p for p in MATROOT.rglob('*') if p.is_file()}
qcs=sorted(SRC.rglob('*.qc'));vmts={};vtfs={}
for p in MATROOT.rglob('*.vmt'):vmts.setdefault(p.stem.lower(),[]).append(p)
for p in MATROOT.rglob('*.vtf'):vtfs.setdefault(p.stem.lower(),[]).append(p)
qc0=qcs[0].read_text();cds=[x.replace('\\','/').strip('/') for x in re.findall(r'\$cdmaterials\s+"([^"]+)"',qc0,re.I)]
def resolve(name,ext):
 key=name.replace('\\','/').lower().removeprefix('materials/').removesuffix('.'+ext)
 if key+'.'+ext in paths:return paths[key+'.'+ext]
 for cd in cds:
  if (cd+'/'+key+'.'+ext).lower() in paths:return paths[(cd+'/'+key+'.'+ext).lower()]
 candidates=(vmts if ext=='vmt' else vtfs).get(key.split('/')[-1],[])
 return candidates[0] if len(candidates)==1 else None
def groups_from(s):
 return {g:[a if a else None for a,b in re.findall(r'\bstudio\s+"([^"]+)"|\b(blank)\b',body,re.I)] for g,body in re.findall(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]+)\}',s,re.I)}
def skins_from(s):
 i=s.lower().find('$texturegroup')
 if i<0:return []
 i=s.index('{',i);level=0;end=i
 for end in range(i,len(s)):
  if s[end]=='{':level+=1
  if s[end]=='}':
   level-=1
   if level==0:break
 return [re.findall(r'"([^"]+)"',x) for x in re.findall(r'\{([^{}]+)\}',s[i+1:end])]
def select_reference(g):
 full={k:vs[0] for k,vs in g.items()}
 def pick(group,contains):
  key=next((k for k in g if k.lower()==group.lower()),None)
  if key:
   match=next((v for v in g[key] if v and contains.lower() in v.lower()),None)
   if match:full[key]=match
 if K=='orpo':
  for x,y in [('Badge','badge'),('Hats','ordpol_helmet'),('Bodycam','bodycam'),('Armband','armband'),('ArmorUndVest','armor'),('Hands','glove'),('Belt','belt'),('Pistol Holster','holster')]:pick(x,y)
 elif K=='army':
  for x,y in [('Hands','glove'),('hats','stahlhelm_'),('Armor and etc','armor'),('Badges','Army_Badge'),('Radio','onvest'),('Belt','belt'),('Pistol Holster','holster')]:pick(x,y)
 else:
  for x,y in [('helmet','Helmet_Gasmask'),('Back Power','Back_SS_Power'),('Radio','Radio'),('Badges','Army_Badge')]:pick(x,y)
 return full
bpy.ops.object.select_all(action='SELECT');bpy.ops.object.delete(use_global=False)
for m in list(bpy.data.materials):bpy.data.materials.remove(m)
models=[];report={'package':K,'models':[],'materials':{},'notes':['Reference renders are selected existing bodygroups, not QC defaults.','Blender Principled adaptation, not full Source shader parity.','VTA/physics/animation not imported; original files retained.']}
for q in qcs:
 s=q.read_text();g=groups_from(s);skins=skins_from(s);bases=re.findall(r'\$(?:model|body)\s+"[^"]+"\s+"([^"]+\.smd)"',s,re.I)
 ident=K+'_'+q.stem.lower();root=bpy.data.collections.new(ident);bpy.context.scene.collection.children.link(root)
 groupmap={x.lower():k for k,vs in g.items() for x in vs if x};full=select_reference(g);arm=None;objs=[];meshinfo=[]
 for name in list(dict.fromkeys(bases+[x for vs in g.values() for x in vs if x])):
  p=q.parent/name
  if not p.exists():
   alt=[a for a in q.parent.iterdir() if a.name.lower()==name.lower()];p=alt[0] if alt else p
  if not p.exists():raise FileNotFoundError(p)
  bpy.ops.object.select_all(action='DESELECT')
  if arm:arm.select_set(True);bpy.context.view_layer.objects.active=arm
  before=set(bpy.data.objects);bpy.ops.import_scene.smd(filepath=str(p),doAnim=False,append='NEW_ARMATURE' if not arm else 'APPEND',createCollections=False,boneMode='NONE');new=set(bpy.data.objects)-before
  if not arm:arm=next(o for o in new if o.type=='ARMATURE');arm.name=ident+'_rig';arm.show_in_front=True
  group=groupmap.get(name.lower(),'Base');col=bpy.data.collections.new(ident+' | '+group+' | '+p.stem);root.children.link(col)
  for o in new:
   if o.type not in {'MESH','ARMATURE'}:continue
   for c in list(o.users_collection):c.objects.unlink(o)
   col.objects.link(o)
   if o.type!='MESH':continue
   o.name=ident+'_'+p.stem;o['model_id']=ident;o['source_smd']=name;o['bodygroup']=group;o['source_materials']=[m.name for m in o.data.materials]
   visible=group=='Base' or full.get(group)==name;o.hide_render=not visible;o.hide_set(not visible)
   for face in o.data.polygons:face.use_smooth=True
   objs.append(o);info={'smd':name,'group':group,'vertices':len(o.data.vertices),'triangles':sum(len(f.vertices)-2 for f in o.data.polygons),'materials':[m.name for m in o.data.materials]}
   if 'armband' in name.lower():
    totals={}
    for v in o.data.vertices:
     for w in v.groups:
      bone=o.vertex_groups[w.group].name;totals[bone]=totals.get(bone,0)+w.weight
    coords=np.array([tuple(v.co) for v in o.data.vertices]);info.update(weight_totals=totals,bounds_min=coords.min(0).tolist(),bounds_max=coords.max(0).tolist())
   meshinfo.append(info)
 for row in skins:
  for name in row:
   mat=bpy.data.materials.get(name)
   if not mat:mat=bpy.data.materials.new(name)
   mat.use_fake_user=True
 m={'id':ident,'qc':str(q.relative_to(SRC)),'bodygroups':g,'reference':full,'skinfamilies':skins,'meshes':meshinfo,'bones':len(arm.data.bones),'base_smds':bases};report['models'].append(m);models.append((ident,root,objs,q,s))
 print('MODEL_READY',ident,len(objs),flush=True)
# Shared texture cache: images preserve source colour; normals only green-inverted for Blender.
cache={}
def texture(name,normal=False):
 p=resolve(name,'vtf')
 if not p:return None
 key=str(p.relative_to(MATROOT)).replace('/','__').removesuffix('.vtf')+('_normal' if normal else '')
 if key in cache:return cache[key]
 with FileBuffer(str(p)) as f:a,h,w=load_texture(f)
 a=a.reshape(h,w,4).copy()
 if normal:a[:,:,1]=1-a[:,:,1]
 target=O/'textures'/(key+'.png');target.write_bytes(encode_png((np.clip(a,0,1)*255).astype(np.uint8).tobytes(),w,h,4))
 im=bpy.data.images.load(str(target));im.name=key;im.alpha_mode='CHANNEL_PACKED';im.colorspace_settings.name='Non-Color' if normal else 'sRGB';im.pack();cache[key]=im;return im
def val(s,k):
 m=re.search(r'"?\$'+k+r'"?\s+(?:"([^"\r\n]+)"|([^\s{}]+))',s,re.I);return (m.group(1) or m.group(2)) if m else None
for mat in list(bpy.data.materials):
 p=resolve(mat.name,'vmt');text=p.read_text(errors='replace') if p else '';text=re.sub(r'//[^\n]*','',text);info={'vmt':str(p.relative_to(MATROOT)) if p else None};mat.use_nodes=True;ns=mat.node_tree.nodes;ns.clear();ls=mat.node_tree.links;out=ns.new('ShaderNodeOutputMaterial');out.location=(650,40);bs=ns.new('ShaderNodeBsdfPrincipled');bs.location=(340,40);bs.inputs['Roughness'].default_value=.65;bs.inputs['Specular IOR Level'].default_value=.25;ls.new(bs.outputs[0],out.inputs[0])
 base=val(text,'basetexture');bump=val(text,'bumpmap');im=None;tx=None
 if 'eyerefract' in text.lower():
  iris=val(text,'iris');im=texture(iris) if iris else None;info.update(iris=iris,iris_found=bool(im),eye_preview='Original iris texture; approximate model-space projection, not full EyeRefract.')
  if im:
   # Each character receives a QC-position-specific copy later.
   tx=ns.new('ShaderNodeTexImage');tx.image=im;tx.extension='EXTEND';tx.location=(-100,250);ls.new(tx.outputs['Color'],bs.inputs['Base Color']);bs.inputs['Roughness'].default_value=.22
   mat['eye_project']=True
 elif base:
  im=texture(base);info.update(diffuse=base,diffuse_found=bool(im))
  if im:
   tx=ns.new('ShaderNodeTexImage');tx.image=im;tx.location=(-650,220);source=tx.outputs['Color'];tint=val(text,'color2') or val(text,'color')
   if tint:
    nums=[float(x) for x in re.findall(r'[-\d.]+',tint)]
    if len(nums)>=3:
     rgb=nums[:3];rgb=[x/255 for x in rgb] if max(rgb)>1 else rgb;mix=ns.new('ShaderNodeMixRGB');mix.blend_type='MULTIPLY';mix.inputs[0].default_value=1;mix.inputs[2].default_value=(*rgb,1);ls.new(source,mix.inputs[1]);source=mix.outputs[0]
   ls.new(source,bs.inputs['Base Color'])
   if val(text,'translucent')=='1' or val(text,'alphatest')=='1':ls.new(tx.outputs['Alpha'],bs.inputs['Alpha'])
  else:bs.inputs['Base Color'].default_value=(.3,.035,.3,1)
 if bump:
  imn=texture(bump,True);info.update(normal=bump,normal_found=bool(imn))
  if imn:
   tn=ns.new('ShaderNodeTexImage');tn.image=imn;tn.location=(-650,-120);nm=ns.new('ShaderNodeNormalMap');nm.location=(-30,-80);nm.inputs['Strength'].default_value=.65;ls.new(tn.outputs['Color'],nm.inputs[1]);ls.new(nm.outputs[0],bs.inputs['Normal'])
 if val(text,'selfillum')=='1' and tx:
  mask=val(text,'selfillummask') or val(text,'selfillumtexture');emi=texture(mask) if mask else None
  if emi:
   en=ns.new('ShaderNodeTexImage');en.image=emi;ls.new(en.outputs['Color'],bs.inputs['Emission Color'])
  else:ls.new(tx.outputs['Color'],bs.inputs['Emission Color'])
  bs.inputs['Emission Strength'].default_value=1.5;info['emission_preview']=True
 if val(text,'additive')=='1' and tx:
  # Additive approximation: transparent plus texture-coloured emission.
  for link in list(out.inputs[0].links):ls.remove(link)
  trans=ns.new('ShaderNodeBsdfTransparent');em=ns.new('ShaderNodeEmission');em.inputs['Strength'].default_value=2;ls.new(tx.outputs['Color'],em.inputs[0]);add=ns.new('ShaderNodeAddShader');ls.new(trans.outputs[0],add.inputs[0]);ls.new(em.outputs[0],add.inputs[1]);ls.new(add.outputs[0],out.inputs[0]);info['additive_preview']=True
 report['materials'][mat.name]=info
# Project original eye texture per character using original QC eye centres.
for ident,root,objs,q,qctext in models:
 for ob in objs:
  for slot in ob.material_slots:
   original=slot.material
   if not original or not original.get('eye_project'):continue
   eye=next(re.finditer(r'eyeball\s+"[^"]+"\s+"[^"]+"\s+([-\d.]+)\s+([-\d.]+)\s+([-\d.]+)\s+"'+re.escape(original.name)+'"',qctext,re.I),None)
   if not eye:continue
   x,y,z=map(float,eye.groups());mat=original.copy();mat.name=ident+'_'+original.name+'_preview';slot.material=mat;ns=mat.node_tree.nodes;ls=mat.node_tree.links;tx=next(n for n in ns if n.type=='TEX_IMAGE');tc=ns.new('ShaderNodeTexCoord');sep=ns.new('ShaderNodeSeparateXYZ');ls.new(tc.outputs['Object'],sep.inputs[0]);comb=ns.new('ShaderNodeCombineXYZ')
   for channel,offset in [('X',x),('Z',z)]:
    sub=ns.new('ShaderNodeMath');sub.operation='MULTIPLY_ADD';sub.inputs[1].default_value=1/1.1;sub.inputs[2].default_value=.5-offset/1.1;ls.new(sep.outputs[channel],sub.inputs[0]);ls.new(sub.outputs[0],comb.inputs['X' if channel=='X' else 'Y'])
   ls.new(comb.outputs[0],tx.inputs['Vector'])
# Save all alternatives; show only first character in scene.
for idx,(ident,col,objs,q,s0) in enumerate(models):col.hide_render=idx!=0;col.hide_viewport=idx!=0
scene=bpy.context.scene;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.use_simplify=True;scene.cycles.texture_limit='1024';scene.render.resolution_x=720;scene.render.resolution_y=960;scene.render.resolution_percentage=100;scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.14,.17,.21,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.5;scene.view_settings.view_transform='AgX'
studio=bpy.data.collections.new('STUDIO');scene.collection.children.link(studio)
def point(o,t):o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler()
for name,pos,power,size in [('Key',(55,-85,115),180000,75),('Fill',(-65,-45,70),110000,65),('Rim',(15,60,100),200000,50)]:
 d=bpy.data.lights.new(name,'AREA');d.energy=power;d.shape='DISK';d.size=size;o=bpy.data.objects.new(name,d);studio.objects.link(o);o.location=pos;point(o,(0,0,40))
bpy.ops.mesh.primitive_plane_add(size=20000,location=(0,0,-1));floor=bpy.context.object;floor.name='Studio floor'
for c in list(floor.users_collection):c.objects.unlink(floor)
studio.objects.link(floor);m=bpy.data.materials.new('Studio floor');m.use_nodes=True;m.node_tree.nodes.get('Principled BSDF').inputs['Base Color'].default_value=(.05,.06,.075,1);m.node_tree.nodes.get('Principled BSDF').inputs['Roughness'].default_value=.9;floor.data.materials.append(m)
d=bpy.data.cameras.new('Camera');cam=bpy.data.objects.new('Camera',d);studio.objects.link(cam);scene.camera=cam;d.type='ORTHO';d.ortho_scale=88 if K=='cwtc' else 84;cam.location=(90,-210,90);point(cam,(0,0,36))
for screen in bpy.data.screens:
 for ar in screen.areas:
  if ar.type=='VIEW_3D':ar.spaces.active.region_3d.view_distance=115;ar.spaces.active.region_3d.view_location=Vector((0,0,36));ar.spaces.active.clip_end=30000;ar.spaces.active.shading.type='MATERIAL'
(O/'structure.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));scene['package']=K
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/(K+'_workbench.blend')),compress=True)
print('PACKAGE_DONE',K,len(models),'TEXTURES',len(cache),flush=True)
