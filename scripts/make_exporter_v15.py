from pathlib import Path
# Historical bootstrap only: the final exporter has later field/transform fixes.
p=Path('/home/user/scripts/export_uniform_v15.py')
if p.exists() and 'export_scene_coordinate_checks' in p.read_text():
 raise SystemExit('Refusing to overwrite final V15 exporter with the historical bootstrap. Run export_uniform_v15.py instead.')
R=Path('/home/user');s=(R/'scripts/prepare_source_v11.py').read_text();a=s.index("ROOT=Path('/home/user')");b=s.index("s=bpy.context.scene;rig=",a)
s=s[:a]+'''ROOT=Path('/home/user');tag=sys.argv[sys.argv.index('--')+1];O=ROOT/'compile/v15';ident,fam,role=tag.split('_');family=fam.upper();human=ident.startswith('male');isfield=role=='field';rel=Path('humans')/('male_'+ident[-2:])/fam/role if human else Path('cyborgs')/fam/role;D=O/'modelsrc'/rel/'mesh';D.mkdir(parents=True,exist_ok=True);T=O/'materialsrc'/rel;T.mkdir(parents=True,exist_ok=True);runtime='models/groennerland/'+rel.as_posix();modelname='groennerland/'+rel.as_posix()+'.mdl'
''' +s[b:]
s=s.replace("rig=bpy.data.objects['male_04_rig']", "rig=next(m.object for ob in bpy.data.objects if ob.type=='MESH' and not ob.hide_render for m in ob.modifiers if m.type=='ARMATURE' and m.object)")
s=s.replace("if o.type not in {'ARMATURE','MESH'} or o.name=='Studio floor'", "if o.type not in {'ARMATURE','MESH'} or o.name=='Studio floor' or (o.type=='ARMATURE' and o!=rig) or (isfield and o.type=='MESH' and o.hide_render)")
s=s.replace("head=bpy.data.objects['04_male_04'];eye_mats=", "head=bpy.data.objects.get(s.get('V15_head_object','04_male_04')) or next((ob for ob in bpy.data.objects if ob.type=='MESH' and any(sl.material and 'eyeball' in sl.material.name for sl in ob.material_slots)),None);eye_mats=")
s=s.replace("for sl in head.material_slots if sl.material", "for sl in (head.material_slots if head else []) if sl.material")
# Export-only braid reduction is explicitly not an accepted final normal bake.
a=s.index('# Export-only normals consolidation')
s=s[:a]+'''# Reduce V13 geometric cap braid on export copy only. Original V15 master stays exact.
for ob in list(bpy.data.objects):
 if ob.type=='MESH' and ob.name.startswith('V13_CAP_CORD') and len(ob.data.polygons)>30:
  before=sum(len(p.vertices)-2 for p in ob.data.polygons);mod=ob.modifiers.new('V15_diagnostic_cap_braid_reduction','DECIMATE');mod.ratio=.16;mod.use_collapse_triangulate=True;bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);ob.select_set(False);report['rank_reduction'].append({'name':ob.name,'triangles_before':before,'triangles_after':sum(len(p.vertices)-2 for p in ob.data.polygons),'kind':'diagnostic cap braid; final bake/LOD still pending'})
''' + s[a:]
a=s.index('for i in range(17):\n c=bpy.data.collections.new');b=s.index('# Use the exported reference',a)
s=s[:a]+"hasranks=any(ob.name.startswith('V10_RANK_') for ob in bpy.data.objects)\n"+s[a:b].replace('range(17)','range(17) if hasranks else []')+s[b:]
s=s.replace('for i in range(17):\n states=', 'for i in range(17) if hasranks else []:\n states=')
s=s.replace("'groennerland/v11/'+tag", "'groennerland/v11/'+tag")
s=s.replace("'$modelname \"groennerland/v11/'+tag+'.mdl\"'", "'$modelname \"'+modelname+'\"'")
s=s.replace("'$cdmaterials \"models/groennerland/v11/'+tag+'/\"'", "'$cdmaterials \"'+runtime+'/\"'")
s=s.replace("'models/groennerland/v11/'+tag+'/'", "runtime+'/'")
# Fix remaining VMT path literal assembled inside a longer string.
s=s.replace("models/groennerland/v11/'+tag+'/'", "'+runtime+'/'")
a=s.index('# Mutually exclusive selector');b=s.index('for name in [\'palette\']',a)
s=s[:a]+s[b:]
s=s.replace("sum(len(bpy.data.objects[f'V10_RANK_{family}_{i:02d}_{side}'].data.vertices) for i in range(17) for side in ['L','R'])", "sum(len(ob.data.vertices) for ob in bpy.data.objects if ob.type=='MESH' and ob.name.startswith('V10_RANK_'))")
s=s.replace("report['texture_map']=texture_map", "report['layout']={'rel':rel.as_posix(),'runtime':runtime,'modelname':modelname};report['source_master']=bpy.data.filepath;report['static_reference_only']=True;report['independent_rank_bodygroups']=hasranks;report['texture_map']=texture_map")
s=s.replace("print('V11_SOURCE_EXPORT_COMPLETE'", "print('V15_SOURCE_EXPORT_COMPLETE'")
s+='''
# Keep QC and input paths relative, no sandbox paths in compiler directives.
P=D.parent;(P/'anim').mkdir(exist_ok=True);(D/'idle.smd').replace(P/'anim/idle.smd');qc=(D/'uniform_diagnostic.qc').read_text().replace('"body.smd"','"mesh/body.smd"').replace('"idle.smd"','"anim/idle.smd"');import re
qc=re.sub(r'"(rank_\\d+\\.smd)"',r'"mesh/\\1"',qc);qc=qc.replace('V11 diagnostic compilation workbench','V15 diagnostic manual compilation candidate');(P/'uniform_diagnostic.qc').write_text(qc);(D/'uniform_diagnostic.qc').unlink();(D/'export_report.json').replace(P/'export_report.json');print('V15_LAYOUT_EXPORT_COMPLETE',tag,flush=True)
'''
(R/'scripts/export_uniform_v15.py').write_text(s)
