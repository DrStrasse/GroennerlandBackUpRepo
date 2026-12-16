import json,math,collections
from pathlib import Path
root=Path(__file__).resolve().parents[1];models=json.loads((root/'metadata/models.json').read_text());report=[]
def sub(a,b):return tuple(a[i]-b[i] for i in range(3))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def dot(a,b):return sum(x*y for x,y in zip(a,b))
for r in models:
 p=(root/r['qc']).parent/'collision.smd';ls=p.read_text().split('triangles\n')[1].splitlines();vs=[];faces=[];lookup={}
 for i in range(0,len(ls)-1,4):
  face=[]
  for l in ls[i+1:i+4]:
   v=tuple(round(float(x),5) for x in l.split()[1:4])
   if v not in lookup:lookup[v]=len(vs);vs.append(v)
   face.append(lookup[v])
  faces.append(face)
 parent=list(range(len(vs)))
 def find(x):
  while x!=parent[x]:parent[x]=parent[parent[x]];x=parent[x]
  return x
 for a,b,c in faces:
  for x in [b,c]:parent[find(x)]=find(a)
 groups=collections.defaultdict(list)
 for f in faces:groups[find(f[0])].append(f)
 volumes=[]
 for fs in groups.values():
  edges=collections.Counter(tuple(sorted((f[i],f[(i+1)%3]))) for f in fs for i in range(3));assert set(edges.values())=={2},(r['name'],'not watertight')
  pts={vi for f in fs for vi in f};center=tuple(sum(vs[j][i] for j in pts)/len(pts) for i in range(3));vol=0
  for f in fs:
   a,b,c=[sub(vs[j],center) for j in f];n=cross(sub(b,a),sub(c,a));vol+=dot(a,cross(b,c))/6
   length=math.sqrt(dot(n,n));assert length>1e-8
   for j in pts:assert dot(n,sub(sub(vs[j],center),a))/length<.005,(r['name'],'nonconvex')
  assert vol>.00001,(r['name'],'negative/zero volume');volumes.append(vol)
 assert len(groups)==r['collision_convex_islands'],(r['name'],len(groups),r['collision_convex_islands'])
 report.append({'model':r['name'],'convex_hulls':len(groups),'all_closed_manifold':True,'all_convex':True,'positive_volumes_su3':[round(v,5) for v in volumes]})
(root/'metadata/COLLISION_SOURCE_QA.json').write_text(json.dumps({'status':'PASS','native_vphysics_test':False,'models':report},indent=2));print('COLLISION_SOURCE_PASS',len(report))
