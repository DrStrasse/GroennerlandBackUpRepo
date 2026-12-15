"""V05: structural cab plinth, connected guardrails, built stair flights. Preview geometry, not certified rail hardware."""
import bpy,math,json,sys,hashlib
from pathlib import Path
from mathutils import Vector,Matrix,Euler
R=Path('/home/user');Q=Path('/var/tmp/gr_train_v05');Q.mkdir(exist_ok=True);O=Q/'renders';O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/var/tmp/gr_train_v04/cyberpunk_monorail_cab_v04.blend');scene=bpy.context.scene;M={m.name:m for m in bpy.data.materials}
s=(R/'scripts/blockout_cyberpunk_monorail_v02.py').read_text();exec(s[s.index('COL=None;ROOT=None;SOURCES={}'):s.index('# LOCOMOTIVE:')]);exec(s[s.index('def mat('):s.index("mat('armor',")])
# Direct data API primitives avoid thousands of context/depsgraph updates.
def box(name,loc,size,material='armor',r=.04,rot=None):
 x,y,z=[v/2 for v in size];verts=[(-x,-y,-z),(x,-y,-z),(x,y,-z),(-x,y,-z),(-x,-y,z),(x,-y,z),(x,y,z),(-x,y,z)]
 ob=mesh(name,verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],material,0);ob.location=loc
 if rot:ob.rotation_euler=rot
 return bevel(ob,r)
def cyl(name,loc,radius,depth,material='steel',axis=(0,0,1),vertices=20):
 verts=[(radius*math.cos(i*math.tau/vertices),radius*math.sin(i*math.tau/vertices),z) for z in [-depth/2,depth/2] for i in range(vertices)]
 faces=[tuple(reversed(range(vertices))),tuple(range(vertices,2*vertices))]+[(i,(i+1)%vertices,(i+1)%vertices+vertices,i+vertices) for i in range(vertices)]
 ob=mesh(name,verts,faces,material,0);ob.location=loc;ob.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
 return bevel(ob,.012)
def railcap(loc):
 n=10;k=6;vs=[]
 for j in range(k+1):
  for i in range(n):vs.append((.031*math.sin(math.pi*j/k)*math.cos(math.tau*i/n),.031*math.sin(math.pi*j/k)*math.sin(math.tau*i/n),.031*math.cos(math.pi*j/k)))
 fs=[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k) for i in range(n)]
 ob=mesh('handrail_round_end',vs,fs,'access_steel',0);ob.location=loc
 for p in ob.data.polygons:p.use_smooth=True
COL=bpy.data.collections['gr_m1_locomotive_blockout'];ROOT=next(o for o in COL.objects if o.type=='EMPTY');loco=COL;scene.collection.children.link(COL)
mat('access_graphite',(.085,.13,.155),.72,.4);mat('access_steel',(.26,.32,.34),.75,.35);mat('tread_dark',(.045,.064,.071),.4,.65);mat('access_safety',(.85,.40,.065),.3,.5)
# All old sketch rails/individual floating treads, old door, and internal bridge slab removed.
remove=['service_walkway','walkway_stanchion','walkway_rail','cab_entry_tread','entry_handrail','rear_deck','internal_bridge_step','bridge_stair_handrail','stair_nonslip_rib','raised_operator_bridge','open_entry_door','door_grab','entry_sill_warning','cab_access_grab_rail']
for ob in list(COL.objects):
 if any(ob.name==n or ob.name.startswith(n+'.') for n in remove):bpy.data.objects.remove(ob,do_unlink=True)
# Coupler drawbars visibly connect old heads to longitudinal frame.
for end in [-1,1]:
 box('coupler_structural_drawbar',(end*21.05,0,1.28),(1.95,.38,.32),'steel',.04)
 box('coupler_frame_socket',(end*20.25,0,1.40),(.55,.78,.48),'access_graphite',.035)
# Deep structural plinth connects cabin floor Z3.32 down to main chassis, rather than an unsupported hut.
box('cab_loadbearing_lower_box',(-16.73,0,2.53),(6.54,5.14,1.34),'armor',.09)
for side in [-1,1]:
 box('cab_longitudinal_bearing_sill',(-16.73,side*2.43,2.38),(6.86,.24,1.06),'access_graphite',.04)
 for x in [-19.73,-18.10,-16.46,-14.83,-13.58]:
  box('cab_frame_vertical_web',(x,side*2.60,2.67),(.17,.13,1.04),'armor_light',.025)
  for z in [2.26,3.08]:cyl('cab_web_bolt',(x,side*2.69,z),.045,.045,'steel',(0,side,0),6)
 for x in [-18.90,-17.26,-15.64,-14.14]:
  box('cab_plinth_service_plate',(x,side*2.606,2.65),(1.27,.055,.69),'access_graphite',.035)
  rod('cab_plinth_plate_handle',(x-.13,side*2.67,2.65),(x+.13,side*2.67,2.65),.018,'steel')
 # Main frame to extended walkway: real outriggers with gusset webs.
 for x in [-20.4,-18,-15.5,-12,-8,-4,0,4,8,12,16,19.4]:
  box('walkway_outrigger',(x,side*3.03,1.93),(.15,1.51,.23),'access_graphite',.025)
  # Triangular vertical support web, extruded 100mm in X.
  vs=[(x-.05,side*2.48,1.42),(x-.05,side*2.48,1.91),(x-.05,side*3.70,1.91),(x+.05,side*2.48,1.42),(x+.05,side*2.48,1.91),(x+.05,side*3.70,1.91)]
  mesh('walkway_triangular_gusset',vs,[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(2,0,3,5)],'access_graphite',.012)
 # Both side walkways are connected, with edge channels and non-slip tread strips.
 y=side*3.24
 box('walkway_structural_deck',(-.60,y,2.14),(40.90,1.12,.12),'access_graphite',.025)
 for edge in [side*2.70,side*3.78]:box('walkway_edge_channel',(-.6,edge,2.04),(40.9,.08,.22),'steel',.015)
 for x in [-20.6+i*.42 for i in range(97)]:box('walkway_nonslip_bar',(x,y,2.208),(.024,1.01,.014),'tread_dark',.003)
box('rear_cross_platform',(-20.7,0,2.14),(1.15,7.60,.12),'access_graphite',.025)
for y in [-3.4+i*.2 for i in range(35)]:box('rear_platform_nonslip',(-20.7,y,2.208),(1.03,.018,.014),'tread_dark',.003)
# Guardrail helper: continuous connected top rail, midrail, anchored posts, closed rounded ends.
def bolt(loc,axis=(0,0,1),radius=.029):return cyl('access_hex_bolt',loc,radius,.035,'steel',axis,6)
def post_at(p,base,height=1.10,toe=True):
 x,y=p;box('guardrail_post_foot',(x,y,base+.018),(.16,.15,.036),'steel',.008)
 for dx in [-.051,.051]:
  for dy in [-.046,.046]:bolt((x+dx,y+dy,base+.052))
 rod('guardrail_upright',(x,y,base+.035),(x,y,base+height),.026,'access_steel')
 for z in [base+.14,base+.82]:cyl('guardrail_post_clamp',(x,y,z),.036,.06,'access_graphite')

def railing(a,b,z0,z1=None,height=1.10,toe=True):
 if z1 is None:z1=z0
 a,b=Vector(a),Vector(b);length=(b-a).length;n=max(1,math.ceil(length/1.45))
 for i in range(n+1):
  t=i/n;p=a.lerp(b,t);post_at(p,z0+(z1-z0)*t,height)
 for h in [height,.55]:rod('continuous_guardrail',(a.x,a.y,z0+h),(b.x,b.y,z1+h),.030 if h==height else .022,'access_steel')
 if toe:
  # Toe board along actual slope, not a floating horizontal strip.
  aa=Vector((a.x,a.y,z0+.085));bb=Vector((b.x,b.y,z1+.085));d=bb-aa;ob=box('toe_board',(aa+bb)/2,(d.length,.045,.14),'access_graphite',.008);ob.rotation_euler.z=math.atan2(d.y,d.x);ob.rotation_euler.y=-math.atan2(d.z,math.hypot(d.x,d.y))
 # Smooth terminal ends as round connector caps, no jagged cut wire.
 for p,z in [(a,z0),(b,z1)]:
  railcap((p.x,p.y,z+height))
# Opposite side full rail; access side breaks ONLY at proper stair transitions.
railing((-21.23,3.76),(19.85,3.76),2.20)
railing((-21.23,-3.76),(-21.07,-3.76),2.20)
railing((-14.99,-3.76),(19.85,-3.76),2.20)
railing((-21.23,-3.76),(-21.23,3.76),2.20)
for side in [-1,1]:railing((19.85,side*3.76),(19.85,side*2.78),2.20)
print('V05_CONTINUOUS_GUARDS_BUILT',flush=True)
# Generic fabricated stair: steel stringers, supported slatted treads, contrasting nosing, no floating cubes.
def flight(name,start,run_dir,run,width,rise,n):
 start=Vector(start);d=Vector((run_dir[0],run_dir[1],0)).normalized();cross=Vector((-d.y,d.x,0));going=run/n;r=rise/n
 for i in range(n):
  c=start+d*(going*(i+.5))+Vector((0,0,r*(i+1)))
  # Two side stringers are built separately after treads.
  angle=math.atan2(d.y,d.x)
  for dy in [-width*.36,0,width*.36]:
   ob=box(name+'_tread_crossmember',c+cross*dy+Vector((0,0,-.055)),(going+.025,.06,.09),'access_graphite',.01);ob.rotation_euler.z=angle
  # Five true metal bearing bars across the tread (preview geometry, not a texture).
  for j in range(5):
   p=c+d*(-going*.40+j*going*.20)
   ob=box(name+'_anti_slip_bearing_bar',p,(.025,width,.035),'access_steel',.005);ob.rotation_euler.z=angle
  p=c+d*(going*.46)+Vector((0,0,.002));ob=box(name+'_contrasting_nosing',p,(.035,width,.038),'access_safety',.004);ob.rotation_euler.z=angle
 for side in [-1,1]:
  a=start+cross*(side*(width/2+.025))+Vector((0,0,-.08));b=start+d*run+cross*(side*(width/2+.025))+Vector((0,0,rise-.08));delta=b-a
  ob=box(name+'_solid_stringer',(a+b)/2,(delta.length,.085,.20),'access_graphite',.015);ob.rotation_euler.z=math.atan2(delta.y,delta.x);ob.rotation_euler.y=-math.atan2(delta.z,math.hypot(delta.x,delta.y))
  for p in [a,b]:
   box(name+'_stringer_mount',p+Vector((0,0,-.08)),(.25,.20,.07),'steel',.01)
   for dx in [-.065,.065]:bolt(p+Vector((dx,0,-.025)))
 return start+d*run+Vector((0,0,rise))
# cabin side entry landing and two opposite flights, allowing through travel along walkway.
box('cab_exterior_entry_landing',(-18.03,-3.24,3.26),(2.16,1.12,.12),'access_graphite',.025)
for x in [-19.04,-18.4,-17.7,-17.02]:
 for y in [-3.70,-2.80]:
  box('landing_load_post',(x,y,2.69),(.12,.12,1.10),'access_graphite',.018)
  box('landing_post_base',(x,y,2.23),(.24,.24,.06),'steel',.01)
  for dx in [-.07,.07]:bolt((x+dx,y,2.28))
for x in [-18.8,-17.5]:rod('landing_diagonal_brace',(x-.25,-3.70,2.25),(x+.30,-3.70,3.19),.045,'steel')
for i in range(9):box('entry_landing_nonslip',(-19.01+i*.245,-3.24,3.328),(.025,1.01,.015),'tread_dark',.003)
flight('rear_entry_stair',(-21.07,-3.24,2.20),(1,0),1.96,1.0,1.12,7)
flight('forward_entry_stair',(-14.99,-3.24,2.20),(-1,0),1.96,1.0,1.12,7)
for y in [-3.76,-2.72]:
 railing((-21.07,y),(-19.11,y),2.20,3.32)
 railing((-16.95,y),(-14.99,y),3.32,2.20)
railing((-19.11,-3.76),(-16.95,-3.76),3.32)
# Inner guard at rear corner only: DOOR OPENING REMAINS FREE, no rail crossing it.
railing((-19.11,-2.72),(-18.60,-2.72),3.32)
# Proper threshold and sliding door parked forward, not an outward leaf blocking the stairs.
box('cab_entry_threshold',(-17.80,-2.65,3.305),(1.42,.32,.06),'steel',.012)
box('cab_entry_front_jamb_closure',(-16.55,-2.59,4.53),(.80,.16,2.42),'armor',.035)
for x in [-18.57,-17.00]:
 box('door_reinforced_jamb',(x,-2.68,4.53),(.12,.16,2.42),'armor_light',.02)
 rod('door_vertical_grab',(x,-2.80,3.80),(x,-2.80,4.63),.025,'access_steel')
box('sliding_door_parked_open',(-16.27,-2.76,4.53),(1.40,.105,2.32),'armor_light',.045)
box('door_recessed_lower_panel',(-16.27,-2.825,4.28),(1.16,.035,1.26),'access_graphite',.025)
box('door_inspection_window',(-16.27,-2.825,5.17),(.94,.025,.32),'glass',.02)
rod('sliding_door_grab',(-16.76,-2.88,4.16),(-16.76,-2.88,4.56),.023,'steel')
box('sliding_door_header_track',(-17.29,-2.75,5.80),(3.10,.17,.16),'access_graphite',.025)
for x in [-16.80,-15.75]:cyl('door_track_roller',(x,-2.86,5.79),.07,.04,'steel',(0,1,0),12)
# Replace too-steep internal single run with a real quarter-turn two-flight stair and landing.
# Raised bridge notch keeps stair treads clear of the existing operator floor.
box('operator_bridge_front_floor',(-15.21,0,4.99),(3.18,4.70,.20),'black',.025)
box('bridge_left_notch_wing',(-16.97,-1.65,4.99),(.70,1.40,.20),'black',.025)
box('bridge_right_notch_wing',(-16.97,1.32,4.99),(.70,2.06,.20),'black',.025)
# Flight1 travels +Y, flight2 +X; intermediate landing at4.205m.
flight('internal_lower_stair',(-18.55,-2.05,3.32),(0,1),1.15,1.0,.885,5)
box('internal_turn_landing',(-18.55,-.35,4.145),(1.20,1.10,.12),'access_graphite',.02)
flight('internal_upper_stair',(-17.95,-.35,4.205),(1,0),1.15,1.0,.885,5)
# Posts support landing from floor, real edges and side stringers carry the runs.
for x in [-19.07,-18.03]:
 for y in [-.82,.12]:box('internal_landing_column',(x,y,3.75),(.09,.09,.86),'steel',.012)
# Follow stair outside and landing return, leaving both access and operator exit unobstructed.
railing((-19.10,-2.05),(-19.10,-.90),3.32,4.205,height=.95,toe=False)
railing((-19.10,-.90),(-19.10,.20),4.205,height=.95)
railing((-19.10,.20),(-17.95,.20),4.205,height=.95)
railing((-17.95,.20),(-16.80,.20),4.205,5.09,height=.95,toe=False)
railing((-17.95,-.90),(-16.80,-.90),4.205,5.09,height=.95,toe=False)
# Step-free bridge exit at X-16.80, no end rail in front of the player.
for x in [-16.75,-16.60]:box('bridge_top_step_warning',(x,-.35,5.102),(.04,1.0,.015),'access_safety',.003)
print('V05_STAIRS_AND_SUPPORTS_BUILT',flush=True)
# Fit copies kept for checking only; show seated driver in cutaway, hide during exterior previews.
fit=bpy.data.collections.get('FIT_ONLY_V35_CHARACTERS_NOT_TRAIN_EXPORT');fitobjects=list(fit.objects) if fit else [];prevfit={o:o.hide_render for o in fitobjects}
for ob in fitobjects:ob.hide_render=True
# Actual V35 male07 standing on landing, unchanged 1:1 scale, scene-only.
sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
base=Path('/var/tmp/gr44/release/v35/modelsrc/h');parts=['body','body_of','lo_jb_std','head','hand_glove','belt','holster'];data={'m07':{k:read_smd(base/'m07/army/svc'/(k+'.smd')) for k in parts}}
C=Matrix(((0,-1,0),(1,0,0),(0,0,1)));C4=C.to_4x4();landmarks={};fitroot=next(o for o in fit.objects if o.type=='EMPTY');locoroot=ROOT
src=(R/'scripts/refine_monorail_cab_v04.py').read_text();fn=src[src.index('def pose_character('):src.index('# Driver and observer')]
fn=fn.replace('if not standing:\n   if name.endswith', 'if True:\n   if not standing and name.endswith').replace("elif name.endswith('_Calf')","elif not standing and name.endswith('_Calf')").replace("elif name.endswith('_Foot')","elif not standing and name.endswith('_Foot')").replace('target=Vector((.33,0,-1))','target=Vector((.03,0,-1)) if standing else Vector((.33,0,-1))').replace('target=Vector((1,0,.35))','target=Vector((.03,0,-1)) if standing else Vector((1,0,.35))')
exec(fn);standing=pose_character('m07',(-17.78,-3.24,3.32),'M07_ENTRY_STANDING',standing=True)
COL=loco;ROOT=locoroot
# Compute stair envelope and hash lock original character inputs once more.
q4=json.loads(Path('/var/tmp/gr_train_v04/CAB_FIT_QA.json').read_text())
for row in q4['source_character_files']:assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
qa={'iteration':'V05_STRUCTURAL_CAB_RAILS_AND_STAIRS','cab_lower_box_connected_to_frame':True,'cab_plinth_top_m':3.20,'cab_entry_floor_m':3.32,'walkway_top_m':2.20,'walkway_width_m':1.12,'external_rail_height_m':1.10,'rail_max_nominal_post_spacing_m':1.45,'external_stairs':{'flights':2,'steps_per_flight':7,'riser_m':.16,'going_m':.28,'tread_width_m':1.0,'landing_length_m':2.16},'internal_stairs':{'flights':2,'steps_per_flight':5,'riser_m':.177,'going_m':.23,'tread_width_m':1.0,'turn_landing_m':[1.2,1.1]},'entry_door_nominal_clear_width_m':1.40,'entry_door_nominal_clear_height_m':2.30,'entry_door_guardrail_crosses_opening':False,'cab_source_characters_read_only_hashes_rechecked':len(q4['source_character_files']),'character_sources_modified':False,'loco_includes_track':False,'fit_only_characters_export':False,'engineering_certification':False,'native_compiler_executed':False,'game_executed':False,'dynamic_player_collision_and_walkthrough_pending':True,'standing_actual_m07_on_landing':landmarks}
(Q/'ACCESS_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
scene.collection.children.unlink(loco)
# Studio light for exterior details, fixed floor large enough for full long train.
cam=scene.camera;scene.cycles.samples=28;scene.cycles.use_denoising=False;scene.render.resolution_x=1150;scene.render.resolution_y=800
exec(s[s.index('def render('):s.index("render('01_locomotive_assembly'")])
render('01_supported_cab_entry',(-17.1,-.70,11.65),(-15,-20,8),14.3)
render('02_stairs_and_open_door',(-17.8,-2.7,11.75),(-2,-17,5),9.0)
render('03_side_support_and_rails',(-16.7,0,10.7),(0,-35,2),12.4)
render('04_full_train',(-.5,0,11),(48,-45,16),61)
# Internal section for the new turn stair; walls/roof hidden ONLY for this render.
hidden=[]
for ob in loco.objects:
 if ob.type=='FONT' or any(ob.name.startswith(k) for k in ['cab_lower_armour','cab_door_flanking','integrated_cab_pillar','cab_window','cab_armoured_brow','cab_side_inset','cab_sloped_shoulder','cab_back','cab_flat_integrated_roof','door_upper_lintel','cab_end_upper_armour','sliding_door','door_reinforced','cab_entry_front_jamb','door_vertical_grab']):
  if not ob.hide_render:hidden.append(ob);ob.hide_render=True
for ob in standing:ob.hide_render=True
for ob in fitobjects:
 if ob.name.startswith('M07_SEATED_DRIVER'):ob.hide_render=False
render('05_internal_turn_stair',(-17.5,-.45,12.3),(-7,-10,8),7.3)
for ob in hidden:ob.hide_render=False
for ob in fitobjects:ob.hide_render=prevfit[ob]
for ob in standing:ob.hide_render=True
# Clear assembly overview when opening saved source.
cam.data.type='ORTHO';cam.data.ortho_scale=14.3;t=Vector((-17.1,-.70,11.65));cam.location=t+Vector((-15,-20,8));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=str(Q/'cyberpunk_monorail_access_v05.blend'),compress=True);print('V05_ACCESS_STRUCTURE_DONE',flush=True)
