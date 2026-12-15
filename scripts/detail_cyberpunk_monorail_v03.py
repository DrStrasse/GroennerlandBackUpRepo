"""V03 detailed geometry on user-approved V02 silhouette. Not Source-ready yet."""
import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path('/home/user');Q=Path('/var/tmp/gr_train_v03');Q.mkdir(exist_ok=True);O=Q/'renders';O.mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath='/var/tmp/gr_train_v02/cyberpunk_monorail_blockout_v02.blend')
scene=bpy.context.scene;M={m.name:m for m in bpy.data.materials}
s=(R/'scripts/blockout_cyberpunk_monorail_v02.py').read_text();exec(s[s.index('COL=None;ROOT=None;SOURCES={}'):s.index('# LOCOMOTIVE:')]);exec(s[s.index('def mat('):s.index("mat('armor',")])
for name in ['gr_m1_locomotive_blockout','gr_monorail_straight_12m_blockout','gr_monorail_straight_12m_pier_blockout','gr_monorail_signal_blockout','gr_relay_cabinet_blockout','gr_track_junction_box_blockout']:
 c=bpy.data.collections[name];SOURCES[name]={'collection':c,'root':next(o for o in c.objects if o.type=='EMPTY')}
COL=SOURCES['gr_m1_locomotive_blockout']['collection'];ROOT=SOURCES['gr_m1_locomotive_blockout']['root']
# Link ONLY for operator context/evaluation while editing; unlink before previews.
scene.collection.children.link(COL)
# Height change: upper hull +150mm, chassis/guideway interface stays fixed.
for ob in list(COL.objects):
 if ob.type!='MESH':continue
 mw=ob.matrix_world.copy();inv=mw.inverted()
 for v in ob.data.vertices:
  w=mw@v.co;w.z+=.15*max(0,min(1,(w.z-2.1)/1.0));v.co=inv@w
# Remove four short cosmetic covers per side, not load or guide rollers.
for ob in list(COL.objects):
 if any(ob.name.startswith(k) for k in ['cassette_outer_armor','sealed_drive_housing','drive_hub','reaction_link','working_identifier']):bpy.data.objects.remove(ob,do_unlink=True)
mat('fastener',(.24,.28,.29),.85,.3);mat('panel_dark',(.07,.11,.13),.65,.47);mat('warning',(.95,.47,.06),.2,.55);mat('display_green',(.12,.72,.45),.05,.35,1.3);mat('lettering',(.70,.77,.74),.1,.6)
# Mesh-shared hex fasteners are real geometry, not drawn dots.
boltmesh=None

def bolt(loc,axis=(0,1,0),radius=.055):
 global boltmesh
 if boltmesh is None:
  ob=cyl('hex_fastener_master',loc,1,.55,'fastener',axis,6);boltmesh=ob.data
 else:
  ob=bpy.data.objects.new('hex_fastener',boltmesh);COL.objects.link(ob);ob.parent=ROOT;ob.location=loc;ob.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 ob.scale=(radius,radius,radius);return ob

def side_panel_bolts(cx,y,z,l,h,side):
 for dx in [-l/2+.13,l/2-.13]:
  for dz in [-h/2+.12,h/2-.12]:bolt((cx+dx,y,z+dz),(0,side,0))
# TWO long integrated armoured skirts PER SIDE, 4 hidden drive cassettes retained.
for side in [-1,1]:
 for k,x in enumerate([-9.05,9.05]):
  profile=[(side*2.65,-.34),(side*2.98,-.14),(side*2.98,.91),(side*2.72,1.22)]
  taper('long_skirt_%s_%s'%(side,k),x-7.32,x+7.32,profile,profile,'armor',.055)
  box('skirt_top_fold',(x,side*2.99,1.02),(14.4,.14,.18),'armor_light',.025)
  box('skirt_bottom_fold',(x,side*3.00,-.09),(14.3,.10,.13),'black',.018)
  # Two broad inspection hatches read as one protected mechanical bank.
  for xx in [x-3.5,x+3.5]:
   box('bank_service_inset',(xx,side*3.015,.45),(5.9,.055,.63),'panel_dark',.04)
   rod('bank_diagonal_rib',(xx-2.60,side*3.08,.20),(xx,side*3.08,.73),.065,'armor_light');rod('bank_diagonal_rib',(xx,side*3.08,.73),(xx+2.60,side*3.08,.20),.065,'armor_light')
   cyl('bank_service_plug',(xx,side*3.14,.53),.22,.085,'steel',(0,side,0),12)
   side_panel_bolts(xx,side*3.075,.45,5.9,.63,side)
  for xx in [x-6.7,x,x+6.7]:
   box('skirt_lifting_lug',(xx,side*3.08,1.0),(.28,.13,.17),'steel',.025)
  text('skirt_bank_id','DRIVE BANK '+('A' if k==0 else 'B'),(x,side*3.065,.10),.15,'lettering',rot=(math.pi/2,0,0 if side==-1 else math.pi))
# Fasteners, removable hinges, access latches, lower body seam seals.
for side in [-1,1]:
 for i in range(7):
  x=(-8.3+i*2.78)*1.34;y=side*2.86
  side_panel_bolts(x,y,3.70,3.15,2.12,side)
  for z in [3.10,4.30]:box('service_hinge',(x-1.25,side*2.88,z),(.13,.11,.34),'steel',.025)
  box('recessed_handle_bed',(x+.9,side*2.89,3.74),(.20,.045,.44),'black',.02)
  rod('access_grab_handle',(x+.90,side*2.99,3.62),(x+.90,side*2.99,3.88),.025,'steel')
  text('access_panel_number','P-%02d'%(i+1),(x+.6,side*2.905,3.00),.13,'lettering',rot=(math.pi/2,0,0 if side==-1 else math.pi))
  box('upper_panel_gasket',(x,side*2.77,4.92),(3.24,.035,.045),'rubber',.005)
 for x in [-12.5,-7,0,7,12.5]:
  box('outer_cable_cleat',(x,side*2.96,2.46),(.16,.22,.24),'armor_light',.02)
 for x in [-12.8,-2.5,8.5]:
  cyl('coolant_valve',(x,side*2.99,2.47),.13,.14,'amber',(0,side,0),12)
  rod('coolant_branch',(x,side*2.85,2.45),(x,side*2.85,2.94),.06,'black')
# Nose vertical central armoured spine and service access. Preserve accepted facets.
# Nose slopes from X~20 at low level to X~18.9 high: fittings track that surface.
box('front_cooling_armoured_collar',(20.47,0,2.75),(.25,4.55,2.77),'armor_light',.07)
box('front_cooling_deep_shadow',(20.63,0,2.75),(.10,4.14,2.39),'black',.025)
for z in [1.71+i*.235 for i in range(10)]:
 box('front_heavy_grille_slat',(20.74,0,z),(.20,3.92,.095),'steel',.018)
for y in [-1.88,0,1.88]:box('grille_vertical_support',(20.86,y,2.77),(.085,.09,2.27),'armor',.012)
for y in [-2.12,2.12]:
 for z in [1.60,2.16,2.74,3.32,3.91]:bolt((20.69,y,z),(1,0,0),.065)
# Sloping nose service blade follows front mask rather than floating in front.
box('front_central_blade',(20.05,0,5.65),(.16,.72,2.60),'armor_light',.055,rot=(0,math.radians(-6.0),0))
box('front_blade_inset',(20.17,0,5.60),(.08,.44,1.97),'panel_dark',.025,rot=(0,math.radians(-6.0),0))
cyl('front_unit_badge',(20.34,0,5.15),.20,.06,'steel',(1,0,0),12)
for side in [-1,1]:
 cyl('headlamp_guard',(20.43,side*1.87,4.20),.30,.20,'armor_light',(1,0,0),16)
 cyl('headlamp_recess',(20.56,side*1.87,4.20),.23,.06,'black',(1,0,0),16)
 cyl('headlamp_glass',(20.61,side*1.87,4.20),.18,.03,'warm_light',(1,0,0),20)
 rod('headlamp_protection_rail',(20.67,side*1.64,4.2),(20.67,side*2.10,4.2),.025,'steel')
 for y in [side*1.50,side*2.10]:bolt((20.55,y,4.20),(1,0,0),.045)
 box('plow_wear_plate',(21.67,side*2.30,.30),(.14,1.35,.34),'steel',.025)
 for y in [side*1.9,side*2.35,side*2.8]:bolt((21.77,y,.32),(1,0,0),.065)
 rod('front_recovery_eye_stem',(20.9,side*1.2,1.28),(21.7,side*1.2,1.28),.095,'steel')
 # Cameras substitute for impossible forward sight through 30m machinery.
 box('nose_remote_camera_housing',(18.9,side*1.47,7.65),(.60,.36,.28),'black',.05)
 cyl('nose_remote_camera_lens',(19.23,side*1.47,7.65),.085,.05,'cyan_screen',(1,0,0),12)
# Roof covers now have frames/hinges and screened actual-blade fan rotors.
for x in [-7.8,-3.6,.6,4.8,9]:
 for dx in [-.85,.85]:
  xx=(x+dx)*1.34
  for j in range(7):
   ang=j*math.tau/7
   box('fan_rotor_blade',(xx+.32*math.cos(ang),.32*math.sin(ang),8.08),(.48,.14,.035),'panel_dark',.012,rot=(0,.1,ang+.35))
  cyl('fan_central_bearing',(xx,0,8.16),.115,.13,'armor_light')
 for side in [-1,1]:
  box('roof_vent_frame',(x*1.34,side*1.48,8.13),(4.30,.08,.12),'armor_light',.018)
  for xx in [x*1.34-1.9,x*1.34+1.9]:bolt((xx,side*1.4,8.24),(0,0,1),.045)
# Roof maintenance access, aerials, lightning grounding strip.
for x in [-11.8,0,11.8]:
 box('roof_service_hatch',(x,0,8.18),(1.0,1.0,.16),'armor_light',.035)
 for side in [-1,1]:rod('roof_hatch_handle',(x-.22,side*.28,8.32),(x+.22,side*.28,8.32),.025,'steel')
rod('cab_roof_low_aerial',(-17.4,.9,8.14),(-17.4,.9,8.65),.025,'black')
# Interior: raised operator bridge aligns eyes with existing high observation slit.
# Existing chair/console meshes are moved upward, not a separate external cabin.
for ob in list(COL.objects):
 if any(ob.name==k or ob.name.startswith(k+'.') for k in ['operator_console','display_surface','display','seat','seat_back','seat_pedestal']):ob.location.z+=1.74
box('raised_operator_bridge',(-15.40,0,4.99),(3.55,4.7,.20),'black',.035)
# Steps from the real side entrance to operator bridge: rises~0.177m.
for i in range(10):box('internal_bridge_step',(-18.88+i*.19,-.8,3.40+i*.177),(.22,1.20,.08),'steel',.012)
rod('bridge_stair_handrail',(-18.97,-1.48,4.35),(-17.10,-1.48,6.12),.035,'steel')
# Cab door open into walkway, entrance never capped by a fake black polygon.
box('open_entry_door',(-17.92,-3.05,4.46),(.12,1.14,2.23),'armor',.045,rot=(0,0,math.radians(-15)))
rod('door_grab',(-17.76,-3.48,4.25),(-17.76,-3.48,4.65),.025,'steel')
box('entry_sill_warning',(-17.73,-2.62,3.34),(1.45,.16,.035),'amber',.008)
# Cameras and system monitors on forward bulkhead for driving with rear cab.
for y in [-1.35,0,1.35]:
 box('forward_monitor_bezel',(-13.53,y,6.69),(.12,1.10,.69),'black',.035)
 box('forward_monitor_screen',(-13.61,y,6.69),(.025,.96,.56),'cyan_screen',.018)
 for dy in [-.32,0,.32]:box('monitor_telemetry',(-13.63,y+dy,6.51),(.01,.18,.025),'display_green',.004)
for side in [-1,1]:
 for i in range(6):
  box('console_switch',(-14.91+i*.085,side*1.38+.38,6.27),(.045,.07,.035),'amber' if i<2 else 'steel',.008)
 box('console_driver_throttle',(-15.1,side*1.38-.30,6.32),(.22,.055,.12),'black',.02)
 cyl('emergency_stop',(-15.25,side*1.38+.25,6.34),.055,.055,'red_light')
 rod('cab_access_grab_rail',(-18.25,side*2.34,4.5),(-18.25,side*2.34,5.25),.03,'steel')
 text('cab_identity','GR-M1  /  01',(-15.4,side*2.75,5.31),.26,'lettering',rot=(math.pi/2,0,0 if side==-1 else math.pi))
# Local gauges, bridge backrest wall equipment, nonslip stair grooves.
for y in [-1.5,1.5]:
 box('cab_relay_panel',(-19.32,y,4.62),(.14,.70,.85),'armor_light',.035)
 for z in [4.40,4.62,4.84]:cyl('cab_status_lamp',(-19.43,y,z),.035,.03,'display_green',(-1,0,0),12)
for i in range(10):
 for dx in [-.055,.025]:box('stair_nonslip_rib',(-18.88+i*.19+dx,-.8,3.445+i*.177),(.015,1.12,.012),'black',.003)
# Preview materials: gentle procedural roughness ONLY (not game VMT/textures).
for name in ['armor','armor_light','steel','panel_dark']:
 m=M[name];nt=m.node_tree;p=nt.nodes.get('Principled BSDF');noise=nt.nodes.new('ShaderNodeTexNoise');noise.inputs['Scale'].default_value=22;noise.inputs['Detail'].default_value=2
 ramp=nt.nodes.new('ShaderNodeMapRange');ramp.inputs['From Min'].default_value=0;ramp.inputs['From Max'].default_value=1;ramp.inputs['To Min'].default_value=.30;ramp.inputs['To Max'].default_value=.49;nt.links.new(noise.outputs['Fac'],ramp.inputs['Value']);nt.links.new(ramp.outputs['Result'],p.inputs['Roughness'])
# Evaluate independent local geometry while collection is in depsgraph.
bpy.context.view_layer.update()
exec(s[s.index('def evaluated_geometry('):s.index('bounds={}')]);bounds={}
for key,row in SOURCES.items():
 vs,fs=evaluated_geometry(row['collection']);bounds[key]={'mesh_objects':sum(o.type=='MESH' for o in row['collection'].objects),'polygons':len(fs),'bounds_min_m':[min(v[i] for v in vs) for i in range(3)],'bounds_max_m':[max(v[i] for v in vs) for i in range(3)]}
a,af=evaluated_geometry(COL);b,bf=evaluated_geometry(SOURCES['gr_monorail_straight_12m_blockout']['collection']);v=BVHTree.FromPolygons(a,af);hits=[]
for x in [-24,-12,0,12,24]:
 overlap=v.overlap(BVHTree.FromPolygons([w+Vector((x,0,0)) for w in b],bf))
 if overlap:hits.append({'beam_x_m':x,'surface_face_pairs':len(overlap)})
assert not hits, str(hits)
qa={'iteration':'V03_FIRST_DETAIL_PASS','v02_silhouette_user_approved':True,'upper_body_height_added_m':.15,'guideway_interface_unchanged':True,'lower_armor_sections_per_side':2,'lower_armor_choice':'assistant recommended two; user proceeded to detailing without explicit two-vs-four final vote','hidden_power_cassettes':4,'independent_prop_collections':list(SOURCES),'source_bounds':bounds,'surface_intersections_beam_5_positions':hits,'cab_entry_floor_top_m':3.32,'cab_operator_bridge_top_m':5.09,'cab_window_eye_alignment_refined':True,'source_compilation_ready':False,'collision_UV_LOD_material_baking_pending':True,'native_compiler_executed':False,'game_executed':False};(Q/'DETAIL_QA.json').write_text(json.dumps(qa,indent=2)+'\n')
scene.collection.children.unlink(COL)
# Cab glass now transmits light in Blender preview; Source material will be separate.
p=M['glass'].node_tree.nodes.get('Principled BSDF');p.inputs['Transmission Weight'].default_value=.8;p.inputs['Roughness'].default_value=.13
# Soft local cab lights; avoid noisy unlit interior.
for pos in [(-15.4,0,15.45),(-18,0,14.4)]:
 l=bpy.data.lights.new('V03 cabin light','AREA');l.energy=180;l.size=1.5;ob=bpy.data.objects.new(l.name,l);scene.collection.objects.link(ob);ob.location=pos
cam=scene.camera;scene.cycles.samples=32;scene.cycles.use_denoising=False;scene.render.resolution_x=1200;scene.render.resolution_y=760
exec(s[s.index('def render('):s.index("render('01_locomotive_assembly'")])
render('01_v03_assembly',(0,0,10.8),(48,-45,16),58)
render('02_nose_detail',(18.8,0,12.0),(25,-19,5),15)
render('03_two_armor_banks',(0,0,9.0),(2,-45,3),40)
render('04_cab_bridge',(-14.8,0,14.4),(-3.0,-1.25,.35),5,True)
render('05_side_profile',(0,0,11),(0,-65,1),53)
render('06_roof_and_services',(2,0,14.5),(10,-21,18),29)
# Native source scene retains separate collections and preview instances.
cam.data.type='ORTHO';cam.data.ortho_scale=58;t=Vector((0,0,10.8));cam.location=t+Vector((48,-45,16));cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler()
bpy.ops.wm.save_as_mainfile(filepath=str(Q/'cyberpunk_monorail_detail_v03.blend'),compress=True);print('V03_DETAIL_PASS_DONE',flush=True)
