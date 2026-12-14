import bpy,json
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/user/design/v04/human_mounts_v04.blend');rows=[]
for o in bpy.data.objects:
 if o.type!='MESH' or o.hide_render:continue
 pts=[o.matrix_world@Vector(c) for c in o.bound_box]
 if max(p.z for p in pts)<15:rows.append({'object':o.name,'bounds':[[min(p[i] for p in pts),max(p[i] for p in pts)] for i in range(3)],'modifiers':[[m.type,m.object.name if m.type=='ARMATURE' and m.object else None] for m in o.modifiers],'properties':{k:str(v) for k,v in o.items()},'materials':[m.name for m in o.data.materials if m]})
Path('/home/user/design/v15/field_origin_inspect.json').write_text(json.dumps(rows,indent=2));print('FIELD_ORIGIN_INSPECT_COMPLETE',rows,flush=True)
