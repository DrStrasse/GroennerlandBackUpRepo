"""Replace V03 placeholders with actual fitted consoles/seats; READ ONLY character sources."""
import bpy,math,json,sys,hashlib
from pathlib import Path
from mathutils import Vector,Matrix,Euler
R=Path('/home/user');Q=Path('/var/tmp/gr_train_v04');Q.mkdir(exist_ok=True);O=Q/'renders';O.mkdir(exist_ok=True)
sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
bpy.ops.wm.open_mainfile(filepath='/var/tmp/gr_train_v03/cyberpunk_monorail_detail_v03.blend');scene=bpy.context.scene;M={m.name:m for m in bpy.data.materials}
s=(R/'scripts/blockout_cyberpunk_monorail_v02.py').read_text();exec(s[s.index('COL=None;ROOT=None;SOURCES={}'):s.index('# LOCOMOTIVE:')]);exec(s[s.index('def mat('):s.index("mat('armor',")])
COL=bpy.data.collections['gr_m1_locomotive_blockout'];ROOT=next(o for o in COL.objects if o.type=='EMPTY');loco=COL;locoroot=ROOT;scene.collection.children.link(COL)
# Delete only train placeholder furniture and controls. Never write character files.
remove=['operator_console','display_surface','display','seat','seat_back','seat_pedestal','console_switch','console_driver_throttle','emergency_stop','forward_monitor_bezel','forward_monitor_screen','monitor_telemetry']
for ob in list(COL.objects):
 if any(ob.name==n or ob.name.startswith(n+'.') for n in remove):bpy.data.objects.remove(ob,do_unlink=True)
mat('cab_graphite',(.035,.059,.072),.65,.36);mat('cab_frame',(.12,.18,.20),.75,.34);mat('upholstery',(.025,.043,.052),.05,.73);mat('seat_insert',(.075,.105,.11),.02,.82);mat('control_ivory',(.62,.70,.67),.10,.5);mat('control_red',(.48,.024,.014),.3,.4);mat('rubber_boot',(.012,.017,.019),0,.82);mat('fit_uniform',(.27,.31,.29),.05,.7);mat('fit_skin',(.49,.38,.28),0,.72)
FLOOR=5.09;SX=-16.50;YS=[-1.24,1.24]
# Real shared desk across both stations: thin worktop and hollow knee pockets.
box('bridge_console_front_spine',(-14.90,0,5.59),(.21,4.58,.92),'cab_graphite',.06)
box('bridge_console_top',(-15.40,0,5.99),(1.20,4.65,.12),'cab_frame',.06)
# Large real knee voids under top, with narrow supports only outside occupant envelope.
for y in [-2.21,0,2.21]:
 box('desk_structural_leg',(-15.18,y,5.52),(.48,.18,.86),'cab_graphite',.035)
 box('desk_floor_bracket',(-15.18,y,5.14),(.64,.30,.09),'steel',.02)
 for x in [-15.4,-14.98]:cyl('desk_bracket_fixing',(x,y,5.20),.035,.035,'steel')
# Wraparound instrument layout for each operator.
for idx,y in enumerate(YS):
 box('station_sloped_control_deck',(-15.91,y,6.03),(.43,1.03,.09),'cab_graphite',.035,rot=(0,math.radians(-12),0))
 # Large readable inclined monitor, not a glowing tablet sitting flat on a cube.
 rod('main_display_support',(-15.12,y,6.02),(-15.12,y,6.35),.055,'steel')
 box('main_terminal_bezel',(-15.20,y,6.36),(.52,.83,.075),'black',.035,rot=(0,math.radians(-58),0))
 screen=box('main_terminal_screen',(-15.241,y,6.386),(.445,.737,.012),None,.008,rot=(0,math.radians(-58),0))
 screen.data.materials.append(sorted((m for m in bpy.data.materials if m.name.startswith('packed_preview_console_'+str(idx))),key=lambda m:m.name)[-1])
 box('keyboard_recess',(-15.91,y,6.095),(.24,.57,.018),'black',.018,rot=(0,math.radians(-12),0))
 for row in range(4):
  for col in range(10):box('keycap',(-16.005+row*.051,y-.25+col*.055,6.119+row*.010),(.036,.040,.013),'control_ivory',.004)
 # Dedicated mechanical traction/brake quadrant next to each armrest.
 yy=y+(-.51 if idx==0 else .51)
 box('traction_quadrant',(-16.04,yy,5.94),(.46,.22,.16),'cab_graphite',.025)
 box('traction_gate',(-16.04,yy,6.027),(.31,.035,.012),'rubber_boot',.006)
 rod('traction_lever',(-16.02,yy,6.03),(-16.10,yy,6.20),.023,'steel');cyl('traction_grip',(-16.10,yy,6.20),.039,.12,'black',(0,1,0),12)
 for j in range(5):box('lever_detent',(-16.18+j*.066,yy+.06,6.033),(.016,.025,.009),'control_ivory',.002)
 yy=y+(.47 if idx==0 else -.47)
 box('switch_cluster',(-15.90,yy,6.08),(.40,.21,.075),'cab_graphite',.02,rot=(0,math.radians(-12),0))
 for j in range(4):
  cyl('toggle_base',(-16.04+j*.085,yy,6.14+j*.015),.022,.018,'steel')
  rod('toggle_switch',(-16.04+j*.085,yy,6.15+j*.015),(-16.055+j*.085,yy,6.19+j*.015),.008,'control_ivory')
 cyl('stop_button_base',(-15.62,yy,6.06),.068,.04,'amber');cyl('stop_button',(-15.62,yy,6.10),.05,.045,'control_red')
 # Analogue backup instruments on the left wing; dark faces and actual needles.
 for j in range(2):
  xx=-15.6+j*.19;gy=y-.39
  cyl('backup_gauge_body',(xx,gy,6.10),.074,.035,'steel')
  cyl('backup_gauge_face',(xx,gy,6.121),.060,.01,'black')
  rod('backup_gauge_needle',(xx,gy,6.130),(xx+.03,gy+.027,6.130),.004,'control_ivory')
 # Pedals under desk, not a solid terminal block occupying both knees.
 for py in [y-.15,y+.15]:
  rod('pedal_pivot',(-15.95,py,5.12),(-15.86,py,5.25),.025,'steel')
  box('driver_foot_pedal',(-15.83,py,5.27),(.25,.16,.035),'rubber_boot',.016,rot=(0,math.radians(-20),0))
  for j in range(4):box('pedal_grip',(-15.93+j*.057,py,5.295),(.012,.14,.013),'steel',.003,rot=(0,math.radians(-20),0))
 # Adjustable sprung train driver's seat, no primitive cube cushion/back.
 for py in [y-.22,y+.22]:
  box('seat_slide_rail',(SX,py,5.145),(.70,.065,.09),'steel',.018)
  for xx in [SX-.27,SX+.27]:cyl('seat_rail_fixing',(xx,py,5.205),.026,.025,'steel')
 box('seat_suspension_base',(SX,y,5.27),(.43,.42,.16),'cab_frame',.035)
 for side in [-1,1]:
  rod('seat_scissor_link',(SX-.18,y+side*.19,5.28),(SX+.17,y+side*.19,5.45),.025,'steel')
  rod('seat_scissor_link',(SX+.18,y+side*.19,5.28),(SX-.17,y+side*.19,5.45),.025,'steel')
 cyl('seat_air_spring',(SX,y,5.38),.11,.18,'rubber_boot',vertices=16)
 box('seat_pan_frame',(SX+.015,y,5.48),(.57,.60,.075),'cab_graphite',.035)
 box('sculpted_seat_cushion',(SX+.035,y,5.545),(.51,.49,.105),'seat_insert',.045)
 for side in [-1,1]:box('seat_thigh_bolster',(SX+.01,y+side*.258,5.58),(.49,.095,.15),'upholstery',.045)
 box('rounded_seat_front_lip',(SX+.275,y,5.525),(.10,.46,.12),'upholstery',.045)
 box('seat_back_shell',(SX-.285,y,5.99),(.095,.57,.86),'cab_graphite',.05,rot=(0,math.radians(-10),0))
 box('seat_back_padding',(SX-.225,y,6.01),(.12,.41,.74),'seat_insert',.05,rot=(0,math.radians(-10),0))
 box('seat_lumbar_support',(SX-.16,y,5.82),(.12,.42,.18),'upholstery',.045)
 for side in [-1,1]:
  box('seat_back_side_bolster',(SX-.21,y+side*.23,6.05),(.15,.10,.62),'upholstery',.045,rot=(0,math.radians(-10),0))
  rod('armrest_pivot',(SX-.23,y+side*.34,5.68),(SX-.23,y+side*.34,5.94),.027,'steel')
  box('padded_armrest',(SX+.005,y+side*.34,5.97),(.42,.10,.075),'upholstery',.035)
  cyl('backrest_recline_knob',(SX-.27,y+side*.34,5.67),.055,.04,'black',(0,side,0),12)
  rod('headrest_post',(SX-.37,y+side*.12,6.29),(SX-.39,y+side*.12,6.43),.018,'steel')
 box('adjustable_headrest',(SX-.39,y,6.46),(.14,.34,.20),'upholstery',.05,rot=(0,math.radians(-10),0))
 rod('seat_adjustment_handle',(SX+.17,y-.34,5.47),(SX+.30,y-.34,5.47),.022,'amber')
 box('seat_belt_buckle',(SX-.12,y+.31,5.61),(.09,.045,.065),'control_red',.015)
 # Console identification plate faces the driver in +X view.
 text('station_identity','DRIVER' if idx==0 else 'SYSTEMS',(-16.08,y,5.99),.10,'lettering',rot=(0,-math.pi/2,-math.pi/2))
# Upper instrument brow: three smaller screens in one angled panel above the desk.
box('bridge_upper_instrument_brow',(-14.53,0,6.81),(.20,3.9,.72),'cab_graphite',.05)
for idx,y in enumerate([-1.23,0,1.23]):
 box('brow_monitor_bezel',(-14.68,y,6.82),(.10,1.02,.59),'black',.03)
 screen=box('brow_monitor_screen',(-14.74,y,6.82),(.012,.91,.49),None,.006);screen.data.materials.append(sorted((m for m in bpy.data.materials if m.name.startswith('packed_preview_instrument_'+str(idx))),key=lambda m:m.name)[-1])
# Low-glare practical lighting instead of bright empty screen rectangles.
for ob in scene.objects:
 if ob.type=='LIGHT' and 'cabin light' in ob.name:ob.data.energy=250
for y in YS:
 l=bpy.data.lights.new('Cab work light','AREA');l.energy=100;l.size=1.1;ob=bpy.data.objects.new(l.name,l);scene.collection.objects.link(ob);ob.location=(-16.3,y,15.35)
# Read authentic V35 m04/m07/m09 SMDs, cache hashes and anthropometry; NO write operations.
base=Path('/var/tmp/gr44/release/v35/modelsrc/h');files=['body','body_of','lo_jb_std','head','hand_glove','belt','holster'];data={};manifest=[];measurements={}
for face in ['m04','m07','m09']:
 parts={};pts=[]
 for name in files:
  path=base/face/'army/svc'/(name+'.smd');d=read_smd(path);parts[name]=d;pts.extend(Vector(tuple(float(x)*.0254 for x in v[1:4])) for _,vs in d['triangles'] for v in vs)
  manifest.append({'path':str(path),'sha256':hashlib.sha256(path.read_bytes()).hexdigest(),'used_read_only':True})
 data[face]=parts;measurements[face]={'standing_mesh_height_m':max(v.z for v in pts)-min(v.z for v in pts),'hip_clothed_width_m':None,'same_body_mesh_as_m07':hashlib.sha256((base/face/'army/svc/body_of.smd').read_bytes()).hexdigest()==hashlib.sha256((base/'m07/army/svc/body_of.smd').read_bytes()).hexdigest()}
# Transform Source coordinates (X across,Y rear,Z up), SU->metres, into train axes.
C=Matrix(((0,-1,0),(1,0,0),(0,0,1)));C4=C.to_4x4()
fit=bpy.data.collections.new('FIT_ONLY_V35_CHARACTERS_NOT_TRAIN_EXPORT');scene.collection.children.link(fit);fitroot=bpy.data.objects.new('READ_ONLY_V35_FITTING_INSTANCES',None);fit.objects.link(fitroot)
landmarks={}
def pose_character(face,location,label,standing=False):
 global COL,ROOT
 COL=fit;ROOT=fitroot;parts=data[face];d=parts['body_of'];nodes=d['nodes'];frame=d['frames'][0];old={};new={};names={n:i for i,(n,_) in nodes.items()}
 for i,(name,parent) in nodes.items():
  a=frame[i];local=Matrix.Translation(Vector(a[:3]))@Euler(a[3:],'XYZ').to_matrix().to_4x4();m=old[parent]@local if parent>=0 else local;old[i]=m
 # Converted binds in metres, rotations preserved under axis change.
 for i,m in list(old.items()):
  t=C4@m@C4.inverted();t.translation*=.0254;old[i]=t
 hip=Vector(location)
 for i,(name,parent) in nodes.items():
  if parent<0:
   t=old[i].copy();t.translation=hip if not standing else hip+old[i].translation;new[i]=t;continue
  candidate=new[parent]@old[parent].inverted()@old[i];target=None;childname=None
  if not standing:
   if name.endswith('_Thigh'):target=Vector((1,0,-.045));childname=name.replace('_Thigh','_Calf')
   elif name.endswith('_Calf'):target=Vector((.12,0,-1));childname=name.replace('_Calf','_Foot')
   elif name.endswith('_Foot'):target=Vector((1,0,-.1));childname=name.replace('_Foot','_Toe0')
   elif name.endswith('_UpperArm'):target=Vector((.33,0,-1));childname=name.replace('_UpperArm','_Forearm')
   elif name.endswith('_Forearm'):target=Vector((1,0,.35));childname=name.replace('_Forearm','_Hand')
  if target is not None and childname in names:
   ch=names[childname];oldvec=old[ch].translation-old[i].translation;rot=oldvec.rotation_difference(target.normalized()).to_matrix().to_4x4();rot=rot@old[i];rot.translation=candidate.translation;candidate=rot
  new[i]=candidate
 transforms={i:new[i]@old[i].inverted() for i in nodes};allpoints=[];partbounds={}
 for part,pd in parts.items():
  vs=[];fs=[];lookup={}
  for material,tri in pd['triangles']:
   faceids=[]
   for v in tri:
    p=C@Vector(tuple(float(x)*.0254 for x in v[1:4]));links=weights(v);p=sum(((transforms[b]@p)*w for b,w in links),Vector((0,0,0)));key=tuple(round(x,6) for x in p)
    if key not in lookup:lookup[key]=len(vs);vs.append(tuple(p))
    faceids.append(lookup[key])
   fs.append(tuple(faceids))
  ob=mesh(label+'_'+part,vs,fs,'fit_skin' if part=='head' else 'fit_uniform',0);ob['source_file']=str(base/face/'army/svc'/(part+'.smd'));ob['for_fitting_only']=True
  for poly in ob.data.polygons:poly.use_smooth=True
  allpoints.extend(Vector(p) for p in vs);partbounds[part]={'min':[min(p[k] for p in vs) for k in range(3)],'max':[max(p[k] for p in vs) for k in range(3)]}
 # Eye estimate uses original QC eyeball absolute bind-space position for m07; other faces head offset comparison only.
 eye=transforms[names['ValveBiped.Bip01_Head1']]@(C@Vector((-.12*.0254,-3.22*.0254,67.17*.0254)))
 landmarks[label]={'face':face,'pose':'standing' if standing else 'weighted seated pose from actual ValveBiped binds','hip_joint_m':list(hip),'eye_proxy_m':list(eye),'eye_proxy_note':'QC m07 eye-height reference transformed by Head1; face-specific eye details not final','foot_mesh_min_z_m':partbounds['lo_jb_std']['min'][2],'head_top_z_m':partbounds['head']['max'][2],'part_bounds':partbounds}
 return [o for o in fit.objects if o.name.startswith(label)]
# Driver and observer from actual previously made characters. Other face measured, body hash checked.
driver=pose_character('m07',(SX,YS[0],5.69),'M07_SEATED_DRIVER')
observer=pose_character('m09',(SX,YS[1],5.69),'M09_SEATED_SYSTEMS')
COL=loco;ROOT=locoroot
# Fitting geometry is scene-only at local source coordinates +8m above ground.
fitroot.location.z=8
for o in observer:o.hide_render=True
# Cab-only local bound/clearance report; numeric controls are not native collision acceptance.
qa={'iteration':'V04_CAB_REBUILD_ACTUAL_V35_BODY_FIT','source_character_files':manifest,'character_measurements':measurements,'posed_landmarks':landmarks,'source_units_conversion_m_per_SU':.0254,'character_scale':1.0,'cab_floor_m':FLOOR,'seat_cushion_top_m':5.5975,'seat_nominal_height_above_floor_m':.5075,'seat_cushion_width_m':.49,'seat_clear_between_bolsters_m':.421,'seat_pan_depth_m':.51,'seat_station_centers_y_m':YS,'desk_top_m':6.05,'knee_space_top_m':5.93,'operator_to_control_front_dx_m':.42,'center_support_clear_aisle_width_m':1.30,'fit_characters_are_export_parts':False,'character_sources_modified':False,'native_compiler_executed':False,'game_executed':False,'collision_and_dynamic_reach_validation_pending':True}
for row in manifest:assert hashlib.sha256(Path(row['path']).read_bytes()).hexdigest()==row['sha256']
(Q/'CAB_FIT_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print('V35_LANDMARKS',json.dumps(landmarks),flush=True)
scene.collection.children.unlink(loco)
# Interior camera views all in assembled coordinates; exterior train remains unchanged.
cam=scene.camera;scene.cycles.samples=40;scene.cycles.use_denoising=False;scene.cycles.sample_clamp_indirect=2;scene.render.resolution_x=1100;scene.render.resolution_y=800
exec(s[s.index('def render('):s.index("render('01_locomotive_assembly'")])
render('01_driver_station_with_v35',(-15.63,-.9,14.0),(-2.75,-.80,.55),5,True)
for ob in driver:ob.hide_render=True
render('02_console_and_seats',(-15.85,0,13.97),(-2.6,-.1,.6),5,True)
# Cutaway: remove only camera-obstructing hull surfaces from render, never from source.
hidden=[]
for ob in loco.objects:
 if any(ob.name.startswith(k) for k in ['cab_lower_armour','cab_door_flanking','integrated_cab_pillar','cab_window','cab_armoured_brow','cab_side_inset','cab_sloped_shoulder','cab_back','cab_flat_integrated_roof','door_upper_lintel','open_entry_door','cab_end_upper_armour']):
  if not ob.hide_render:hidden.append(ob);ob.hide_render=True
for ob in driver:ob.hide_render=False
render('03_side_cutaway_actual_body',(-16.2,-1.24,13.91),(0,-12,.40),4.25)
for ob in driver:ob.hide_render=True
render('04_driver_seat_detail',(-16.55,-1.24,13.84),(-1.1,-1.65,.75),2.50)
for ob in hidden:ob.hide_render=False
for ob in driver:ob.hide_render=False
# Save with driver visible for reproducible fit, fit collection clearly excluded from train exports.
cam.data.type='PERSP';cam.data.lens=20;t=Vector((-15.63,-.9,14.0));cam.location=t+Vector((-2.75,-.80,.55));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=str(Q/'cyberpunk_monorail_cab_v04.blend'),compress=True);print('V04_CAB_REBUILD_DONE',flush=True)
