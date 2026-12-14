import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v04');O.mkdir(parents=True,exist_ok=True);s=bpy.context.scene;rig=bpy.data.objects['army_male_04_rig'];rig.animation_data.action=bpy.data.actions['V03_TEST_neutral'];s.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
cache={}
def tree(n):
 if n not in cache:
  ob=bpy.data.objects[n];ev=ob.evaluated_get(dg);me=ev.to_mesh();cache[n]=BVHTree.FromPolygons([ob.matrix_world@v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons],all_triangles=False);ev.to_mesh_clear()
 return cache[n]
def measure(name,support):
 o=bpy.data.objects[name];t=tree(support);ds=[]
 for v in o.data.vertices:
  p=o.matrix_world@v.co;hit,n,f,d=t.find_nearest(p)
  if hit is not None:ds.append(d)
 ds.sort();pts=[o.matrix_world@v.co for v in o.data.vertices]
 return {'object':name,'support':support,'min_surface_distance':ds[0] if ds else None,'median_surface_distance':ds[len(ds)//2] if ds else None,'p90_surface_distance':ds[int(len(ds)*.9)] if ds else None,'bbox_min':[min(p[i] for p in pts) for i in range(3)],'bbox_max':[max(p[i] for p in pts) for i in range(3)]}
pairs=[]
for side in [-1,1]:
 for n in ['pouch_backing','utility_pouch','pouch_flap']:
  name='V02_'+n+'_'+str(side);sup='V02_front_textile_envelope' if n=='pouch_backing' else 'V02_pouch_backing_'+str(side) if n=='utility_pouch' else 'V02_utility_pouch_'+str(side);pairs.append((name,sup))
 for o in bpy.data.objects:
  if o.type=='MESH' and o.name.startswith('V02_side_adjuster_'+str(side)):pairs.append((o.name,'V02_side_cummerbund_'+str(side)))
 for o in bpy.data.objects:
  if o.type=='MESH' and o.name.startswith('V02_knee_'+('L' if side>0 else 'R')+'_adjuster'):pairs.append((o.name,'V02_knee_'+('L' if side>0 else 'R')+'_elastic_band'+('' if o.location.z>19 else '.001')))
 pairs.append(('V02_knee_'+('L' if side>0 else 'R')+'_part_mark','V02_knee_'+('L' if side>0 else 'R')+'_anatomical_cup'))
pairs += [('V02_unit_mark','V02_id_patch'),('V02_id_patch','V02_front_multicurve_insert'),('V02_terminal_label','V02_terminal_case'),('V02_terminal_mount','V02_front_multicurve_insert'),('V03_helmet_sensor_rail','army_male_04_stahlhelm_04_male'),('army_male_04_officer_holster','army_male_04_officer_belt')]
res=[]
for n,sup in pairs:
 if n in bpy.data.objects and sup in bpy.data.objects:res.append(measure(n,sup))
# Detailed inventory for placement review, no generic claim that surface distance proves support.
inv=[]
for o in bpy.data.objects:
 if o.type!='MESH' or o.hide_render or o.name=='Studio floor' or o.name.startswith('PHYS_'):continue
 coords=[o.matrix_world@v.co for v in o.data.vertices]
 inv.append({'object':o.name,'vertices':len(coords),'bbox_min':[min(v[i] for v in coords) for i in range(3)],'bbox_max':[max(v[i] for v in coords) for i in range(3)],'policy':o.get('weight_policy','source')})
(O/'mounts_before.json').write_text(json.dumps({'units':'source model units, not millimetres','caveat':'Distance to a nominated support is a screening measurement, not a complete support/penetration test. Thick mounted hardware can have distant front vertices.','pairs':res,'inventory':inv},indent=2))
print(json.dumps(res,indent=2))
