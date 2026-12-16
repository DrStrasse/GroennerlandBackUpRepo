"""V06 metric freight props and curvature-continuous modular guideway source kit.
Static Blender engineering/design source, NOT a working game railway addon.
"""
import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector,Matrix
R=Path('/home/user');Q=Path('/var/tmp/gr_train_v06');O=Q/'renders';O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/var/tmp/gr_train_v05/cyberpunk_monorail_access_v05.blend');scene=bpy.context.scene;M={m.name:m for m in bpy.data.materials}
s=(R/'scripts/blockout_cyberpunk_monorail_v02.py').read_text();exec(s[s.index('COL=None;ROOT=None;SOURCES={}'):s.index('# LOCOMOTIVE:')]);exec(s[s.index('def mat('):s.index("mat('armor',")])
f=(R/'scripts/structure_and_access_monorail_v05.py').read_text();exec(f[f.index('# Direct data API'):f.index("COL=bpy.data.collections['gr_m1_locomotive_blockout']")])
mods=json.loads((Q/'TRACK_MODULES.json').read_text());routes=json.loads((Q/'EXAMPLE_ROUTES.json').read_text());switches=json.loads((Q/'SWITCH_ROUTES.json').read_text());qa=json.loads((Q/'NETWORK_QA.json').read_text());ART={}
for k,c,me,ro in [('freight_armor',(.105,.165,.19),.65,.46),('freight_inset',(.055,.095,.11),.55,.55),('edge_metal',(.27,.34,.36),.75,.32),('cargo_teal',(.08,.25,.26),.60,.42),('cargo_dark',(.033,.08,.085),.45,.55),('insulator',(.035,.04,.046),.1,.8),('kit_concrete',(.25,.28,.29),0,.83),('kit_amber',(.95,.43,.05),.3,.48)]:mat(k,c,me,ro)
# Preview layout only; hide prior assembly and scene-only fitting copies.
for c in ['ASSEMBLY_FOR_PREVIEW_ONLY','FIT_ONLY_V35_CHARACTERS_NOT_TRAIN_EXPORT']:
 if bpy.data.collections.get(c):bpy.data.collections[c].hide_render=True

def fasteners_side(x,y,z,L,H,side):
 for dx in [-L/2+.12,L/2-.12]:
  for dz in [-H/2+.12,H/2-.12]:cyl('hex_mount',(x+dx,y,z+dz),.04,.035,'edge_metal',(0,side,0),6)
def couplers(x):
 for sign in [-1,1]:
  box('draft_gear',(sign*(x-.75),0,1.24),(1.60,.45,.36),'edge_metal',.035)
  box('coupling_head',(sign*(x-.23),0,1.13),(.46,.55,.45),'edge_metal',.045)
  for y in [-.40,.40]:rod('coupler_air_line',(sign*(x-.95),y,1.34),(sign*(x-.50),y,1.10),.035,'black')
def bogie(x,key):
 global ROOT
 carroot=ROOT;root=bpy.data.objects.new(key,None);COL.objects.link(root);root.parent=carroot;root.location=(x,0,0);root['articulation']='yaw/pitch pivot; not driven by Lua in this source';ROOT=root
 cyl('bogie_slew_bearing',(0,0,1.49),.70,.22,'edge_metal');box('bogie_crossmember',(0,0,1.22),(3.9,4.95,.32),'black',.08)
 for side in [-1,1]:
  box('bogie_armoured_cheek',(0,side*2.30,.42),(4.0,1.12,1.54),'freight_armor',.13)
  for dx in [-1.2,1.2]:
   cyl('running_tire',(dx,side*.63,.33),.32,.42,'rubber',(0,1,0),16)
   cyl('lateral_guide_tire',(dx,side*1.23,-.50),.20,.42,'rubber',(0,0,1),16)
   cyl('spring_damper',(dx,side*2.18,1.31),.15,.44,'edge_metal')
  box('bogie_removable_panel',(0,side*2.88,.43),(3.5,.08,1.09),'freight_inset',.06);fasteners_side(0,side*2.94,.43,3.5,1.09,side)
  cyl('bogie_service_cap',(0,side*2.97,.43),.32,.09,'edge_metal',(0,side,0),12)
  rod('bogie_stiffener',(-1.54,side*2.98,.12),(0,side*2.98,.75),.065,'edge_metal');rod('bogie_stiffener',(0,side*2.98,.75),(1.54,side*2.98,.12),.065,'edge_metal')
 ROOT=carroot;return root
# CLOSED FREIGHT WAGON: actual thin walls/floor, closed sliding doors, no rail mesh.
source('gr_freight_wagon_v06');wagroot=ROOT
box('wagon_spine',(0,0,1.61),(29.30,5.25,.69),'black',.10);box('wagon_floor',(0,0,2.11),(29.1,5.94,.28),'edge_metal',.035)
wb=[bogie(-10.6,'wagon_bogie_rear_PIVOT'),bogie(10.6,'wagon_bogie_front_PIVOT')];ART[COL.name]=wb
for side in [-1,1]:
 # Door opening closed by a separate layered pair of sliding door panels.
 for x in [-9.12,9.12]:box('wagon_side_wall',(x,side*2.94,4.70),(10.40,.14,4.90),'freight_armor',.06)
 for i in range(10):
  x=-13.65+i*3.035
  if abs(x)<3.4:continue
  box('wagon_side_vertical_rib',(x,side*3.05,4.56),(.16,.18,4.56),'edge_metal',.025)
  for z in [2.60,6.48]:cyl('wagon_rib_anchor',(x,side*3.17,z),.05,.045,'edge_metal',(0,side,0),6)
 for sign in [-1,1]:
  x=sign*1.78;box('cargo_sliding_door',(x,side*3.07,4.63),(3.48,.18,4.72),'freight_inset',.055)
  for xx in [x-1.55,x+1.55]:box('cargo_door_stiffener',(xx,side*3.19,4.63),(.10,.12,4.35),'edge_metal',.018)
  for z in [2.70,4.63,6.50]:box('cargo_door_horizontal_rib',(x,side*3.20,z),(3.18,.12,.11),'edge_metal',.018)
  rod('cargo_door_grab',(sign*.36,side*3.32,4.24),(sign*.36,side*3.32,4.90),.035,'edge_metal')
  fasteners_side(x,side*3.27,4.63,3.2,4.3,side)
 box('sliding_door_top_rail',(0,side*3.13,7.10),(8.0,.19,.17),'edge_metal',.025)
 box('sliding_door_bottom_guide',(0,side*3.15,2.25),(7.6,.20,.13),'edge_metal',.018)
 box('wagon_sill_warning',(0,side*3.04,2.08),(28.7,.025,.10),'kit_amber',.005)
 for x in [-11.8,11.8]:
  box('wagon_side_data_plate',(x,side*3.12,5.68),(1.50,.04,.46),'black',.02)
  text('wagon_identifier','GR / F-301',(x,side*3.155,5.59),.20,'lettering',rot=(math.pi/2,0,0 if side==-1 else math.pi))
 # Body shoulders follow the angular locomotive rather than a round roof.
 taper('wagon_sloped_roof_shoulder',-14.55,14.55,[(side*2.98,6.92),(side*2.82,6.92),(side*2.28,7.72),(side*2.43,7.79)],[(side*2.98,6.92),(side*2.82,6.92),(side*2.28,7.72),(side*2.43,7.79)],'freight_armor',.025)
box('wagon_roof_plate',(0,0,7.75),(29.1,4.86,.15),'freight_armor',.06)
for x in [-12,-6,0,6,12]:
 box('wagon_roof_maintenance_seam',(x,0,7.86),(.12,4.75,.10),'edge_metal',.018)
for sign in [-1,1]:
 box('wagon_end_wall',(sign*14.55,0,4.71),(.18,5.94,4.92),'freight_armor',.05)
 for y in [-2.55,-1.27,0,1.27,2.55]:box('wagon_end_stiffener',(sign*14.69,y,4.71),(.15,.12,4.50),'edge_metal',.018)
 for y in [-2.1,2.1]:cyl('wagon_end_marker',(sign*14.82,y,2.75),.10,.07,'red_light',(1,0,0),12)
couplers(16.15)
# EMPTY PLATFORM with compatible twist-lock pads. Never merge the container with this source.
source('gr_freight_platform_empty_v06');plroot=ROOT
box('platform_central_frame',(0,0,1.57),(27.6,5.30,.70),'black',.10);box('platform_deck',(0,0,2.16),(27.60,7.20,.18),'edge_metal',.035)
pb=[bogie(-9.6,'platform_bogie_rear_PIVOT'),bogie(9.6,'platform_bogie_front_PIVOT')];ART[COL.name]=pb
for side in [-1,1]:
 box('platform_side_girder',(0,side*3.22,1.88),(27.4,.21,.52),'freight_armor',.04)
 for x in [-12.9,-9,-5,0,5,9,12.9]:
  box('platform_cross_tie',(x,0,1.85),(.15,6.50,.28),'edge_metal',.018)
  box('platform_sill_bracket',(x,side*3.30,1.87),(.24,.15,.37),'edge_metal',.02)
 for x in [-11.8,11.8]:
  y=side*2.40;box('container_twistlock_mount',(x,y,2.275),(.48,.48,.05),'freight_armor',.02);cyl('twistlock_pin',(x,y,2.355),.075,.16,'edge_metal',vertices=8)
 # End access rails and side safety guides leave full crane access to container bay.
 for x in [-13.55,13.55]:
  rod('platform_guard_post',(x,side*3.34,2.25),(x,side*3.34,3.32),.027,'edge_metal')
 for x in [-12.6,12.6]:
  for y in [side*2.8,side*3.25]:rod('platform_grab',(x,y,2.28),(x,y,2.92),.028,'edge_metal')
 box('platform_sill_reflector',(0,side*3.34,2.02),(24.8,.025,.09),'kit_amber',.004)
for x in [-13.2+i*.55 for i in range(49)]:box('platform_anti_slip_strip',(x,0,2.258),(.020,6.50,.015),'black',.003)
couplers(14.90)
# CYBERPUNK FREIGHT CONTAINER: custom-scale 24 x5.2 x5.3m, NOT a disguised standard ISO size.
source('gr_cargo_container_24m_v06')
box('container_base_frame',(0,0,.22),(24.0,5.20,.30),'cargo_dark',.045)
for side in [-1,1]:
 box('container_side_wall',(0,side*2.53,2.75),(23.6,.14,4.95),'cargo_teal',.045)
 for x in [-11.5+i*1.15 for i in range(21)]:
  box('container_reinforcing_rib',(x,side*2.64,2.77),(.11,.12,4.79),'cargo_dark',.02)
 for x in [-8,0,8]:
  box('container_armour_panel',(x,side*2.68,2.80),(5.60,.12,2.95),'freight_armor',.055)
  fasteners_side(x,side*2.77,2.80,5.6,2.95,side)
  rod('container_panel_diagonal',(x-2.45,side*2.83,1.60),(x+2.45,side*2.83,3.99),.055,'edge_metal')
 box('container_upper_edge',(0,side*2.49,5.20),(24,.22,.20),'cargo_dark',.025)
 box('container_status_strip',(0,side*2.78,4.69),(2.20,.035,.065),'cyan_screen',.008)
 text('container_id','GR  /  C-240',(5.4,side*2.79,4.30),.40,'lettering',rot=(math.pi/2,0,0 if side==-1 else math.pi))
 for x in [-11.8,11.8]:
  box('container_foot_casting',(x,side*2.4,.125),(.40,.40,.25),'edge_metal',.035)
  box('container_corner_column',(x,side*2.45,2.70),(.22,.25,4.95),'cargo_dark',.025)
box('container_roof',(0,0,5.20),(23.8,5.10,.18),'cargo_teal',.045)
for x in [-10,-5,0,5,10]:box('container_roof_rib',(x,0,5.32),(.14,5.0,.11),'cargo_dark',.02)
for sign in [-1,1]:
 for side in [-1,1]:
  box('container_end_door',(sign*11.96,side*1.25,2.73),(.16,2.44,4.95),'cargo_dark',.045)
  box('container_end_door_inset',(sign*12.065,side*1.25,2.73),(.06,2.11,4.58),'cargo_teal',.025)
  for yy in [side*.70,side*1.80]:
   rod('door_vertical_lockbar',(sign*12.16,yy,.63),(sign*12.16,yy,4.84),.04,'edge_metal')
   rod('door_lock_handle',(sign*12.21,yy,2.15),(sign*12.21,yy+side*.33,2.15),.035,'edge_metal')
  for z in [.65,2.70,4.79]:cyl('door_end_hinge',(sign*12.10,side*2.35,z),.07,.23,'edge_metal')
print('V06_THREE_CARGO_PROPS_BUILT',flush=True)
# Sweep true beam profiles using tangent/up frames. Ends are flat in port-normal plane.
def sweep(name,pts,profile,material):
 vs=[];n=len(profile)
 for x,y,z,yaw,pitch,k in pts:
  N=Vector((-math.sin(yaw),math.cos(yaw),0));U=Vector((-math.sin(pitch)*math.cos(yaw),-math.sin(pitch)*math.sin(yaw),math.cos(pitch)))
  vs.extend(tuple(Vector((x,y,z))+N*a+U*b) for a,b in profile)
 faces=[tuple(reversed(range(n))),tuple(range((len(pts)-1)*n,len(pts)*n))]
 for i in range(len(pts)-1):
  faces.extend((i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for j in range(n))
 return mesh(name,vs,faces,material,0)
profile=[(-1,0),(1,0),(1,-1.45),(1.2,-1.45),(1.2,-1.8),(-1.2,-1.8),(-1.2,-1.45),(-1,-1.45)]
def guideway(pts,detail=True):
 sweep('load_bearing_monorail_beam',pts,profile,'kit_concrete');sweep('top_steel_running_cap',pts,[(-.99,.004),(.99,.004),(.99,-.035),(-.99,-.035)],'edge_metal')
 if detail:
  for sign in [-1,1]:
   sweep('lateral_guide_wear_strip',pts,[(sign*1.006,-.27),(sign*1.034,-.27),(sign*1.034,-.70),(sign*1.006,-.70)],'edge_metal')
   sweep('protected_service_conduit',pts,[(sign*1.01,-1.10),(sign*1.15,-1.10),(sign*1.15,-1.25),(sign*1.01,-1.25)],'black')
for key,row in mods.items():
 source('gr_track_'+key+'_v06');guideway(row['points']);ROOT['ports']=json.dumps(row['ports']);ROOT['curve_kind']=row['kind']
# Separate piers: new curved/graded modules do not bake a giant city into train sources.
source('gr_track_pier_8m_v06')
box('pier_base',(0,0,-7.78),(3.9,3.6,.44),'kit_concrete',.08);box('pier_shaft',(0,0,-4.95),(1.8,1.6,5.30),'kit_concrete',.08);box('pier_head',(0,0,-2.10),(3.30,3.40,.60),'kit_concrete',.06)
for side in [-1,1]:cyl('pier_bearing',(0,side*.65,-1.74),.30,.14,'black')
# Beam switch: selected active route only, fixed reachable exit blocks are independent. Never a solid Y guide obstruction.
for kind,sign,active in [('L','L','straight'),('L','L','diverge'),('R','R','straight'),('R','R','diverge'),('Y','L','left'),('Y','R','right')]:
 source('gr_transfer_switch_%s_%s_v06'%(kind,active));path=switches[sign]['points'] if active!='straight' else [[i*.5,0,0,0,0,0] for i in range(361)]
 if kind=='Y':lo,hi=-14,14
 elif kind=='L':lo,hi=-3,14
 else:lo,hi=-14,3
 for i in range(12):
  x=7.5+i*15;cy=(lo+hi)/2
  box('switch_fixed_torsion_frame',(x,cy,-2.18),(14.90,hi-lo,.38),'freight_inset',.035)
  for y in [lo+.35,hi-.35]:box('switch_outer_longitudinal_beam',(x,y,-1.92),(15,.32,.45),'edge_metal',.025)
  # Actuator rows sit under the route, never through the wheel/beam channel.
  box('switch_crosshead',(x,cy,-1.77),(.38,hi-lo-.7,.22),'edge_metal',.018)
  cyl('switch_link_pivot',(x,path[min(len(path)-1,int(x*2))][1],-1.58),.24,.22,'black')
  if i%2==0:
   box('switch_support_column',(x,cy,-5.1),(1.9,2.1,5.8),'kit_concrete',.08);box('switch_support_foot',(x,cy,-7.85),(4.0,hi-lo+.8,.30),'kit_concrete',.05)
 for i in range(6):
  a=i*60;b=(i+1)*60;guideway(path[a:b+1],detail=True)
 ROOT['active_route_only']=active;ROOT['not_a_working_game_switch']=True;ROOT['span_m']=180
 # Inactive endpoints not connected inside the selected state: lock lamps show no-route.
 for ex in ([switches['L']['points'][-1],switches['R']['points'][-1]] if kind=='Y' else [[180,0,0,0,0,0],switches[kind]['points'][-1]]):
  x,y,z,*_=ex;box('switch_exit_lock_lamp',(x,y+2.3,1.0),(.45,.32,.22),'kit_amber',.035)
print('V06_TRACK_MODULES_AND_STATEFUL_SWITCHES_BUILT',flush=True)
# Pivot-only locomotive preview copy: canonical V05 collection is never edited.
original=bpy.data.collections['gr_m1_locomotive_blockout'];preview=bpy.data.collections.new('FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW');scene.collection.children.link(preview)
origroot=next(o for o in original.objects if o.type=='EMPTY');pr=bpy.data.objects.new('loco_preview_ROOT',None);preview.objects.link(pr)
for ob in original.objects:
 if ob.type=='EMPTY':continue
 cp=ob.copy();preview.objects.link(cp);cp.parent=pr;cp.matrix_basis=ob.matrix_basis.copy()
 # Mechanical members only; long cosmetic skirts remain on car body.
 if any(ob.name.startswith(k) for k in ['bogie_power_cassette','load_roller','guide_roller','suspension_canister']):
  x=cp.location.x
  # V02 stretch was baked into vertices; use evaluated object-bound centre.
  if cp.type=='MESH':x=sum((cp.matrix_basis@Vector(c)).x for c in cp.bound_box)/8
  center=min([-13.534,-4.556,4.556,13.534],key=lambda c:abs(c-x));row=next(v for v in qa['loco_articulation_required']['cassette_adjustments'] if v['cassette_x_m']==center)
  a=math.radians(row['yaw_deg']);T=Matrix.Translation((center,row['required_transverse_m'],0))@Matrix.Rotation(a,4,'Z')@Matrix.Translation((-center,0,0));cp.matrix_basis=T@cp.matrix_basis
pr['preview_only_not_canonical_loco']=True
# Separate source inventory and native-game caveats.
bpy.context.view_layer.update();inventory={}
for key,row in SOURCES.items():
 inventory[key]={'mesh_objects':sum(o.type=='MESH' for o in row['collection'].objects),'origin':'rail top / start port for guideway; centre rail top for vehicles; bottom-centre for container'}
vehicleqa={'wagon_body_length_m':29.3,'wagon_coupling_ports_m':{'front':[16.15,0,1.13],'rear':[-16.15,0,1.13]},'platform_deck_m':[27.6,7.2],'platform_coupling_ports_m':{'front':[14.9,0,1.13],'rear':[-14.9,0,1.13]},'platform_deck_top_m':2.25,'container_body_m':[24,5.2,5.3],'container_small_protrusions_included':False,'container_placement_on_platform':[0,0,2.25],'container_twistlock_x_m':[-11.8,11.8],'container_twistlock_y_m':[-2.4,2.4],'container_is_custom_oversize_not_ISO':True,'wagon_and_platform_have_two_named_pivot_bogies_each':True,'vehicle_props_include_track':False,'container_merged_with_platform':False,'freight_wagon_interior_access_requested':False,'original_loco_geometry_modified':False,'source_inventory':inventory,'native_compiler_executed':False,'game_executed':False};(Q/'FREIGHT_QA.json').write_text(json.dumps(vehicleqa,indent=2)+'\n')
# Hide all source collections: all showcase scenes use explicit collection instances only.
for row in SOURCES.values():
 row['collection'].use_fake_user=True;scene.collection.children.unlink(row['collection'])
preview.use_fake_user=True;scene.collection.children.unlink(preview)
SHOW=bpy.data.collections.new('V06_SHOWCASE_ONLY');scene.collection.children.link(SHOW)
def inst(key,name,loc=(0,0,0),yaw=0,collection=None):
 ob=bpy.data.objects.new(name,None);ob.instance_type='COLLECTION';ob.instance_collection=collection or SOURCES[key]['collection'];SHOW.objects.link(ob);ob.location=loc;ob.rotation_euler.z=yaw;return ob
def clear():
 for ob in list(SHOW.objects):bpy.data.objects.remove(ob,do_unlink=True)
def railstraight(a,b,z=8):
 # Long preview only made of named12m independent rail module instances.
 for i in range(math.ceil((b-a)/12)):inst('gr_track_straight_12m_v06','preview_rail',(a+i*12,0,z))
 for x in range(math.ceil(a/24)*24,int(b)+1,24):inst('gr_track_pier_8m_v06','preview_pier',(x,0,z))
cam=scene.camera;scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.resolution_x=1200;scene.render.resolution_y=800
exec(s[s.index('def render('):s.index("render('01_locomotive_assembly'")])
# Logical consist with coupler face datum spacing; container remains separate instance.
railstraight(-48,96);inst(None,'original_V05_locomotive',(60,0,8),collection=original);wx=60-22.445-16.15-.04;px=wx-16.15-14.90-.04
inst('gr_freight_wagon_v06','closed_freight_wagon',(wx,0,8));inst('gr_freight_platform_empty_v06','platform_separate',(px,0,8));inst('gr_cargo_container_24m_v06','container_separate',(px,0,10.25));render('01_full_freight_consist',(22,0,11),(65,-65,40),125)
clear();railstraight(-24,24);inst('gr_freight_wagon_v06','closed_freight_wagon',(0,0,8));render('02_closed_freight_wagon',(0,0,11),(32,-32,16),43)
clear();inst('gr_freight_platform_empty_v06','empty_platform',(0,0,1.0));render('03_empty_platform',(0,0,2.5),(29,-26,16),36)
clear();inst('gr_cargo_container_24m_v06','separate_container',(0,0,0));render('04_separate_container',(0,0,2.6),(25,-24,13),31)
# Show a real broad curve:~15deg over157m, not a disguised tight urban bend.
clear();COL=SHOW;ROOT=None
# Temporary diagram route collection contains swept continuous beam geometry; no vehicle exports.
root=bpy.data.objects.new('DEMO_CURVE_ROOT',None);SHOW.objects.link(root);ROOT=root
pts=routes['gentle_left']['points'];pts=[[x,y,z+8,a,p,k] for x,y,z,a,p,k in pts];guideway(pts)
for p in pts[::48]:inst('gr_track_pier_8m_v06','curve_pier',p[:3],p[3])
# Articulated loco preview on R600 near start of circular portion; use local 45m analytic guide sample for fit.
# Entire route display is for curvature; hardcoded vehicles are intentionally omitted to avoid false pose proof.
render('05_gentle_curve_and_transitions',(120,12,8),(30,-85,100),270)
clear();inst('gr_transfer_switch_L_diverge_v06','switch_selected_left',(0,0,8));inst('gr_track_straight_12m_v06','switch_entry',(-12,0,8))
end=switches['L']['points'][-1];inst('gr_track_straight_24m_v06','left_exit',(end[0],end[1],8),end[3]);inst('gr_track_straight_24m_v06','straight_exit_locked',(180,0,8))
render('06_gentle_transfer_switch',(88,5,7),(20,-70,80),223)
clear();COL=SHOW;ROOT=bpy.data.objects.new('GRADE_DEMO_ROOT',None);SHOW.objects.link(ROOT);pts=[[x,y,z+8,a,p,k] for x,y,z,a,p,k in routes['up_and_level']['points']];guideway(pts)
for p in pts[::48]:
 x,y,z,a,pitch,k=p
 box('grade_pier_base',(x,y,.22),(3.9,3.6,.44),'kit_concrete',.06)
 box('grade_variable_height_shaft',(x,y,(.44+z-2.4)/2),(1.8,1.6,z-2.84),'kit_concrete',.06)
 box('grade_adjusted_bearing_head',(x,y,z-2.10),(3.3,3.4,.60),'kit_concrete',.04,rot=(0,-pitch,0))
render('07_grade_transitions',(60,0,8),(0,-95,22),137)
# Restore assembly scene on save, retain all source props separate.
clear();railstraight(-48,96);inst(None,'original_V05_locomotive',(60,0,8),collection=original);inst('gr_freight_wagon_v06','closed_freight_wagon',(wx,0,8));inst('gr_freight_platform_empty_v06','platform_separate',(px,0,8));inst('gr_cargo_container_24m_v06','container_separate',(px,0,10.25))
cam.data.type='ORTHO';cam.data.ortho_scale=125;t=Vector((22,0,11));cam.location=t+Vector((65,-65,40));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=str(Q/'freight_and_track_kit_v06.blend'),compress=True);print('V06_FREIGHT_AND_TRACK_KIT_DONE',flush=True)
