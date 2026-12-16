import bpy,json,math
from pathlib import Path
from mathutils import Vector,Matrix
Q=Path('/var/tmp/gr_rail_v07_3');R=Q/'release'
bpy.ops.wm.open_mainfile(filepath=str(R/'native_scene/railway_cab_mounted_controls_v07_3.blend'))
bpy.context.view_layer.update()
checks=[];front=[]
qa=json.loads((R/'metadata/CAB_MOUNTING_REBUILD_V07_3.json').read_text())
criteria=('seated_keycap','inclined_control_deck','keyboard_cartridge','keyboard_keybed','toggle_carrier','toggle_insulator','toggle_hex_locknut','toggle_pivot_boot','stop_socket','stop_yellow_collar','stop_button_shank','stop_mushroom','traction_quadrant_housing','traction_gate_insert','traction_pivot_gland','traction_flexible_boot','gauge_gasket','gauge_bezel','gauge_face','gauge_needle_hub')
for row in qa['designed_mounting_contacts']:
 child=bpy.data.objects[row['child']];parent=bpy.data.objects[row['parent']]
 if not any(k in child.name for k in criteria):continue
 # Wedge top is an oblique plane, not its axis-aligned bounding top.
 if 'inclined_control_deck' in child.name:
  n=child.rotation_euler.to_matrix()@Vector((0,0,1));pp=parent.matrix_world@parent.data.vertices[4].co
  gap=min((child.matrix_world@v.co-pp).dot(n) for v in child.data.vertices)
 else:
  tr=parent.matrix_world.inverted()@child.matrix_world
  zmin=min((tr@v.co).z for v in child.data.vertices);ztop=max(v.co.z for v in parent.data.vertices);gap=zmin-ztop
 checks.append(dict(child=child.name,parent=parent.name,measured_base_to_support_gap_m=gap,pass_no_air_gap=gap<=.00001))
# Inspect real mask ray hits for front lettering; never use side panels.
for cname in ['gr_m1_locomotive_blockout','FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW']:
 c=bpy.data.collections[cname];mask=next(o for o in c.objects if o.name.startswith('armoured_front_power_mask'))
 inv=mask.matrix_world.inverted()
 for y in [-1.05,0,1.05]:
  origin=inv@Vector((25,y,5.03));direction=inv.to_3x3()@Vector((-1,0,0));hit,loc,n,face=mask.ray_cast(origin,direction)
  front.append(dict(collection=cname,y=y,hit=hit,location=list(mask.matrix_world@loc) if hit else None))
failed=[x for x in checks if not x['pass_no_air_gap']]
text=[dict(collection=cname,name=o.name,text=o.data.body,location=list(o.location)) for cname in ['gr_m1_locomotive_blockout','FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW'] for o in bpy.data.collections[cname].objects if o.type=='FONT']
r=dict(status='PASS' if not failed else 'FAIL',planar_mount_checks=len(checks),failed=failed,checks=checks,remaining_text=text,front_mask_ray_hits=front,native_compiler_executed=False,game_executed=False)
(R/'metadata/MEASURED_PLANAR_CONTACTS_V07_3.json').write_text(json.dumps(r,indent=2));print(json.dumps({k:v for k,v in r.items() if k!='checks'},indent=2),flush=True)
