import bpy,json
from pathlib import Path
from mathutils import Vector
R=Path('/home/user');out={}
for tag,p in [('field','design/v15/cyborg_core_field.blend'),('parade','design/v05/cyborg_parade.blend')]:
 bpy.ops.wm.open_mainfile(filepath=str(R/p));rows=[]
 for o in bpy.data.objects:
  if o.type not in ['MESH','ARMATURE'] or o.hide_render:continue
  if o.type=='ARMATURE':continue
  pts=[o.matrix_world@Vector(c) for c in o.bound_box];rows.append({'name':o.name,'source':o.get('source_smd'),'vertices':len(o.data.vertices),'materials':[m.name if m else None for m in o.data.materials],'material_faces':{str(i):sum(p.material_index==i for p in o.data.polygons) for i in set(p.material_index for p in o.data.polygons)},'bounds':[[min(p[i] for p in pts),max(p[i] for p in pts)] for i in range(3)]})
 rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');out[tag]={'objects':rows,'bones':[(b.name,list(rig.matrix_world@b.head_local),list(rig.matrix_world@b.tail_local)) for b in rig.data.bones]}
(R/'design/v16').mkdir(exist_ok=True);(R/'design/v16/inspection.json').write_text(json.dumps(out,indent=2));print('V16_INSPECTION_COMPLETE',flush=True)
