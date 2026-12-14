"""Source compilation-workbench export via actual Blender Source Tools. Not a production release."""
import bpy,bmesh,sys,json,math,re,struct
from pathlib import Path
from mathutils import Vector
from mathutils.kdtree import KDTree
sys.path.insert(0,'/home/user/tools/BlenderSourceTools')
import io_scene_valvesource
io_scene_valvesource.register()
from io_scene_valvesource.utils import State
ROOT=Path('/home/user');tag=sys.argv[sys.argv.index('--')+1];O=ROOT/'design/v16/export_work';ident,fam,role=tag.split('_');family='CORE';human=False;isfield=True;rel=Path('cyborgs/core')/role;D=O/'modelsrc'/rel/'mesh';D.mkdir(parents=True,exist_ok=True);T=O/'materialsrc'/rel;T.mkdir(parents=True,exist_ok=True);runtime='models/groennerland/'+rel.as_posix();modelname='groennerland/'+rel.as_posix()+'.mdl'
s=bpy.context.scene;rig=next(m.object for ob in bpy.data.objects if ob.type=='MESH' and not ob.hide_render for m in ob.modifiers if m.type=='ARMATURE' and m.object);bpy.context.preferences.edit.use_global_undo=False;bpy.app.debug_value=2
rig.data.vs.implicit_zero_bone=False
for p in rig.pose.bones:p.rotation_euler=(0,0,0)
bpy.context.view_layer.update()
for o in list(bpy.data.objects):
 if o.type not in {'ARMATURE','MESH'} or o.name=='Studio floor' or (o.type=='ARMATURE' and o!=rig) or (isfield and o.type=='MESH' and o.hide_render) or (o.name.startswith('V10_RANK_') and o.get('family')!=family):bpy.data.objects.remove(o,do_unlink=True)
for o in bpy.data.objects:
 o.hide_set(False);o.hide_render=False;o.vs.export=False
 if o.type=='MESH' and o.data.shape_keys:o.shape_key_clear()
report={'variant':tag,'purpose':'Compilation diagnostic candidate, NOT production LOD/bake/runtime acceptance','exporter':'Blender Source Tools','bones':len(rig.data.bones),'rank_reduction':[],'blockers':['No studiomdl runtime in this sandbox: compilation not executed','Eyes baked static for diagnostic view, no engine eyeball tracking','Source flex/VTA wiring and production animation not included in this diagnostic QC','Rank braid diagnostic decimation, final high-to-low normal bake and LOD review pending','Simple ragdoll physics remains separate pending verified convex hulls','Palette shader approximates Blender materials, not render parity'],'bodygroups':[]}
# Keep master geometry untouched on disk; only the export copy is reduced.
for o in list(bpy.data.objects):
 if o.type!='MESH':continue
 o.data=o.data.copy()
 if o.name.startswith('V10_RANK_') and o.get('rank_id',0)>=9:
  before=sum(len(p.vertices)-2 for p in o.data.polygons)
  mod=o.modifiers.new('V11_diagnostic_only_reduction','DECIMATE');mod.ratio=min(1,2400/before);mod.use_collapse_triangulate=True
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);o.select_set(False)
  after=sum(len(p.vertices)-2 for p in o.data.polygons);report['rank_reduction'].append({'name':o.name,'triangles_before':before,'triangles_after':after})
# Reduce V13 geometric cap braid on export copy only. Original V15 master stays exact.
for ob in list(bpy.data.objects):
 if ob.type=='MESH' and ob.name.startswith('V13_CAP_CORD') and len(ob.data.polygons)>30:
  before=sum(len(p.vertices)-2 for p in ob.data.polygons);mod=ob.modifiers.new('V15_diagnostic_cap_braid_reduction','DECIMATE');mod.ratio=.16;mod.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);ob.select_set(False);report['rank_reduction'].append({'name':ob.name,'triangles_before':before,'triangles_after':sum(len(p.vertices)-2 for p in ob.data.polygons),'kind':'diagnostic cap braid; final bake/LOD still pending'})
# Human field export: keep body topology, simplify accessories to a diagnostic budget.
field_category={ob.name:(ob.get('V16_gear_group') or ('power' if ob.get('source_smd')=='Back_SS_Power.smd' else 'helmet' if ob.get('source_smd')=='CWTC_SS_Shtalhelm.smd' else 'body')) for ob in bpy.data.objects if ob.type=='MESH'}
if human and isfield:
 def classify(ob):
  n=ob.name.lower()
  if any(x in n for x in ['reference','hands','pants','tunic','wehrmachtbody']):return 'body'
  if 'knee' in n:return 'knee'
  if any(x in n for x in ['helmet','stahlhelm','headset','goggle','eyewear','earcup','lamp','chin_','face_']):return 'helmet'
  if any(x in n for x in ['belt','holster','pouch','waist','pack']):return 'belt'
  if any(x in n for x in ['vest','chest','sternum','shoulder','torso','collar','carrier']):return 'vest'
  return 'gear'
 fobjs=[ob for ob in bpy.data.objects if ob.type=='MESH'];field_category={ob.name:classify(ob) for ob in fobjs};base=sum(sum(len(p.vertices)-2 for p in ob.data.polygons) for ob in fobjs if field_category[ob.name]=='body');gear=sum(sum(len(p.vertices)-2 for p in ob.data.polygons) for ob in fobjs if field_category[ob.name]!='body');ratio=min(1,max(.07,(27000-base)/max(1,gear)))
 report['field_export_gear_reduction']={'protected_body_triangles':base,'accessory_triangles_before':gear,'ratio':ratio,'purpose':'Diagnostic only; separate gear categories on same skeleton, final bake/LOD and contact review pending'}
 for ob in fobjs:
  tri=sum(len(p.vertices)-2 for p in ob.data.polygons)
  if field_category[ob.name]=='body' or tri<40:continue
  mod=ob.modifiers.new('V15_field_accessory_diagnostic_reduction','DECIMATE');mod.ratio=ratio;mod.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);ob.select_set(False)
# Export-only normals consolidation for legacy boards and curve-detail reduction; masters remain exact.
for o in list(bpy.data.objects):
 if o.type!='MESH':continue
 if o.name.startswith('V10_RANK_') and o.get('rank_id',0)<9:
  for p in o.data.polygons:p.use_smooth=True
 if o.name.startswith(('V05_','V06_')) and len(o.data.polygons)>100:
  before=sum(len(p.vertices)-2 for p in o.data.polygons);mod=o.modifiers.new('V11_curve_detail_diagnostic_reduction','DECIMATE');mod.ratio=.40;mod.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);o.select_set(False)
  report['rank_reduction'].append({'name':o.name,'triangles_before':before,'triangles_after':sum(len(p.vertices)-2 for p in o.data.polygons),'kind':'export-only old curve/detail simplification'})
# Decimation of flexible curves can merge 3+3 bone influences. Re-prune and normalize the export copy.
for ob in bpy.data.objects:
 if ob.type!='MESH':continue
 for vert in ob.data.vertices:
  best=sorted([(g.group,g.weight) for g in vert.groups if g.weight>1e-8],key=lambda p:-p[1])[:3];total=sum(w for g,w in best)
  if not best:raise RuntimeError('Unweighted export vertex: '+ob.name)
  for group in ob.vertex_groups:group.remove([vert.index])
  for gid,w in best:ob.vertex_groups[gid].add([vert.index],w/total,'REPLACE')
# Bake real existing procedural eye appearance to their original UVs for the static diagnostic.
head=bpy.data.objects.get(s.get('V15_head_object','04_male_04')) or next((ob for ob in bpy.data.objects if ob.type=='MESH' and any(sl.material and 'eyeball' in sl.material.name for sl in ob.material_slots)),None);eye_mats=[sl.material for sl in (head.material_slots if head else []) if sl.material and 'eyeball' in sl.material.name]
if eye_mats:
 # Original Source eyeballs have no usable iris UVs. Create actual planar eye UVs on the export head only.
 uv=head.data.uv_layers.active or head.data.uv_layers.new(name='UVMap')
 for m in eye_mats:
  faces=[p for p in head.data.polygons if head.material_slots[p.material_index].material==m];ids={i for p in faces for i in p.vertices};coords=[head.data.vertices[i].co for i in ids];xmin=min(p.x for p in coords);xmax=max(p.x for p in coords);zmin=min(p.z for p in coords);zmax=max(p.z for p in coords)
  for p in faces:
   for vi,li in zip(p.vertices,p.loop_indices):
    co=head.data.vertices[vi].co;uv.data[li].uv=((co.x-xmin)/(xmax-xmin),(co.z-zmin)/(zmax-zmin))
 s.render.engine='CYCLES';s.cycles.samples=4;s.render.threads_mode='FIXED';s.render.threads=1
 eye=head.copy();eye.data=head.data.copy();s.collection.objects.link(eye);eye.name='V11_eye_bake_temp'
 # Keep the complete head bounds: Generated coordinates of the existing eye shader depend on them.
 dummy=[]
 for m in eye.data.materials:
  if m and m not in eye_mats:
   im=bpy.data.images.new('V11_dummy_bake_'+m.name,32,32,alpha=False);node=m.node_tree.nodes.new('ShaderNodeTexImage');node.image=im;m.node_tree.nodes.active=node;dummy.append((m,node,im))
 bakeimages={}
 for i,m in enumerate(eye_mats):
  im=bpy.data.images.new(f'eye_static_{i}',256,256,alpha=False);im.generated_color=(.9,.9,.9,1);n=m.node_tree.nodes.new('ShaderNodeTexImage');n.image=im;m.node_tree.nodes.active=n;bakeimages[m.name]=im
 bpy.ops.object.select_all(action='DESELECT');eye.select_set(True);bpy.context.view_layer.objects.active=eye
 bpy.ops.object.bake(type='DIFFUSE',pass_filter={'COLOR'},margin=6,use_clear=True)
 bpy.data.objects.remove(eye,do_unlink=True)
 for m,node,im in dummy:m.node_tree.nodes.remove(node);bpy.data.images.remove(im)
 for m in eye_mats:
  p=m.node_tree.nodes.get('Principled BSDF')
  for link in list(p.inputs['Base Color'].links):m.node_tree.links.remove(link)
  tx=next(n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image==bakeimages[m.name]);m.node_tree.links.new(tx.outputs['Color'],p.inputs['Base Color'])
# Consolidate constant-color materials into a single swatch atlas, with exact per-face UV cells.
used=[]
for o in bpy.data.objects:
 if o.type=='MESH':
  for p in o.data.polygons:
   m=o.material_slots[p.material_index].material
   if m and m not in used:used.append(m)
def image_upstream(sock,seen=None):
 seen=set() if seen is None else seen
 for link in sock.links:
  n=link.from_node
  if n in seen:continue
  seen.add(n)
  if n.type=='TEX_IMAGE' and n.image:return n.image
  for inp in n.inputs:
   im=image_upstream(inp,seen)
   if im:return im
 return None
flats=[];textured={};colors={}
for m in used:
 p=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None) if m.use_nodes else None
 im=image_upstream(p.inputs['Base Color']) if p else None
 if im:textured[m.name]=im
 else:flats.append(m);colors[m.name]=tuple(p.inputs['Base Color'].default_value[:3]) if p else tuple(m.diffuse_color[:3])
# A 16x16 grid allows future consolidation without adding Source materials.
N=256;cell=N//16;pixels=[0.]*(N*N*4)
for k,m in enumerate(flats):
 x0=(k%16)*cell;y0=(k//16)*cell;c=colors[m.name]
 for y in range(y0,y0+cell):
  for x in range(x0,x0+cell):pixels[(y*N+x)*4:(y*N+x)*4+4]=[*c,1.]
atlas=bpy.data.images.new('V11_palette',N,N,alpha=False);atlas.pixels.foreach_set(pixels);atlas.update();atlas.filepath_raw=str(T/'palette.png');atlas.file_format='PNG';atlas.save()
pm=bpy.data.materials.new('palette');pm.use_nodes=True;tx=pm.node_tree.nodes.new('ShaderNodeTexImage');tx.image=atlas;pm.node_tree.links.new(tx.outputs['Color'],pm.node_tree.nodes.get('Principled BSDF').inputs['Base Color'])
texture_map={}
for k,(old,im) in enumerate(textured.items()):
 name='tex_'+str(k).zfill(2);p=T/(name+'.png');im.filepath=bpy.path.abspath(im.filepath);im.reload() if not im.has_data and im.source=='FILE' else None;im.file_format='PNG';im.save(filepath=str(p));m=bpy.data.materials[old];m.name=name;texture_map[old]={'material':name,'source_image':im.name,'file':p.name}
for o in bpy.data.objects:
 if o.type!='MESH':continue
 old=[sl.material for sl in o.material_slots];flatindex={m.name:i for i,m in enumerate(flats)};uv=o.data.uv_layers.active or o.data.uv_layers.new(name='UVMap');mats=[pm]+[m for m in old if m not in flats and m is not None]
 for p in o.data.polygons:
  m=old[p.material_index]
  if m in flats:
   k=flatindex[m.name];u=((k%16)+.5)/16;v=((k//16)+.5)/16
   for j,li in enumerate(p.loop_indices):
    vi=p.vertices[j];a=(vi*.618033988749895)%1;b=(math.sin(vi*12.9898+4.2)*43758.5453)%1
    uv.data[li].uv=(u+.026*(a-.5),v+.026*(b-.5))
   p.material_index=0
  else:p.material_index=mats.index(m)
 indices=[p.material_index for p in o.data.polygons]
 o.data.materials.clear()
 for m in mats:o.data.materials.append(m)
 for p,idx in zip(o.data.polygons,indices):p.material_index=idx
 for sl in o.material_slots:sl.link='DATA'
# BST subtracts an unparented object's own location as its top-parent origin.
# Parent ALL export meshes to the common rig, preserving their world transforms.
# This prevents scattered independent accessories collapsing to the origin.
for ob in bpy.data.objects:
 if ob.type!='MESH':continue
 mw=ob.matrix_world.copy();ob.parent=rig;ob.parent_type='OBJECT';ob.parent_bone='';ob.matrix_world=mw
 if not any(m.type=='ARMATURE' and m.object==rig for m in ob.modifiers):
  mod=ob.modifiers.new('V15 explicit common export armature','ARMATURE');mod.object=rig
bpy.context.view_layer.update()
geometry_checks=[]
def verify_export(c):
 deps=bpy.context.evaluated_depsgraph_get();pts=[]
 for ob in c.objects:
  if ob.type!='MESH':continue
  eo=ob.evaluated_get(deps);me=eo.to_mesh();used={i for p in me.polygons for i in p.vertices};pts.extend(eo.matrix_world@me.vertices[i].co-rig.location for i in used);eo.to_mesh_clear()
 path=D/(c.name+'.smd');lines=path.read_text().splitlines();i=lines.index('triangles')+1;actual=[]
 while lines[i]!='end':
  actual.extend(Vector(tuple(map(float,lines[i+j].split()[1:4]))) for j in range(1,4));i+=4
 def tree(ps):
  k=KDTree(len(ps))
  for i,p in enumerate(ps):k.insert(p,i)
  k.balance();return k
 expected_tree=tree(pts);actual_tree=tree(actual);a=max(expected_tree.find(p)[2] for p in actual);b=max(actual_tree.find(p)[2] for p in pts);entry={'smd':path.name,'max_export_to_scene':a,'max_scene_to_export':b,'pass':max(a,b)<1e-4};geometry_checks.append(entry)
 assert entry['pass'],('EXPORT_TRANSFORM_MISMATCH',entry)
# Explicit source groups: each SMD includes BOTH shoulders; no independent left/right selection.
for o in bpy.data.objects:o.vs.export=False
s.vs.export_path=str(D);s.vs.export_format='SMD';s.vs.smd_format='SOURCE';s.vs.up_axis='Z';s.vs.qc_compile=False
main=bpy.data.collections.new('body');s.collection.children.link(main)
allbody=[o for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('V10_RANK_')];body=[o for o in allbody if field_category.get(o.name,'body')=='body']
for o in body:main.objects.link(o);o.vs.export=True
bpy.ops.object.select_all(action='DESELECT');bpy.context.view_layer.objects.active=body[0];State.update_scene();assert bpy.ops.export_scene.smd(collection=main.name)=={'FINISHED'};verify_export(main)
field_parts=[]
for category in sorted(set(field_category.values())-{'body'}):
 c=bpy.data.collections.new('part_'+category);s.collection.children.link(c);members=[ob for ob in allbody if field_category[ob.name]==category]
 for ob in members:c.objects.link(ob);ob.vs.export=True
 State.update_scene();assert bpy.ops.export_scene.smd(collection=c.name)=={'FINISHED'};verify_export(c);field_parts.append({'category':category,'smd':c.name+'.smd','objects':[ob.name for ob in members]})
report['field_parts']=field_parts
hasranks=any(ob.name.startswith('V10_RANK_') for ob in bpy.data.objects)
for i in range(17) if hasranks else []:
 c=bpy.data.collections.new(f'rank_{i:02d}');s.collection.children.link(c);pair=[bpy.data.objects[f'V10_RANK_{family}_{i:02d}_{side}'] for side in ['L','R']]
 for o in pair:c.objects.link(o);o.vs.export=True
 State.update_scene();assert bpy.ops.export_scene.smd(collection=c.name)=={'FINISHED'};verify_export(c)
 report['bodygroups'].append({'name':f'epaulette_{i:02d}','file':c.name+'.smd','default_state':0,'enabled_on_default':i==0,'pair':True})
# Use the exported reference skeleton for a one-frame diagnostic idle. No fabricated engine animations.
text=(D/'body.smd').read_text();header=text.split('triangles')[0];(D/'idle.smd').write_text(header)
qc=['// V11 diagnostic compilation workbench. Read SOURCE_STATUS.md before compiling.','$modelname "'+modelname+'"','$surfaceprop "cloth"','$contents "solid"','$cdmaterials "'+runtime+'/"','$body "uniform" "body.smd"']
for part in field_parts:qc+=['$bodygroup "'+part['category']+'"','{','    studio "'+part['smd']+'"','    blank','}']
for i in range(17) if hasranks else []:
 states=['studio "rank_00.smd"','blank'] if i==0 else ['blank',f'studio "rank_{i:02d}.smd"']
 qc+=['$bodygroup "epaulette_%02d"'%i,'{',*['    '+st for st in states],'}']
qc+=['$sequence "reference" "idle.smd" fps 1','$illumposition 0 0 38']
(D/'uniform_diagnostic.qc').write_text('\n'.join(qc)+'\n')
for name in ['palette']+[v['material'] for v in texture_map.values()]:
 (T/(name+'.vmt')).write_text('"VertexLitGeneric"\n{\n    "$basetexture" "'+runtime+'/'+name+'"\n    "$model" "1"\n    "$phong" "0"\n}\n')
report['export_scene_coordinate_checks']=geometry_checks
report['layout']={'rel':rel.as_posix(),'runtime':runtime,'modelname':modelname};report['source_master']=bpy.data.filepath;report['static_reference_only']=True;report['independent_rank_bodygroups']=hasranks;report['texture_map']=texture_map;report['flat_colors']=colors;report['source_materials']=1+len(texture_map);report['master_blend_unchanged']=True
report['export_input_mesh_vertices']=sum(len(o.data.vertices) for o in body)+sum(len(ob.data.vertices) for ob in bpy.data.objects if ob.type=='MESH' and ob.name.startswith('V10_RANK_'))
(D/'export_report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2))
print('V16_SOURCE_EXPORT_COMPLETE',tag,report['export_input_mesh_vertices'],flush=True)

# Keep QC and input paths relative, no sandbox paths in compiler directives.
P=D.parent;(P/'anim').mkdir(exist_ok=True);(D/'idle.smd').replace(P/'anim/idle.smd');qc=(D/'uniform_diagnostic.qc').read_text().replace('"body.smd"','"mesh/body.smd"').replace('"idle.smd"','"anim/idle.smd"');import re
qc=re.sub(r'"((?:rank_\d+|part_[a-z_]+)\.smd)"',r'"mesh/\1"',qc);qc=qc.replace('V11 diagnostic compilation workbench','V15 diagnostic manual compilation candidate');(P/'uniform_diagnostic.qc').write_text(qc);(D/'uniform_diagnostic.qc').unlink();(D/'export_report.json').replace(P/'export_report.json');print('V16_LAYOUT_EXPORT_COMPLETE',tag,flush=True)
