import bpy
for namepart in ['CWTC_SS_Body','CWTC_SS_Head']:
 o=next(o for o in bpy.data.objects if o.type=='MESH' and o.get('source_smd')==namepart+'.smd');m=o.data;adj={v.index:set() for v in m.vertices}
 for e in m.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 seen=set();parts=[]
 for v in m.vertices:
  if v.index in seen:continue
  st=[v.index];seen.add(v.index);ids=[]
  while st:
   i=st.pop();ids.append(i)
   for j in adj[i]-seen:st.append(j);seen.add(j)
  vs=[m.vertices[i].co for i in ids];parts.append((len(ids),[(round(min(v[k] for v in vs),2),round(max(v[k] for v in vs),2)) for k in range(3)]))
 print(namepart,'COMPONENTS',sorted(parts,reverse=True)[:50])
