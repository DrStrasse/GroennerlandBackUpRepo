import bpy
for o in bpy.data.objects:
 if o.type=='MESH' and ('wehrmachtbody' in o.name or o.name.startswith('V01') or 'human_' in o.name):
  print(o.name,tuple(o.location),tuple(o.dimensions))
  if 'wehrmachtbody' in o.name:
   for z in [17,19,21,23,25,48,52,56,60]:
    vs=[v.co for v in o.data.vertices if abs(v.co.z-z)<1.8 and v.co.x>0]
    if vs:print(z,[(round(min(v[i] for v in vs),2),round(max(v[i] for v in vs),2)) for i in range(3)])
