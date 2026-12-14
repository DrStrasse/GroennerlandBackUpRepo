import bpy,json
from mathutils import Vector
r={}
for o in bpy.data.objects:
 if 'cap' not in o.name.lower() or o.type!='MESH':continue
 pts=[o.matrix_world@v.co for v in o.data.vertices];adj={v.index:set() for v in o.data.vertices}
 for e in o.data.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 seen=set();cs=[]
 for v in o.data.vertices:
  if v.index in seen:continue
  st=[v.index];seen.add(v.index);ids=[]
  while st:
   i=st.pop();ids.append(i)
   for j in adj[i]-seen:st.append(j);seen.add(j)
  idsset=set(ids);mats={}
  for p in o.data.polygons:
   if p.vertices[0] in idsset:mats[p.material_index]=mats.get(p.material_index,0)+1
  ps=[pts[i] for i in ids];cs.append({'v':len(ids),'ids':ids[:5],'bounds':[(round(min(p[k] for p in ps),4),round(max(p[k] for p in ps),4)) for k in range(3)],'matfaces':mats})
 r[o.name]={'matrix':[list(row) for row in o.matrix_world],'mats':[m.name for m in o.data.materials],'components':cs,'groups':[g.name for g in o.vertex_groups]}
print('V07_CAP_INSPECT',json.dumps(r,indent=2))
from mathutils.bvhtree import BVHTree
import math
o=bpy.data.objects['04_cap_black_male04'];adj={v.index:set() for v in o.data.vertices}
for e in o.data.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
seen=set();components=[]
for v in o.data.vertices:
 if v.index in seen:continue
 st=[v.index];seen.add(v.index);ids=[]
 while st:
  i=st.pop();ids.append(i)
  for j in adj[i]-seen:st.append(j);seen.add(j)
 components.append(ids)
ids=set(max(components,key=len));t=BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons if p.vertices[0] in ids])
for z in [71.05,71.15,71.3]:
 for deg in [0,30,60,90,120,180]:
  a=math.radians(deg);v=Vector((math.sin(a),-math.cos(a),0));c=Vector((0,.6,z));inner=t.ray_cast(c,v,15)[0];outer=t.ray_cast(c+v*15,-v,20)[0];print('BAND_RAY',z,deg,tuple(round(x,3) for x in inner) if inner else None,tuple(round(x,3) for x in outer) if outer else None)
for deg in [0,30,60,75,90,105,120,150,180]:
 a=math.radians(deg);v=Vector((math.sin(a),-math.cos(a),0));c=Vector((0,.6,71.18));hits=[];pos=c.copy()
 for j in range(8):
  h,n,i,d=t.ray_cast(pos,v,15)
  if h is None:break
  hits.append(round((h-c).length,4));pos=h+v*.0008
 print('BAND_MULTI',deg,hits)
