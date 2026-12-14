import bpy,json
from mathutils import Vector
for o in bpy.data.objects:
 if o.type=='MESH' and (o.name.startswith(('V07_CAP_DEVICE','V06_shoulder_board')) or 'jacket' in o.name.lower()):
  vs=[o.matrix_world@v.co for v in o.data.vertices];print('V08_INSPECT',o.name,[(min(v[k] for v in vs),max(v[k] for v in vs)) for k in range(3)],'matrix',list(o.location),'mats',[m.name for m in o.data.materials],flush=True)
print('MESH_NAMES',[o.name for o in bpy.data.objects if o.type=='MESH'],flush=True)
