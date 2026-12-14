import bpy,json,hashlib
from pathlib import Path
R=Path(__file__).resolve().parents[1];rig=bpy.data.objects['army_male_04_rig'];out={'master':'design/v04/human_mounts_v04.blend','scope':'Read-only inventory of real field parts; no new fitting/compilation/runtime acceptance','bones':len(rig.data.bones),'rest_signature':[(b.name,b.parent.name if b.parent else None,[round(v,6) for row in b.matrix_local for v in row]) for b in rig.data.bones],'parts':[]}
for o in bpy.data.objects:
 if o.type not in {'MESH','CURVE','FONT'} or o.name=='Studio floor':continue
 name=o.name.lower();kind='other'
 for pattern,label in [('knee','knee'),('elbow','elbow'),('carrier','vest'),('armor','armor'),('helmet','helmet'),('stahlhelm','helmet'),('pouch','pouch'),('flashlight','light'),('belt','belt'),('holster','holster')]:
  if pattern in name:kind=label;break
 if kind=='other':continue
 bones={};bad=0;unweighted=0;tri=0
 if o.type=='MESH':
  tri=sum(len(p.vertices)-2 for p in o.data.polygons)
  for v in o.data.vertices:
   ws=[g for g in v.groups if g.weight>1e-7];unweighted+=not bool(ws);bad+=bool(ws) and (len(ws)>3 or abs(sum(g.weight for g in ws)-1)>1e-5)
   for g in ws:
    n=o.vertex_groups[g.group].name;bones[n]=bones.get(n,0)+g.weight
 targets=[m.object.name if m.object else None for m in o.modifiers if m.type=='ARMATURE'];out['parts'].append({'object':o.name,'type':o.type,'category':kind,'visible':not o.hide_render,'triangles_base_mesh':tri,'armature_targets':targets,'bone_weight_totals':bones,'bad_weights_base':bad,'unweighted_base':unweighted,'has_uv':bool(o.data.uv_layers) if o.type=='MESH' else None})
out['categories_present']=sorted({p['category'] for p in out['parts']});out['no_automatic_officer_rig_compatibility_claim']=True
(R/'reports/field_parts.json').write_text(json.dumps(out,indent=2));print('FIELD_PARTS_AUDITED',len(out['parts']),out['categories_present'],flush=True)
