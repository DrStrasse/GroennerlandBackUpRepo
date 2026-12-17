from pathlib import Path
import bpy,bmesh,json,sys,os,math,hashlib,struct,zipfile,gzip,shutil
from mathutils import Vector
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R))
exec(compile((R/'build_uniforms.py').read_text(),'build_uniforms.py','exec'))
ROSTER=json.loads((R/'ROSTER.json').read_text());HEADMAP=json.loads((R/'HEAD_MATERIALS.json').read_text());SUMMARY=[];PACKS=[]

def head_material(name):
 m=bpy.data.materials.get('head_'+ACTIVE['id']+'_'+name)
 if m:return m
 row=HEADMAP[ACTIVE['id']][name];m=solid('head_'+ACTIVE['id']+'_'+name,'B6AC9B',.76);p=m.node_tree.nodes.get('Principled BSDF')
 if row['image']:
  tx=m.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(R/row['image']),check_existing=True);tx.image.alpha_mode='STRAIGHT' if ('hair' in name or 'lash' in name) else 'NONE';m.node_tree.links.new(tx.outputs['Color'],p.inputs['Base Color'])
  if 'hair' in name or 'lash' in name:
   m.node_tree.links.new(tx.outputs['Alpha'],p.inputs['Alpha']);m.surface_render_method='DITHERED'
 if row['eye']:
  centre=Vector(ACTIVE['eyes'][name]);nodes=m.node_tree.nodes;links=m.node_tree.links;geo=nodes.new('ShaderNodeNewGeometry');sub=nodes.new('ShaderNodeVectorMath');sub.operation='SUBTRACT';sub.inputs[1].default_value=centre;links.new(geo.outputs['Position'],sub.inputs[0]);mul=nodes.new('ShaderNodeVectorMath');mul.operation='MULTIPLY';mul.inputs[1].default_value=(1,0,1);links.new(sub.outputs['Vector'],mul.inputs[0]);length=nodes.new('ShaderNodeVectorMath');length.operation='LENGTH';links.new(mul.outputs['Vector'],length.inputs[0]);ramp=nodes.new('ShaderNodeValToRGB');ramp.color_ramp.elements[0].position=.10;ramp.color_ramp.elements[0].color=(.003,.004,.004,1);ramp.color_ramp.elements[1].position=.31;ramp.color_ramp.elements[1].color=(.72,.72,.66,1);el=ramp.color_ramp.elements.new(.13);el.color=(.05,.10,.12,1);el=ramp.color_ramp.elements.new(.28);el.color=(.035,.06,.07,1);links.new(length.outputs['Value'],ramp.inputs[0]);links.new(ramp.outputs['Color'],p.inputs['Base Color']);p.inputs['Roughness'].default_value=.28
 return m

def outer_mark_frame(band,center,axis):
 # Anatomical lateral direction, projected into the upper-arm cross-section.
 out=Vector((-1,0,0));out=(out-axis*out.dot(axis)).normalized();tangent=axis.cross(out).normalized();vs=[v.co.copy() for v in band.data.vertices];amin=min(p.dot(axis) for p in vs);amax=max(p.dot(axis) for p in vs);mid=(amin+amax)/2;center+=axis*(mid-center.dot(axis));near=[p for p in vs if abs(p.dot(axis)-mid)<(amax-amin)*.22]
 if not near:near=vs
 us=[(p-center).dot(tangent) for p in near];center+=tangent*((min(us)+max(us))/2)
 band['emblem_side']='ANATOMICAL_OUTER_RIGHT_SHOULDER';return center,out,tangent

def export_modular(tag,rig,d):
 items=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('export_model')];flags={o:o.get('export_model') for o in items};ishead=lambda o:o.name.startswith('Original_head_unremeshed')
 for o in items:o['export_model']=not(o.get('is_hat') or ishead(o))
 count=export_model(tag,rig,d)
 for family in ['government','party']:
  key=ACTIVE['id']+'_hat_'+family;path=R/'draft'/(key+'.smd.gz')
  if not path.exists() and ((family=='party')==('_party_' in tag)):
   for o in items:o['export_model']=bool(o.get('is_hat'))
   export_model(key,rig,d)
 for o,f in flags.items():o['export_model']=f
 return count

def meshkey(o):
 me=o.data;h=hashlib.sha256();h.update(str([(g.index,g.name) for g in o.vertex_groups]).encode())
 for v in me.vertices:
  h.update(struct.pack('3f',*v.co));h.update(str([(g.group,round(g.weight,7)) for g in v.groups]).encode())
 for p in me.polygons:h.update(str((tuple(p.vertices),p.material_index,p.use_smooth)).encode())
 for layer in me.uv_layers:
  for uv in layer.data:h.update(struct.pack('2f',*uv.uv))
 for n in me.corner_normals:h.update(struct.pack('3f',*n.vector))
 return h.digest()

def bundle(row,variants):
 ident=row['id'];scene((0,0,36),(21,-130,15),84,520,700);s=bpy.context.scene;s.name=ident+'_FG_ORPO_SEC_PARTY';master=None;meshcache={};imagecache={};collections=[];qa=[]
 for v in variants:
  src=R/'scenes'/(v['id']+'.blend')
  with bpy.data.libraries.load(str(src),link=False) as (a,b):b.objects=[n for n in a.objects]
  obs=[o for o in b.objects if o and o.type in ['MESH','ARMATURE']];rig=next(o for o in obs if o.type=='ARMATURE')
  if master is None:master=rig;bpy.context.collection.objects.link(master)
  key=v['id'][len(ident)+1:];c=bpy.data.collections.new(key);s.collection.children.link(c);collections.append(c)
  for o in obs:
   if o.type=='ARMATURE':continue
   for mod in o.modifiers:
    if mod.type=='ARMATURE':mod.object=master
   c.objects.link(o)
   for sl in o.material_slots:
    if sl.material and sl.material.use_nodes:
     for node in sl.material.node_tree.nodes:
      if node.type=='TEX_IMAGE' and node.image:
       im=node.image;k=hashlib.sha256(im.packed_file.data).digest() if im.packed_file else im.filepath
       if k in imagecache:node.image=imagecache[k]
       else:imagecache[k]=im
   k=meshkey(o);mats=[sl.material for sl in o.material_slots]
   if k in meshcache:
    o.data=meshcache[k]
    for sl,m in zip(o.material_slots,mats):sl.link='OBJECT';sl.material=m
   else:meshcache[k]=o.data
   assert o.data.uv_layers,(ident,key,o.name)
   for vert in o.data.vertices:
    ww=[g.weight for g in vert.groups if g.weight>1e-7];assert ww and abs(sum(ww)-1)<1e-4
    assert all(o.vertex_groups[g.group].name in master.data.bones for g in vert.groups if g.weight>0)
  if rig!=master:bpy.data.objects.remove(rig,do_unlink=True)
  c.hide_render=key!='fg_trousers';c.hide_viewport=key!='fg_trousers';qa.append({'variant':key,'mesh_objects':sum(o.type=='MESH' for o in c.objects),'uv_weights_names':'PASS'})
  # The temporary saved source is now represented by editable objects in this bundle.
  src.unlink()
 bpy.data.orphans_purge(do_recursive=True)
 code='''import bpy
# Choose one exact collection name below. No Lua and no game-physics claim.
VARIANT = 'fg_trousers'
OPTIONS = '''+repr([c.name for c in collections])+'''
assert VARIANT in OPTIONS
for n in OPTIONS:
 c=bpy.data.collections[n];c.hide_render=(n!=VARIANT);c.hide_viewport=(n!=VARIANT)
'''
 bpy.data.texts.new('SELECT_VARIANT.py').write(code);s['variant_collections']=[c.name for c in collections];s['native_model']=ident;s['stage']='V03 simplified fronts; restored original tall government bands; independent party bands; no native/game acceptance';master['native_header_source']=row['head'];bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0;out=R/'scenes'/(ident+'_all_departments.blend');bpy.ops.wm.save_as_mainfile(filepath=str(out),compress=True)
 result={'model':ident,'sex':row['sex'],'native_bones':len(master.data.bones),'variant_count':len(variants),'variants':qa,'unique_mesh_datablocks':len(meshcache),'shared_images':len(imagecache),'native_header_source':row['head']};(R/'sources'/ident/'ASSEMBLY.json').write_text(json.dumps(result,indent=2))
 # Stream raw SMDs into a per-person ZIP, so 150 source configurations do not
 # occupy the limited workspace twice. Each packed Blender has all choices.
 pack=R/'modelpacks'/(ident+'_uniform_v03.zip')
 with zipfile.ZipFile(pack,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  z.write(out,'scene/'+out.name)
  for p in (R/'sources'/ident).iterdir():z.write(p,'originals/'+p.name)
  for p in sorted((R/'draft').glob(ident+'_*.smd.gz')):
   with gzip.open(p,'rb') as inp,z.open('draft/'+p.name[:-3],'w',force_zip64=True) as dest:shutil.copyfileobj(inp,dest)
 with zipfile.ZipFile(pack) as z:assert z.testzip() is None
 result.update(archive=pack.name,bytes=pack.stat().st_size,sha256=hashlib.sha256(pack.read_bytes()).hexdigest());PACKS.append(result);(R/'PACKS.json').write_text(json.dumps(PACKS,indent=2));out.unlink()
 for p in (R/'draft').glob(ident+'_*.smd.gz'):p.unlink()
 print('MODEL_PACK_COMPLETE',ident,len(variants),result['bytes'],flush=True)

if (R/'PACKS.json').exists() and not os.environ.get('TEST_ONLY'):
 PACKS=json.loads((R/'PACKS.json').read_text());done={p['model'] for p in PACKS if (R/'modelpacks'/p['archive']).exists()};PACKS=[p for p in PACKS if p['model'] in done];RECORDS=[v for v in json.loads((R/'BUILD.json').read_text()) if v.get('native_model') in done]
else:done=set()
for row in ROSTER:
 if row['id'] in done:continue
 if os.environ.get('ONLY_MODEL') and row['id']!=os.environ['ONLY_MODEL']:continue
 ACTIVE=row;lower_options=['trousers'] if row['sex']=='male' else ['trousers','skirt'];jobs=[(d,l,'A','band1') for d in ['fg','orpo','gestapo','komitet'] for l in lower_options]+[('party',l,a,b) for l in lower_options for a in ['A','B'] for b in ['band1','band2']];start=len(RECORDS)
 for dept,lower,accent,bandstyle in jobs:
  if os.environ.get('TEST_ONLY') and (dept,lower,accent,bandstyle)!=('party','trousers','A','band2'):continue
  # Full cohort renders cover all six styles per head. Female skirts are also
  # saved for every department; party skirt views are rendered as well.
  os.environ['NO_RENDER']='1' if (lower=='skirt' and dept!='party') else ''
  if not os.environ['NO_RENDER']:del os.environ['NO_RENDER']
  build(row['sex'],dept,lower,accent,bandstyle)
 if not os.environ.get('TEST_ONLY'):bundle(row,RECORDS[start:])
 (R/'BUILD.json').write_text(json.dumps(RECORDS,ensure_ascii=False,indent=2))
if not os.environ.get('TEST_ONLY'):
 assert os.environ.get('ONLY_MODEL') or len(PACKS)==14
 assert sum(p['variant_count'] for p in PACKS)==(len(RECORDS))
print('ROSTER_PASS_COMPLETE',len(PACKS),'packs',len(RECORDS),'configurations',flush=True)
