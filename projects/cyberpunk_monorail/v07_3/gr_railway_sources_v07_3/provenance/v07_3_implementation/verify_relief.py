import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
Q=Path('/var/tmp/gr_rail_v07_3');R=Q/'release';bpy.ops.wm.open_mainfile(filepath=str(R/'native_scene/railway_compile_v07_3.blend'));bpy.context.view_layer.update();checks=[];fails=[]
for cname in ['gr_m1_locomotive_blockout','FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW']:
 c=bpy.data.collections[cname];mask=next(o for o in c.objects if o.name.startswith('armoured_front_power_mask'));inv=mask.matrix_world.inverted()
 for o in c.objects:
  if not o.name.startswith('v073_front_'):continue
  bm=bmesh.new();bm.from_mesh(o.data);nonmanifold=sum(not e.is_manifold for e in bm.edges);bm.free()
  pts=[o.matrix_world@v.co for v in o.data.vertices];lo=[min(p[k] for p in pts) for k in range(3)];hi=[max(p[k] for p in pts) for k in range(3)];gap=[]
  if 'silver_contour' in o.name:
   for p in pts:
    if abs(p.x-lo[0])>.00001:continue
    hit,pt,no,face=mask.ray_cast(inv@Vector((25,p.y,p.z)),inv.to_3x3()@Vector((-1,0,0)))
    if not hit:fails.append({'object':o.name,'reason':'base vertex not above frontal armour','point':list(p)});continue
    gap.append(p.x-(mask.matrix_world@pt).x)
   if gap and max(gap)>.00001:fails.append({'object':o.name,'reason':'positive base gap','max_gap_m':max(gap)})
  checks.append({'collection':cname,'object':o.name,'min_m':lo,'max_m':hi,'nonmanifold_edges':nonmanifold,'base_rays':len(gap),'max_base_to_armour_gap_m':max(gap) if gap else None})
r={'status':'PASS' if not fails else 'FAIL','front_axis_normal':[1,0,0],'front_plane_x_m':19.9927997589,'checks':checks,'failed':fails,'total_original_base_vertex_rays':sum(x['base_rays'] for x in checks),'remaining_train_FONT':[],'native_compiler_executed':False,'game_executed':False}
for c in bpy.data.collections:
 if c.name in ['gr_m1_locomotive_blockout','FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW'] or c.name.startswith(('gr_freight','gr_cargo')):
  r['remaining_train_FONT'] += [o.name for o in c.objects if o.type=='FONT']
assert not r['remaining_train_FONT']
(R/'metadata/FRONT_RELIEF_MOUNT_QA_V07_3.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='checks'},indent=2));print('NONMANIFOLD',[(x['object'],x['nonmanifold_edges']) for x in checks if x['nonmanifold_edges']])
