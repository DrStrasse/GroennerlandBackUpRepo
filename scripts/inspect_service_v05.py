import bpy
from mathutils import Vector
for o in bpy.data.objects:
 if o.type=='MESH' and o.name.startswith('04_'):
  pts=[o.matrix_world@Vector(c) for c in o.bound_box]
  print(o.name,'props',dict(o.items()),'hidden',o.hide_render, 'mat',[m.name if m else None for m in o.data.materials], 'bounds',[(round(min(v[i] for v in pts),2),round(max(v[i] for v in pts),2)) for i in range(3)])
print('ARMATURES',[(o.name,len(o.data.bones)) for o in bpy.data.objects if o.type=='ARMATURE'])
