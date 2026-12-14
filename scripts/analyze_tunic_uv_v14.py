import json,collections
from pathlib import Path
O=Path('/home/user/design/v14');r=json.load(open(O/'tunic_before.json'))['04_tunic'];vs=r['vertices'];fs=r['faces'];uv=r['uv'][0];es=collections.defaultdict(list);j=0
for i,f in enumerate(fs):
 f['uv']=uv[j:j+len(f['v'])];j+=len(f['v'])
 for a,b in zip(range(len(f['v'])),list(range(1,len(f['v'])))+[0]):
  va,vb=f['v'][a],f['v'][b];es[tuple(sorted((va,vb)))].append((i,{va:f['uv'][a],vb:f['uv'][b]}))
adj={i:set() for i in range(len(fs))}
for k,ls in es.items():
 if len(ls)!=2:continue
 a,b=ls
 if all(sum(abs(x-y) for x,y in zip(a[1][v],b[1][v]))<1e-5 for v in k):adj[a[0]].add(b[0]);adj[b[0]].add(a[0])
un=set(adj);groups=[]
while un:
 st=[un.pop()];ids=[]
 while st:
  i=st.pop();ids.append(i)
  for j in adj[i]&un:un.remove(j);st.append(j)
 vv={v for i in ids for v in fs[i]['v']};co=[vs[i] for i in vv];groups.append({'faces':ids,'count':len(ids),'bbox':[[min(v[k] for v in co),max(v[k] for v in co)] for k in range(3)],'materials':dict(collections.Counter(fs[i]['mi'] for i in ids))})
groups.sort(key=lambda g:-g['count']);(O/'uv_islands.json').write_text(json.dumps(groups,indent=2))
for j,g in enumerate(groups):print(j,g['count'],g['bbox'],g['materials'])
