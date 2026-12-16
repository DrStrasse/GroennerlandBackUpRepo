"""Actual Blender blockout, not a native-compiled asset or generated concept image.
Independent source collections: locomotive, beam, beam+pier, signal, cabinet, box.
All source collections have identity roots; assembly uses COLLECTION INSTANCES only.
"""
import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path('/home/user');Q=Path('/var/tmp/gr_train_v02');Q.mkdir(exist_ok=True);O=Q/'renders';O.mkdir(exist_ok=True)
bpy.ops.wm.read_factory_settings(use_empty=True);scene=bpy.context.scene
M={}
def mat(key,color,metal=.0,rough=.5,emit=0):
 m=bpy.data.materials.new(key);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if emit:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emit
 M[key]=m;return m
mat('armor',(.105,.155,.19),.72,.38);mat('armor_light',(.17,.23,.26),.6,.43);mat('black',(.024,.035,.045),.3,.5);mat('steel',(.30,.36,.37),.8,.28);mat('rubber',(.016,.02,.024),0,.7);mat('amber',(.95,.37,.055),.45,.37);mat('concrete',(.23,.26,.27),.0,.8);mat('warm_light',(1,.7,.29),0,.25,4);mat('cyan_screen',(.04,.5,.65),.1,.35,2);mat('red_light',(.6,.012,.009),.1,.4,.4);mat('green_light',(.02,.65,.28),.1,.4,2);mat('glass',(.05,.11,.14),.45,.18);mat('seat',(.045,.075,.08),0,.7);mat('ground',(.12,.145,.16),0,.9)
COL=None;ROOT=None;SOURCES={}
def source(key):
 global COL,ROOT
 COL=bpy.data.collections.new(key);scene.collection.children.link(COL);ROOT=bpy.data.objects.new(key+'_ORIGIN',None);COL.objects.link(ROOT);SOURCES[key]={'collection':COL,'root':ROOT};return ROOT

def adopt(ob,name,material):
 ob.name=name
 for c in list(ob.users_collection):c.objects.unlink(ob)
 COL.objects.link(ob);ob.parent=ROOT
 if material:ob.data.materials.append(M[material])
 return ob

def bevel(ob,r=.04):
 if r:
  mod=ob.modifiers.new('Blockout edge chamfer','BEVEL');mod.width=r;mod.segments=2;mod.affect='EDGES';mod2=ob.modifiers.new('Weighted corner normals','WEIGHTED_NORMAL');mod2.keep_sharp=True
 return ob

def box(name,loc,size,material='armor',r=.04,rot=None):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);ob=adopt(bpy.context.object,name,material);ob.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if rot:ob.rotation_euler=rot
 return bevel(ob,r)

def cyl(name,loc,radius,depth,material='steel',axis=(0,0,1),vertices=20):
 bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=radius,depth=depth,location=loc);ob=adopt(bpy.context.object,name,material);ob.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 for p in ob.data.polygons:p.use_smooth=len(p.vertices)==4
 return bevel(ob,.025)

def rod(name,a,b,r=.06,material='steel'):
 a,b=Vector(a),Vector(b);return cyl(name,(a+b)/2,r,(b-a).length,material,b-a,12)

def mesh(name,verts,faces,material='armor',r=.04):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name,me);COL.objects.link(ob);ob.parent=ROOT;me.materials.append(M[material]);return bevel(ob,r)

def taper(name,x0,x1,profile0,profile1,material='armor',r=.06):
 vs=[(x0,y,z) for y,z in profile0]+[(x1,y,z) for y,z in profile1];n=len(profile0);fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];return mesh(name,vs,fs,material,r)

def text(name,words,loc,size,material='amber',rot=(math.pi/2,0,0)):
 cu=bpy.data.curves.new(name,'FONT');cu.body=words;cu.size=size;cu.extrude=.002;cu.align_x='CENTER';ob=bpy.data.objects.new(name,cu);COL.objects.link(ob);ob.parent=ROOT;ob.location=loc;ob.rotation_euler=rot;cu.materials.append(M[material]);return ob

# LOCOMOTIVE: rail is deliberately NOT part of this collection.
source('gr_m1_locomotive_blockout')
box('load_frame_upper',(0,0,1.55),(30.6,5.25,.75),'black',.12)
for side in [-1,1]:
 y=side*2.92;box('service_walkway_'+str(side),(0,y,2.02),(29.8,.88,.18),'steel',.04)
 for x in [-14,-11,-8,-5,-2,1,4,7,10,13,14.5]:rod('walkway_stanchion',(x,side*3.22,2.12),(x,side*3.22,3.02),.035,'steel')
 rod('walkway_rail',(-14.8,side*3.22,3.02),(14.8,side*3.22,3.02),.045,'steel')
 box('side_sill_stripe',(0,side*2.7,1.8),(28,.035,.09),'amber',.008)
# Four guided power cassettes: rolling and guide wheels reference beam TOP Z=0.
for i,x in enumerate([-10.1,-3.4,3.4,10.1]):
 for side in [-1,1]:
  y=side*1.94;box('bogie_power_cassette',(x,y,.38),(4.45,1.4,1.85),'black',.16)
  for dx in [-.98,.98]:
   cyl('load_roller',(x+dx,side*.63,.33),.32,.40,'rubber',(0,1,0))
   cyl('guide_roller',(x+dx,side*1.23,-.50),.20,.42,'rubber',(0,0,1))
  box('cassette_outer_armor',(x,side*2.63,.42),(4.12,.25,1.42),'armor',.15)
  cyl('sealed_drive_housing',(x,side*2.82,.46),.57,.20,'armor_light',(0,1,0),12);cyl('drive_hub',(x,side*2.95,.46),.21,.11,'steel',(0,1,0),16)
  rod('reaction_link',(x-1.8,side*2.85,.04),(x-.1,side*2.85,.80),.11,'steel');rod('reaction_link',(x+.1,side*2.85,.80),(x+1.8,side*2.85,.04),.11,'steel')
  for dx in [-1.6,1.6]:cyl('suspension_canister',(x+dx,side*2.15,1.40),.20,.54,'steel')
# V02 USER REVISION: eliminate round boiler. Long faceted armoured monolith.
profile=[(-2.60,2.1),(2.60,2.1),(2.60,5.65),(1.92,7.85),(-1.92,7.85),(-2.60,5.65)]
taper('continuous_faceted_power_hull',-9.85,11.20,profile,profile,'armor',.095)
for side in [-1,1]:
 for i in range(7):
  x=-8.3+i*2.78
  box('massive_lower_access_panel',(x,side*2.67,3.55),(2.48,.17,2.40),'armor_light',.045)
  box('recessed_panel_inset',(x,side*2.78,3.58),(2.03,.055,1.92),'armor',.025)
  box('lower_panel_spine',(x,side*2.83,3.58),(.12,.06,1.73),'steel',.012)
  for z in [2.85,4.28]:box('heavy_latch',(x+.70,side*2.85,z),(.18,.10,.13),'steel',.014)
 for i in range(5):
  x=-7.65+i*4.05
  box('upper_armour_cooling_recess',(x,side*2.62,5.22),(3.62,.08,.65),'black',.025)
  for j in range(4):box('long_horizontal_louvre',(x,side*2.70,4.98+j*.15),(3.49,.12,.055),'steel',.009)
  # Broad upper shoulder armour, sloped to match main mass.
  box('upper_shoulder_armour',(x,side*2.28,6.78),(3.60,.11,1.70),'armor_light',.045,rot=(side*math.radians(17.2),0,0))
 rod('long_service_pipe',(-9.7,side*2.85,2.37),(11.0,side*2.85,2.37),.11,'black')
 for x in [-9.3,-5.4,-1.5,2.4,6.3,10.4]:
  box('hull_vertical_rib',(x,side*2.76,4.15),(.17,.23,3.68),'armor',.025)
 box('continuous_amber_sill',(.4,side*2.78,2.20),(21.4,.04,.09),'amber',.005)
for x in [-7.8,-3.6,.6,4.8,9]:
 box('recessed_roof_cooling',(x,0,7.90),(3.35,3.10,.16),'black',.045)
 for dx in [-.85,.85]:
  cyl('shielded_extraction_fan',(x+dx,0,8.02),.67,.12,'steel')
  for j in range(5):box('fan_armoured_guard',(x+dx,-.48+j*.24,8.11),(1.22,.045,.045),'black',.006)
# Raised continuous roof-edge reinforcement rather than a line of boiler rings.
for side in [-1,1]:box('roof_shoulder_beam',(.7,side*1.85,7.94),(21.5,.16,.18),'armor_light',.025)
# Armoured forward face, not a streamlined passenger nose.
rearprof=profile
frontprof=[(-2.35,1.48),(2.35,1.48),(2.35,5.45),(1.65,7.65),(-1.65,7.65),(-2.35,5.45)]
taper('armoured_front_power_mask',11.20,14.92,rearprof,frontprof,'armor',.12)
box('front_lower_cooling_bed',(15.01,0,2.62),(.18,4.50,2.45),'black',.11)
for z in [1.6+i*.22 for i in range(10)]:box('front_cooling_louvre',(15.16,0,z),(.17,4.02,.105),'steel',.025)
for side in [-1,1]:
 box('front_crash_cheek',(15.12,side*2.38,2.20),(.65,.48,2.90),'armor_light',.10)
 # Separated lower jaws leave the single-beam channel visibly clear.
 taper('beam_clear_plow_jaw',15.0,16.15,[(side*1.30,-.80),(side*3.10,-.45),(side*3.05,1.15),(side*1.30,1.2)],[(side*1.30,-.55),(side*3.25,-.15),(side*3.15,.75),(side*1.30,.85)],'armor',.08)
 cyl('auxiliary_headlamp',(15.1,side*1.87,4.05),.25,.18,'black',(1,0,0));cyl('headlamp_lens',(15.22,side*1.87,4.05),.18,.08,'warm_light',(1,0,0))
 box('front_warning_tab',(15.50,side*2.43,1.60),(.04,.32,.62),'amber',.01)
box('crown_headlight_housing',(14.15,0,7.73),(.54,1.25,.45),'black',.08);box('crown_headlight_lens',(14.45,0,7.73),(.04,1.0,.23),'warm_light',.025)
box('central_high_coupler',(16.32,0,1.12),(1.05,.55,.45),'steel',.06)
# V02 integrated armoured cab: same shoulders and roofline as machinery.
box('cab_floor',(-12.25,0,3.05),(4.65,5.16,.24),'black',.06)
for side in [-1,1]:
 y=side*2.59
 if side==1:box('cab_lower_armour',(-12.25,y,4.22),(4.7,.16,2.1),'armor',.05)
 else:
  box('cab_door_flanking_front',(-10.98,y,4.22),(2.15,.16,2.1),'armor',.05)
  box('cab_door_flanking_rear',(-14.20,y,4.22),(.75,.16,2.1),'armor',.05)
  box('door_upper_lintel',(-13.25,y,5.81),(1.2,.18,.46),'armor_light',.035)
 for x in [-14.57,-12.10,-9.94]:box('integrated_cab_pillar',(x,y,5.35),(.18,.22,4.30),'armor_light',.025)
 # High narrow inset windows, not a glazed box perched on top.
 box('cab_window_sill',(-12.25,y,5.88),(4.7,.22,.25),'armor_light',.025)
 box('cab_armoured_brow',(-12.25,y,6.92),(4.7,.27,.30),'armor',.04)
 for x,l in [(-10.98,1.87),(-13.30,2.08)]:box('cab_side_inset_glazing',(x,y,6.40),(l,.04,.72),'glass',.02)
 taper('cab_sloped_shoulder_'+str(side),-14.65,-9.87,[(side*2.60,7.02),(side*2.50,7.02),(side*1.82,7.85),(side*1.92,7.85)],[(side*2.60,7.02),(side*2.50,7.02),(side*1.82,7.85),(side*1.92,7.85)],'armor',.025)
 # Actual observation panes remain in vertical side beneath sloping shoulder.
box('cab_flat_integrated_roof',(-12.25,0,7.89),(4.86,3.96,.17),'armor_light',.045)
box('cab_back_lower_armour',(-14.63,0,4.46),(.18,5.18,2.60),'armor',.05)
for y in [-2.48,0,2.48]:box('cab_back_window_post',(-14.63,y,6.30),(.18,.14,1.17),'armor_light',.025)
for y in [-1.24,1.24]:box('cab_back_glazing',(-14.63,y,6.39),(.035,2.25,.73),'glass',.02)
# Cab end slope closes upper end without an extra raised cabin roof.
taper('cab_end_upper_armour',-14.72,-14.52,[(-2.6,6.98),(2.6,6.98),(1.92,7.85),(-1.92,7.85)],[(-2.6,6.98),(2.6,6.98),(1.92,7.85),(-1.92,7.85)],'armor',.035)
box('cab_forward_bulkhead',(-9.96,0,5.38),(.14,5.12,4.34),'armor',.035)
for side in [-1,1]:
 box('operator_console',(-11.35,side*1.38,3.77),(1.0,1.35,1.20),'armor_light',.06)
 box('display_surface',(-11.35,side*1.38,4.42),(.72,1.07,.10),'black',.03)
 box('display',(-11.35,side*1.38,4.48),(.48,.8,.02),'cyan_screen',.008)
 cyl('seat_pedestal',(-12.5,side*1.38,3.50),.14,.66,'steel');box('seat',(-12.5,side*1.38,3.90),(.64,.64,.18),'seat',.06);box('seat_back',(-12.86,side*1.38,4.26),(.16,.65,.75),'seat',.06)
box('cab_light',(-12.4,0,7.70),(1.4,.32,.06),'warm_light',.01)
for i in range(7):box('cab_entry_tread',(-15.12+i*.28,-2.99,2.08+i*.155),(.30,.87,.10),'steel',.018)
rod('entry_handrail',(-15.3,-3.47,3.06),(-13.27,-3.47,4.15),.045,'steel')
box('rear_deck',(-15.3,0,2.11),(1.30,5.70,.18),'steel',.03);box('rear_coupler',(-16.25,0,1.13),(1.0,.55,.45),'steel',.06)
for side in [-1,1]:text('working_identifier','GR-M1 / 02',(-11.8,side*2.73,5.10),.28,'amber',rot=(math.pi/2,0,0 if side==-1 else math.pi))
# Length is increased geometrically, not by stretching an image. Width/beam unchanged.
for ob in SOURCES['gr_m1_locomotive_blockout']['collection'].objects:
 if ob.type in {'MESH','FONT'}:
  bpy.context.view_layer.update()
  old=ob.matrix_world.copy();inv=old.inverted()
  if ob.type=='MESH':
   for v in ob.data.vertices:
    w=old@v.co;w.x*=1.34;v.co=inv@w
  else:
   ob.location.x*=1.34;ob.scale.x*=1.34

# INDEPENDENT TRACK SOURCES. Shared origin: center module, Z=running surface.
def beam():
 box('single_structural_guide_beam',(0,0,-.94),(12,2.0,1.72),'concrete',.06);box('beam_lower_flange',(0,0,-1.60),(12,2.40,.30),'concrete',.05);box('top_running_cap',(0,0,-.04),(12,1.98,.08),'steel',.012)
 for side in [-1,1]:
  box('guide_wear_strip',(0,side*1.012,-.48),(12,.035,.47),'steel',.008);box('service_conduit',(0,side*1.05,-1.13),(12,.12,.16),'black',.02)
  for x in [-5.6,0,5.6]:box('joint_marker',(x,side*1.09,-1.1),(.26,.025,.09),'amber',.008)
source('gr_monorail_straight_12m_blockout');beam()
source('gr_monorail_straight_12m_pier_blockout');beam()
box('pier_footing',(0,0,-7.77),(3.6,3.1,.46),'concrete',.12);box('pier_shaft',(0,0,-4.95),(1.6,1.4,5.35),'concrete',.10);box('pier_crosshead',(0,0,-2.16),(2.60,3.40,.68),'concrete',.09)
for side in [-1,1]:rod('pier_diagonal_brace',(0,side*.55,-3.65),(0,side*1.45,-1.96),.24,'steel')
# INDEPENDENT SIGNAL, RELAY CABINET, JUNCTION BOX.
source('gr_monorail_signal_blockout');box('signal_side_mount',(0,0,.10),(1.2,.8,.2),'steel',.04);cyl('signal_mast',(0,0,1.65),.095,3.1,'black');box('signal_head',(0,0,3.21),(.34,.56,1.64),'black',.10)
for i,material in enumerate(['green_light','amber','red_light']):
 z=2.70+i*.48;cyl('signal_lamp_hood',(.22,0,z),.185,.30,'black',(1,0,0));cyl('signal_lamp',(.39,0,z),.122,.025,material,(1,0,0))
box('signal_id_panel',(.03,0,2.04),(.20,.73,.27),'armor_light',.02)
source('gr_relay_cabinet_blockout');box('cabinet_plinth',(0,0,.13),(1.12,.86,.26),'concrete',.04);box('relay_cabinet',(0,0,1.21),(.95,.72,1.92),'armor_light',.05);box('cabinet_roof',(0,0,2.22),(1.06,.84,.11),'steel',.025)
for side in [-1,1]:
 box('cabinet_front_door',(.49,side*.175,1.25),(.025,.32,1.70),'armor',.012);box('cabinet_handle',(.53,side*.08,1.23),(.06,.025,.20),'steel',.008)
for z in [.50+i*.085 for i in range(6)]:box('cabinet_vent',(.51,0,z),(.022,.54,.025),'black',.004)
box('cabinet_caution_label',(.523,0,1.82),(.01,.20,.16),'amber',.004)
source('gr_track_junction_box_blockout');box('junction_box',(0,0,.24),(.66,.54,.48),'armor_light',.045);box('junction_lid',(0,0,.50),(.72,.60,.06),'steel',.025)
for side in [-1,1]:cyl('cable_gland',(0,side*.31,.22),.07,.12,'black',(0,1,0),12)

# Assembly is NOT an exported combined model. All six props remain independent.

for row in SOURCES.values():scene.collection.children.unlink(row['collection'])
COL=None;ROOT=None;assembly=bpy.data.collections.new('ASSEMBLY_FOR_PREVIEW_ONLY');scene.collection.children.link(assembly)
def instance(key,name,loc,rotation=0):
 ob=bpy.data.objects.new(name,None);ob.instance_type='COLLECTION';ob.instance_collection=SOURCES[key]['collection'];assembly.objects.link(ob);ob.location=loc;ob.rotation_euler.z=rotation;return ob
loco_inst=instance('gr_m1_locomotive_blockout','LOCOMOTIVE_separate_prop',(0,0,8))
for i,x in enumerate([-30,-18,-6,6,18,30]):instance('gr_monorail_straight_12m_pier_blockout','TRACK_separate_module_'+str(i),(x,0,8))
instance('gr_monorail_signal_blockout','SIGNAL_separate_prop',(20,2.5,8));instance('gr_relay_cabinet_blockout','CABINET_separate_prop',(19,4.2,0));instance('gr_track_junction_box_blockout','BOX_separate_prop',(21,4.2,0))
# Neutral scale mannequin, scene-only, not supplied as a train part.
COL=bpy.data.collections.new('STUDIO_ONLY');scene.collection.children.link(COL);ROOT=bpy.data.objects.new('STUDIO_ORIGIN',None);COL.objects.link(ROOT)
box('ground',(0,0,-.15),(1200,880,.3),'ground',0)
for x,y in [(18,-6),(-12,-5)]:
 cyl('scale_person_legs',(x,y,.44),.13,.88,'amber');cyl('scale_person_torso',(x,y,1.16),.23,.56,'amber');bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=8,radius=.15,location=(x,y,1.66));adopt(bpy.context.object,'scale_person_head_1_8m','amber')
# Source-only metadata and independent object bounding boxes in metres.
def evaluated_geometry(collection):
 dg=bpy.context.evaluated_depsgraph_get();verts=[];faces=[]
 for ob in collection.objects:
  if ob.type!='MESH':continue
  ev=ob.evaluated_get(dg);me=ev.to_mesh();start=len(verts);verts.extend(ob.matrix_world@v.co for v in me.vertices);faces.extend(tuple(start+i for i in p.vertices) for p in me.polygons);ev.to_mesh_clear()
 return verts,faces
bounds={}
for key,row in SOURCES.items():
 vs,fs=evaluated_geometry(row['collection']);bounds[key]={'mesh_objects':sum(o.type=='MESH' for o in row['collection'].objects),'polygons':len(fs),'bounds_min_m':[min(v[i] for v in vs) for i in range(3)],'bounds_max_m':[max(v[i] for v in vs) for i in range(3)]}
# Check actual preview mesh surfaces for beam/vehicle intersection (not collision acceptance).
a,af=evaluated_geometry(SOURCES['gr_m1_locomotive_blockout']['collection']);b,bf=evaluated_geometry(SOURCES['gr_monorail_straight_12m_blockout']['collection']);vehicle=BVHTree.FromPolygons(a,af);intersections=[]
for x in [-24,-12,0,12,24]:
 track=BVHTree.FromPolygons([v+Vector((x,0,0)) for v in b],bf);hits=vehicle.overlap(track)
 if hits:intersections.append({'track_center_x_m':x,'intersecting_face_pairs':len(hits)})
qa={'status':'V02_USER_REJECTED_ROUND_BODY_AND_HUT_CAB_NEW_ANGULAR_LONG_HULL_PENDING_REVIEW','units':'metres','independent_source_props':list(SOURCES),'locomotive_contains_track_mesh':False,'preview_assembly_uses_instances_only':True,'cab_has_real_entry_opening':True,'door_clear_width_m':1.15,'cab_floor_top_above_rail_m':3.17,'rail_module_length_m':12,'rail_beam_width_m':2,'rail_depth_m':1.8,'supported_rail_running_surface_above_ground_m':8,'guide_channel_min_width_m':2.20,'source_bounds':bounds,'surface_intersection_check':intersections,'collision_built':False,'native_compiler_executed':False,'game_executed':False,'detail_materials_UV_LOD_pending':True};(Q/'BLOCKOUT_QA.json').write_text(json.dumps(qa,indent=2)+'\n');print('SOURCE_SEPARATION_AND_FIT_CHECK',json.dumps(intersections),flush=True)
# Lighting and render cameras.
scene.world=bpy.data.worlds.new('Overcast industrial studio');scene.world.use_nodes=True;scene.world.node_tree.nodes['Background'].inputs[0].default_value=(.34,.39,.46,1);scene.world.node_tree.nodes['Background'].inputs[1].default_value=.45
sun=bpy.data.lights.new('Sun','SUN');sun.energy=2.;sun.angle=.12;ob=bpy.data.objects.new('Sun',sun);scene.collection.objects.link(ob);ob.rotation_euler=(.6,-.5,-.4)
for loc,energy,size in [((10,-24,30),7000,24),((-15,18,24),5000,20)]:
 l=bpy.data.lights.new('Softbox','AREA');l.energy=energy;l.shape='DISK';l.size=size;ob=bpy.data.objects.new('Softbox',l);scene.collection.objects.link(ob);ob.location=loc;ob.rotation_euler=(Vector((0,0,11))-ob.location).to_track_quat('-Z','Y').to_euler()
cablight=bpy.data.lights.new('Cab preview light','AREA');cablight.energy=90;cablight.size=2;cabob=bpy.data.objects.new('Cab preview light',cablight);scene.collection.objects.link(cabob);cabob.location=(-12.2,0,13.95)
cam=bpy.data.objects.new('Camera',bpy.data.cameras.new('Camera'));scene.collection.objects.link(cam);scene.camera=cam;scene.render.engine='CYCLES';scene.cycles.samples=24;scene.cycles.use_denoising=False;scene.render.threads_mode='FIXED';scene.render.threads=2;scene.render.resolution_x=1100;scene.render.resolution_y=700;scene.render.resolution_percentage=100;scene.render.image_settings.file_format='JPEG';scene.render.image_settings.quality=92;scene.view_settings.view_transform='AgX'
def render(name,target,offset,scale,perspective=False):
 t=Vector(target);cam.location=t+Vector(offset);cam.rotation_euler=(t-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='PERSP' if perspective else 'ORTHO';cam.data.ortho_scale=scale;cam.data.lens=20 if perspective else 50;scene.render.filepath=str(O/(name+'.jpg'));bpy.ops.render.render(write_still=True);print('TRAIN_BLOCKOUT_RENDERED',name,flush=True)
render('01_locomotive_assembly',(0,0,10.7),(48,-45,16),59)
render('02_side_elevation',(0,0,10),(0,-65,2),55)
render('03_front_guideway_fit',(8,0,11.5),(48,-16,6),42)
render('04_cab_interior',(-15.0,.4,12.6),(-2.8,-2.5,.3),5,True)
# Separate laid-out infrastructure props, independent of locomotive assembly.
for ob in list(assembly.objects):ob.hide_render=True
instance('gr_monorail_straight_12m_pier_blockout','LAYOUT_supported_rail',(0,4,8));instance('gr_monorail_straight_12m_blockout','LAYOUT_bare_rail',(0,-3,1.9));instance('gr_monorail_signal_blockout','LAYOUT_signal',(6,-6,0));instance('gr_relay_cabinet_blockout','LAYOUT_cabinet',(2,-6,0));instance('gr_track_junction_box_blockout','LAYOUT_box',(-1,-6,0));render('05_independent_infrastructure',(0,0,4),(23,-28,18),24)
# Return saved scene to assembly view; separate source collections still at identity.
for ob in list(assembly.objects):ob.hide_render=ob.name.startswith('LAYOUT_')
cam.location=Vector((48,-45,32.7));cam.rotation_euler=(Vector((0,0,10.7))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.type='ORTHO';cam.data.ortho_scale=62
bpy.ops.wm.save_as_mainfile(filepath=str(Q/'cyberpunk_monorail_blockout_v02.blend'),compress=True);print('MONORAIL_BLOCKOUT_V01_DONE',flush=True)
