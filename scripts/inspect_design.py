import bpy
from mathutils import Vector
print('DESIGN_INSPECT')
for o in bpy.data.objects:
 if o.type=='MESH' and o.get('model_id') and not o.hide_render:
  pts=[o.matrix_world@Vector(c) for c in o.bound_box]
  print(o.name,o.get('bodygroup'),o.get('source_smd'),[m.name if m else None for m in o.data.materials], 'BOUNDS', [tuple(round(f(p[i] for p in pts),2) for i in range(3)) for f in [min,max]])
