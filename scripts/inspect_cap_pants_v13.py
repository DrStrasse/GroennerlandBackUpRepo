import bpy,json
from pathlib import Path
from mathutils import Vector
O=Path('/home/user/design/v13');r={}
for name in ['V07_CAP_CROWN_AND_BAND','V07_CAP_VISOR_BLACK','04_pants_slacks']:
 o=bpy.data.objects[name];me=o.data;adj={v.index:set() for v in me.vertices}
 for e in me.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 unseen=set(adj);parts=[]
 while unseen:
  stack=[unseen.pop()];ids=[]
  while stack:
   i=stack.pop();ids.append(i)
   for j in adj[i]&unseen:unseen.remove(j);stack.append(j)
  cs=[o.matrix_world@me.vertices[i].co for i in ids];parts.append({'ids':ids,'vertices':len(ids),'bbox':[[min(v[k] for v in cs),max(v[k] for v in cs)] for k in range(3)]})
 r[name]={'parts':parts,'vertices':[tuple(o.matrix_world@v.co) for v in me.vertices],'faces':[{'v':list(p.vertices),'material':p.material_index,'smooth':p.use_smooth} for p in me.polygons],'materials':[sl.material.name if sl.material else None for sl in o.material_slots]}
(O/'geometry_before.json').write_text(json.dumps(r,indent=2));print('V13_INSPECT_COMPLETE',flush=True)
