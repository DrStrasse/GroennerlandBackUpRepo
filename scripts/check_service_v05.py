import bpy,json,hashlib,sys,math
from pathlib import Path
s=bpy.context.scene;O=Path('/home/user/design/v05');role=Path(bpy.data.filepath).stem
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');cyb='cyborg' in role
source='/home/user/forces_output/cwtc/cwtc_workbench.blend' if cyb else '/home/user/output/Groenner_SMD_workbench.blend'
refname='cwtc_cwtc_supersoldierv2_rig' if cyb else 'male_04_rig'
with bpy.data.libraries.load(source,link=False) as (a,b):b.objects=[refname]
reference=b.objects[0]
def sig(o):
 return [(bone.name,bone.parent.name if bone.parent else None,[round(v,7) for row in bone.matrix_local for v in row]) for bone in o.data.bones]
r={'file':role+'.blend','bone_count':len(rig.data.bones),'source_rest_and_hierarchy_unchanged':sig(rig)==sig(reference),'new_meshes':0,'meshes':0,'triangles':0,'unweighted_vertices':0,'bad_weight_sums':0,'max_weights':0,'new_zero_area_triangles':0,'source_zero_area_triangles':0,'noUV_meshes':[],'warnings':[]}
bpy.data.objects.remove(reference,do_unlink=True)
for o in bpy.data.objects:
 if o.type!='MESH' or o.name=='Studio floor' or o.hide_render:continue
 r['meshes']+=1;new=o.name.startswith('V05_');r['new_meshes']+=int(new)
 if not o.data.uv_layers:r['noUV_meshes'].append(o.name)
 o.data.calc_loop_triangles();r['triangles']+=len(o.data.loop_triangles)
 for t in o.data.loop_triangles:
  if t.area<1e-10:r['new_zero_area_triangles' if new else 'source_zero_area_triangles']+=1
 for v in o.data.vertices:
  ws=[g.weight for g in v.groups if g.weight>1e-7];r['unweighted_vertices']+=not bool(ws);r['bad_weight_sums']+=bool(ws) and abs(sum(ws)-1)>.001;r['max_weights']=max(r['max_weights'],len(ws))
# Don't save library append. Record candidly what remains untested.
r['warnings']=['No Source compilation or GMod runtime check.','No final atlas/bake or Source flex export.','Pose intersection and garment/skin tracking not accepted yet.','Neutral geometric service devices are proposed, not established rank insignia.']
(O/(role+'_qa.json')).write_text(json.dumps(r,indent=2,ensure_ascii=False));print('V05_QA',json.dumps(r,ensure_ascii=False),flush=True)
