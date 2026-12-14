import bpy,json
from pathlib import Path
from mathutils import Vector
bpy.ops.wm.open_mainfile(filepath='/home/user/design/v04/human_mounts_v04.blend');rows=[];deps=bpy.context.evaluated_depsgraph_get()
for o in bpy.data.objects:
 if o.type!='MESH' or o.hide_render or o.name=='Studio floor':continue
 for evaluated in [False,True]:
  eo=o.evaluated_get(deps) if evaluated else o;me=eo.to_mesh() if evaluated else o.data;n=len(me.vertices);pa=list(range(n))
  def root(i):
   while pa[i]!=i:pa[i]=pa[pa[i]];i=pa[i]
   return i
  for e in me.edges:
   a,b=map(root,e.vertices);pa[b]=a
  groups={}
  for v in me.vertices:groups.setdefault(root(v.index),[]).append(v.index)
  for ids in groups.values():
   pts=[o.matrix_world@me.vertices[i].co for i in ids]
   if max(p.z for p in pts)<10:rows.append({'object':o.name,'evaluated':evaluated,'vertices':len(ids),'bounds':[[min(p[i] for p in pts),max(p[i] for p in pts)] for i in range(3)]})
  if evaluated:eo.to_mesh_clear()
Path('/home/user/design/v15/field_component_inspect.json').write_text(json.dumps(rows,indent=2));print('FIELD_COMPONENT_INSPECT_COMPLETE',rows,flush=True)
