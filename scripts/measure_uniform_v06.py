import bpy,json,statistics
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v06');role=Path(bpy.data.filepath).stem
for rig in [o for o in bpy.data.objects if o.type=='ARMATURE']:
 for p in rig.pose.bones:p.rotation_euler=(0,0,0)
bpy.context.view_layer.update()
def tree(o):return BVHTree.FromPolygons([o.matrix_world@v.co for v in o.data.vertices],[list(p.vertices) for p in o.data.polygons])
trees={'cloth':tree(bpy.data.objects['04_tunic']),'cap':tree(bpy.data.objects['04_cap_black_male04'])};r={'units':'Source model units, NOT millimeters','measurements':{}}
for o in bpy.data.objects:
 if o.type!='MESH' or not o.name.startswith('V06_'):continue
 if not any(k in o.name for k in ['ribbon','shoulder_board','cap_device','parade_belt']):continue
 support=trees['cap'] if 'cap_device' in o.name else trees['cloth'];dist=[];signed=[]
 for v in o.data.vertices:
  p=o.matrix_world@v.co;hit,n,i,d=support.find_nearest(p);dist.append(d);signed.append((p-hit).dot(n))
 r['measurements'][o.name]={'min_distance':round(min(dist),6),'median_distance':round(statistics.median(dist),6),'max_distance':round(max(dist),6),'signed_negative_vertices':sum(d<-.001 for d in signed)}
r['layout']={'wearer_left':'+X','ribbon_carrier_center_x':3.7,'left_pocket_center_x':3.7,'ribbon_bottom_z':55.0,'pocket_top_max_z_approx':54.095,'vertical_clearance_units_approx':.845,'award_semantics':'Unassigned sample only'}
(O/(role+'_placement.json')).write_text(json.dumps(r,indent=2));print('V06_PLACEMENT',json.dumps(r),flush=True)
