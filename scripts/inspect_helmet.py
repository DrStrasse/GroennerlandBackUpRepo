import bpy,json,collections
from mathutils import Vector
h=next(o for o in bpy.data.objects if o.type=='MESH' and 'stahlhelm_04_male' in o.name)
adj={v.index:set() for v in h.data.vertices}
for e in h.data.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
seen=set()
for v in h.data.vertices:
 if v.index in seen:continue
 st=[v.index];seen.add(v.index);ids=[]
 while st:
  i=st.pop();ids.append(i)
  for j in adj[i]-seen:st.append(j);seen.add(j)
 vs=[h.data.vertices[i].co for i in ids]
 print('COMP',len(ids),'min',[round(min(v[k] for v in vs),3) for k in range(3)],'max',[round(max(v[k] for v in vs),3) for k in range(3)])
head=next(o for o in bpy.data.objects if o.type=='MESH' and 'male_04_reference' in o.name)
print('SHAPES',head.data.shape_keys)
for m in head.data.materials:
 if 'eyeball' in m.name:
  print('EYE',m.name)
  for n in m.node_tree.nodes:print(n.type,n.name,'image',n.image.name if n.type=='TEX_IMAGE' and n.image else '', 'base',tuple(n.inputs['Base Color'].default_value) if n.type=='BSDF_PRINCIPLED' else '')
for z in [60.5,61.5,62.5,63.5,64.5,65.5,66.5,67.5,68.5]:
 vs=[v.co for v in head.data.vertices if abs(v.co.z-z)<.4]
 if vs:print('HEAD_Z',z,[(round(min(v[i] for v in vs),3),round(max(v[i] for v in vs),3)) for i in range(3)])
