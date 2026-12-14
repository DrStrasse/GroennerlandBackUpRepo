import bpy,json
from pathlib import Path
O=Path('/home/user/design/v15');r={}
for path in ['design/v14/fg_parade.blend','design/v04/human_mounts_v04.blend','design/v01/cyborg_field.blend','design/v05/cyborg_parade.blend']:
 bpy.ops.wm.open_mainfile(filepath='/home/user/'+path);d={}
 for o in bpy.data.objects:
  if o.type=='MESH' and (any(x in o.name for x in ['CAP_DEVICE','04_male','04_hands']) or (not o.hide_render and any(x in o.name.lower() for x in ['cap','head','badge']))):
   d[o.name]={'verts':[tuple(o.matrix_world@v.co) for v in o.data.vertices],'faces':[list(p.vertices) for p in o.data.polygons],'materials':[m.name if m else None for m in o.data.materials],'hide_render':o.hide_render,'matrix':list(map(list,o.matrix_world)),'modifiers':[(m.name,m.type) for m in o.modifiers]}
 r[path]=d;print('INSPECT_V15',path,[(n,len(x['verts']),x['materials']) for n,x in d.items()],flush=True)
(O/'inspection.json').write_text(json.dumps(r));print('V15_INSPECT_COMPLETE',flush=True)
