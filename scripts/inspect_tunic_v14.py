import bpy,json
from pathlib import Path
O=Path('/home/user/design/v14');r={}
for ob in bpy.data.objects:
 if ob.type!='MESH' or not any(t in ob.name.lower() for t in ['tunic','pocket','collar','zipper']):continue
 me=ob.data;adj={v.index:set() for v in me.vertices}
 for e in me.edges:
  a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 un=set(adj);parts=[]
 while un:
  st=[un.pop()];ids=[]
  while st:
   i=st.pop();ids.append(i)
   for j in adj[i]&un:un.remove(j);st.append(j)
  co=[ob.matrix_world@me.vertices[i].co for i in ids];parts.append({'ids':ids,'count':len(ids),'bbox':[[min(v[k] for v in co),max(v[k] for v in co)] for k in range(3)]})
 r[ob.name]={'vertices':[tuple(ob.matrix_world@v.co) for v in me.vertices],'faces':[{'v':list(p.vertices),'mi':p.material_index} for p in me.polygons],'materials':[s.material.name if s.material else None for s in ob.material_slots],'parts':parts,'uv':[[tuple(uv.data[i].uv) for i in range(len(uv.data))] for uv in me.uv_layers]}
 print(ob.name,len(me.vertices),len(me.polygons),r[ob.name]['materials'],[(p['count'],p['bbox']) for p in parts],flush=True)
(O/'tunic_before.json').write_text(json.dumps(r));print('V14_INSPECT_COMPLETE',flush=True)
