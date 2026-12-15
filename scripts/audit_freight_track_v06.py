import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
R=Path('/home/user');Q=Path('/var/tmp/gr_train_v06');O=Q/'renders';bpy.ops.wm.open_mainfile(filepath=str(Q/'freight_and_track_kit_v06.blend'));scene=bpy.context.scene;M={m.name:m for m in bpy.data.materials}
s=(R/'scripts/blockout_cyberpunk_monorail_v02.py').read_text();exec(s[s.index('COL=None;ROOT=None;SOURCES={}'):s.index('# LOCOMOTIVE:')]);f=(R/'scripts/structure_and_access_monorail_v05.py').read_text();exec(f[f.index('# Direct data API'):f.index("COL=bpy.data.collections['gr_m1_locomotive_blockout']")])
for key in ['gr_freight_wagon_v06','gr_freight_platform_empty_v06']:
 COL=bpy.data.collections[key];ROOT=next(o for o in COL.objects if o.type=='EMPTY' and o.parent is None)
 if 'wagon' in key:
  for sign in [-1,1]:
   p=[(-2.98,6.90),(2.98,6.90),(2.43,7.79),(-2.43,7.79)];taper('sealed_wagon_roof_end',sign*14.49,sign*14.66,p,p,'freight_armor',.025)
   for side in [-1,1]:
    box('cargo_door_jamb',(sign*3.72,side*3.02,4.70),(.46,.22,4.90),'edge_metal',.03)
    box('wagon_sealed_end_corner',(sign*14.42,side*2.97,4.70),(.36,.22,4.90),'edge_metal',.03)
  for side in [-1,1]:box('door_center_seal',(0,side*3.07,4.63),(.10,.22,4.72),'black',.012)
 else:
  for sign in [-1,1]:
   for h in [2.80,3.32]:rod('platform_connected_end_guard',(sign*13.55,-3.34,h),(sign*13.55,3.34,h),.028 if h>3 else .021,'edge_metal')
   box('platform_end_toeboard',(sign*13.55,0,2.34),(.045,6.7,.16),'freight_armor',.012)
   for y in [-3.34,3.34]:
    box('platform_guard_bolted_foot',(sign*13.55,y,2.28),(.18,.18,.06),'edge_metal',.012)
    for dx in [-.05,.05]:
     for dy in [-.05,.05]:cyl('platform_foot_hex',(sign*13.55+dx,y+dy,2.326),.024,.025,'edge_metal',vertices=6)
# Verify every source collection survived .blend save/reload (fake users required).
q=json.loads((Q/'FREIGHT_QA.json').read_text());names=list(q['source_inventory']);assert all(bpy.data.collections.get(n) for n in names)
# Parent transforms are updated by linking an inspection instance; source geometry itself is not moved.
for n in names:
 c=bpy.data.collections[n]
 if not c.users:raise AssertionError(n+' has no persistent user')
for key in ['gr_freight_wagon_v06','gr_freight_platform_empty_v06','gr_cargo_container_24m_v06']:
 c=bpy.data.collections[key];scene.collection.children.link(c)
bpy.context.view_layer.update();bounds={}
for key in ['gr_freight_wagon_v06','gr_freight_platform_empty_v06','gr_cargo_container_24m_v06']:
 c=bpy.data.collections[key];vs=[ob.matrix_world@Vector(p) for ob in c.objects if ob.type=='MESH' for p in ob.bound_box];lo=[min(v[i] for v in vs) for i in range(3)];hi=[max(v[i] for v in vs) for i in range(3)];bounds[key]={'min_m':lo,'max_m':hi,'size_m':[hi[i]-lo[i] for i in range(3)]};scene.collection.children.unlink(c)
q['measured_mesh_bounds_including_protrusions']=bounds;q['platform_has_connected_bolted_end_guards']=True;q['wagon_end_roof_and_door_jambs_closed']=True;q['all_source_collections_reloaded_and_persistent']=True
w=bounds['gr_cargo_container_24m_v06']['size_m'][1];q['platform_nominal_side_clearance_to_container_protrusions_m']=(7.2-w)/2;assert q['platform_nominal_side_clearance_to_container_protrusions_m']>.60
(Q/'FREIGHT_QA.json').write_text(json.dumps(q,indent=2)+'\n');(Q/'CURRENT_SAVED_LIBRARY_QA.json').write_text(json.dumps({'new_source_collections_present':len(names),'all_present':True,'canonical_loco_collection_present':bpy.data.collections.get('gr_m1_locomotive_blockout') is not None,'fit_loco_articulation_preview_present':bpy.data.collections.get('FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW') is not None,'native_or_game_tests':False},indent=2)+'\n')
# Fresh render after end/jamb/guard closure; other4previews did not change.
SHOW=bpy.data.collections['V06_SHOWCASE_ONLY']
def clear():
 for ob in list(SHOW.objects):bpy.data.objects.remove(ob,do_unlink=True)
def inst(key,name,loc=(0,0,0)):
 ob=bpy.data.objects.new(name,None);ob.instance_type='COLLECTION';ob.instance_collection=bpy.data.collections[key];SHOW.objects.link(ob);ob.location=loc;return ob
def rails():
 for x in range(-48,96,12):inst('gr_track_straight_12m_v06','preview_beam',(x,0,8))
 for x in range(-48,97,24):inst('gr_track_pier_8m_v06','preview_pier',(x,0,8))
cam=scene.camera;scene.cycles.samples=24;exec(s[s.index('def render('):s.index("render('01_locomotive_assembly'")])
clear();rails();wx=60-22.445-16.15-.04;px=wx-16.15-14.9-.04;inst('gr_m1_locomotive_blockout','locomotive',(60,0,8));inst('gr_freight_wagon_v06','wagon',(wx,0,8));inst('gr_freight_platform_empty_v06','platform',(px,0,8));inst('gr_cargo_container_24m_v06','container',(px,0,10.25));render('01_full_freight_consist',(22,0,11),(65,-65,40),125)
clear();rails();inst('gr_freight_wagon_v06','closed_wagon',(0,0,8));render('02_closed_freight_wagon',(0,0,11),(32,-32,16),43)
clear();inst('gr_freight_platform_empty_v06','empty_platform',(0,0,1));render('03_empty_platform',(0,0,2.5),(29,-26,16),36)
clear();rails();inst('gr_m1_locomotive_blockout','locomotive',(60,0,8));inst('gr_freight_wagon_v06','wagon',(wx,0,8));inst('gr_freight_platform_empty_v06','platform',(px,0,8));inst('gr_cargo_container_24m_v06','container',(px,0,10.25));cam.data.type='ORTHO';cam.data.ortho_scale=125;t=Vector((22,0,11));cam.location=t+Vector((65,-65,40));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();bpy.ops.wm.save_as_mainfile(filepath=str(Q/'freight_and_track_kit_v06.blend'),compress=True);print('V06_LIBRARY_RELOAD_AND_BOUNDS_PASS',flush=True)
