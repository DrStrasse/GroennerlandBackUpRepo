import bpy,json
from mathutils import Vector
s=bpy.context.scene
for o in bpy.data.objects:
 if o.type=='ARMATURE':
  print('RIG',o.name,'loc',tuple(o.location),'scale',tuple(o.scale))
  for b in o.data.bones:
   print('BONE',b.name,'H',tuple(round(x,3) for x in b.head_local),'T',tuple(round(x,3) for x in b.tail_local),'P',b.parent.name if b.parent else '')
for o in bpy.data.objects:
 if o.type=='MESH' and (o.get('model_id') or 'knee' in o.name or 'shoulder' in o.name):
  pts=[o.matrix_world@Vector(c) for c in o.bound_box]
  print('MESH',o.name, 'groups',len(o.vertex_groups),'mods',[(m.type,m.object.name if m.type=='ARMATURE' and m.object else '') for m in o.modifiers], 'materials',[m.name if m else None for m in o.data.materials], 'min',tuple(round(min(p[i] for p in pts),2) for i in range(3)),'max',tuple(round(max(p[i] for p in pts),2) for i in range(3)))
print('TEXTS',list(bpy.data.texts.keys()))
