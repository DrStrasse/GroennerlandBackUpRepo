import bpy
for name in ['04_cap_black_male04','04_tunic','04_epaulette_0']:
 o=bpy.data.objects[name];m=o.data;adj={v.index:set() for v in m.vertices}
 for e in m.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 seen=set();parts=[]
 for v in m.vertices:
  if v.index in seen:continue
  stack=[v.index];seen.add(v.index);ids=[]
  while stack:
   i=stack.pop();ids.append(i)
   for j in adj[i]-seen:stack.append(j);seen.add(j)
  vs=[m.vertices[i].co for i in ids];parts.append((len(ids),[(round(min(v[k] for v in vs),2),round(max(v[k] for v in vs),2)) for k in range(3)]))
 print(name,'COMPONENTS',parts)
 if name=='04_tunic':
  for z in [32,34,36,38,40,42,48,54,58,60,62,64]:
   vs=[v.co for v in m.vertices if abs(v.co.z-z)<.8 and abs(v.co.x)<8]
   if vs:print('TUNIC',z,[(round(min(v[k] for v in vs),2),round(max(v[k] for v in vs),2)) for k in range(3)])
