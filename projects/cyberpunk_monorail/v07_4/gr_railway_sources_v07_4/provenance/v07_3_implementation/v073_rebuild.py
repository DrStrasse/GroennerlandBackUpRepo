import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
Q=Path('/var/tmp/gr_rail_v07_3');R=Q/'release'
bpy.ops.wm.open_mainfile(filepath=str(R/'native_scene/railway_compile_optimized_v07_2.blend'))
S=bpy.context.scene
M={m.name:m for m in bpy.data.materials}
COL=None;ROOT=None;contacts=[];changes=[]
def adopt(o,name,mat):
 o.name=name
 for c in list(o.users_collection):c.objects.unlink(o)
 COL.objects.link(o);o.parent=ROOT
 if mat:o.data.materials.append(M[mat])
 return o
def chamfer(o,w):
 if w:
  m=o.modifiers.new('Small manufactured edge','BEVEL');m.width=w;m.segments=1
  n=o.modifiers.new('Corner normals','WEIGHTED_NORMAL');n.keep_sharp=True
 return o
def box(name,p,size,mat='cab_graphite',rot=None,w=.004):
 vs=[(x*size[0]/2,y*size[1]/2,z*size[2]/2) for x,y,z in [(-1,-1,-1),(1,-1,-1),(1,1,-1),(-1,1,-1),(-1,-1,1),(1,-1,1),(1,1,1),(-1,1,1)]]
 o=mesh(name,vs,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],mat);o.location=p
 if rot is not None:o.rotation_euler=rot.to_euler() if hasattr(rot,'to_euler') else rot
 return chamfer(o,w)
def cylinder(name,p,r,h,mat='steel',axis=(0,0,1),n=12,w=.001):
 vs=[(r*math.cos(j*2*math.pi/n),r*math.sin(j*2*math.pi/n),z) for z in [-h/2,h/2] for j in range(n)]
 fs=[tuple(reversed(range(n))),tuple(range(n,2*n))]+[(j,(j+1)%n,(j+1)%n+n,j+n) for j in range(n)]
 o=mesh(name,vs,fs,mat);o.location=p;o.rotation_euler=Vector(axis).to_track_quat('Z','Y').to_euler()
 for f in o.data.polygons:f.use_smooth=len(f.vertices)==4
 return chamfer(o,w)
def rod(name,a,b,r,mat='steel'):
 a,b=Vector(a),Vector(b);return cylinder(name,(a+b)/2,r,(b-a).length,mat,b-a,w=.0008)
def mesh(name,vs,fs,mat):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);COL.objects.link(o);o.parent=ROOT;me.materials.append(M[mat]);return o
def contact(child,parent,depth=.001,note='mounted surface overlap, metres'):
 contacts.append(dict(collection=COL.name,child=child.name,parent=parent.name,designed_overlap_m=depth,note=note))
remove_prefix=('station_sloped_control_deck','keyboard_recess','keycap','traction_quadrant','traction_gate','traction_lever','traction_grip','lever_detent','switch_cluster','toggle_base','toggle_switch','stop_button','backup_gauge','main_display_support','pedal_pivot','driver_foot_pedal','pedal_grip','front_unit_badge')
for key in ['gr_m1_locomotive_blockout','FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW']:
 COL=bpy.data.collections[key];ROOT=next(o for o in COL.objects if o.type=='EMPTY')
 if COL.name not in S.collection.children:S.collection.children.link(COL)
 removed=[]
 for o in list(COL.objects):
  if o.type=='FONT' or o.name.startswith(remove_prefix):
   removed.append(dict(name=o.name,text=o.data.body if o.type=='FONT' else None));bpy.data.objects.remove(o,do_unlink=True)
 changes.append(dict(collection=key,removed=removed))
 # Extend worktop by 120mm towards operators, preserving knee space/support structure.
 desk=next(o for o in COL.objects if o.name.startswith('bridge_console_top'))
 if desk.data.users>1:desk.data=desk.data.copy()
 for v in desk.data.vertices:
  if v.co.x<0:v.co.x-=.14
 desk.data.update()
 for idx,y in enumerate([-1.24,1.24]):
  tag=f'v073_s{idx}_';outer=-1 if idx==0 else 1
  C=Vector((-15.83,y,6.17));A=Matrix.Rotation(math.radians(-12),3,'Y');N=A@Vector((0,0,1))
  def p(u,v,h=0):return C+A@Vector((u,v,h))
  def pb(n,u,v,h,size,mat='cab_graphite',w=.003):return box(tag+n,p(u,v,h),size,mat,A,w)
  def pc(n,u,v,h,r,d,mat='steel',verts=12):return cylinder(tag+n,p(u,v,h),r,d,mat,N,verts)
  # Closed solid wedge: horizontal underside physically intersects worktop, inclined upper deck.
  uv=[(-.32,-.84),(.32,-.84),(.32,.84),(-.32,.84)]
  verts=[(p(u,v,-.025).x,p(u,v,-.025).y,6.035) for u,v in uv]+[tuple(p(u,v,-.025)) for u,v in uv]
  wedge=mesh(tag+'bolted_console_wedge',verts,[(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],'cab_graphite');chamfer(wedge,.006)
  deck=pb('inclined_control_deck',0,0,-.011,(.64,1.68,.030),'cab_frame',.007);contact(deck,wedge,.001)
  for u in [-.287,.287]:
   for v in [-.795,.795]:
    screw=pc('panel_countersunk_fixing',u,v,.006,.011,.008,verts=6);contact(screw,deck,.002)
  # Recessed keyboard cartridge with keys seated into black sockets; every key shares deck rotation.
  cartridge=pb('keyboard_cartridge',-.09,0,.015,(.265,.61,.025),'black',.006);contact(cartridge,deck,.002)
  plate=pb('keyboard_keybed',-.09,0,.029,(.235,.565,.010),'cab_graphite',.002);contact(plate,cartridge,.003)
  for row in range(4):
   for col in range(10):
    u=-.179+row*.058;v=-.2475+col*.055
    cap=pb('seated_keycap',u,v,.037,(.043,.043,.014),'control_ivory',.0017);contact(cap,plate,.004)
  for v in [-.281,.281]:
   screw=pc('keyboard_cartridge_screw',-.09,v,.03,.007,.007,verts=6);contact(screw,cartridge,.001)
  # Recessed toggle carrier, insulating washers, hex nuts, hinge balls, stems and sleeves.
  vv=-outer*.60
  bank=pb('toggle_carrier',-.025,vv,.019,(.475,.24,.036),'black',.004);contact(bank,deck,.002)
  for u in [-.225,.175]:
   for dv in [-.09,.09]:
    bolt=pc('toggle_carrier_fixing',u,vv+dv,.037,.009,.007,verts=6);contact(bolt,bank,.003)
  for j in range(4):
   u=-.18+j*.10
   washer=pc('toggle_insulator',u,vv,.041,.025,.012,'rubber_boot');contact(washer,bank,.002)
   nut=pc('toggle_hex_locknut',u,vv,.050,.019,.012,'steel',6);contact(nut,washer,.003)
   boot=pc('toggle_pivot_boot',u,vv,.060,.013,.014,'rubber_boot');contact(boot,nut,.003)
   a=p(u,vv,.061);b=p(u+(.015 if j%2 else -.015),vv,.103)
   stem=rod(tag+'toggle_hinged_stem',a,b,.006);contact(stem,boot,.006)
   grip=rod(tag+'toggle_sleeve',a.lerp(b,.62),b,.009,'control_ivory');contact(grip,stem,.016)
  # Mushroom emergency stop, supported by the deck, not a separate floating disc.
  ev=-outer*.36
  eb=pc('stop_socket',.18,ev,.016,.061,.027,'black');contact(eb,deck,.003)
  ring=pc('stop_yellow_collar',.18,ev,.035,.052,.017,'amber');contact(ring,eb,.003)
  stem=pc('stop_button_shank',.18,ev,.052,.023,.022,'steel');contact(stem,ring,.003)
  cap=pc('stop_mushroom',.18,ev,.072,.046,.027,'control_red');contact(cap,stem,.004)
  # Quadrant mechanically seated on same inclined deck, with collar and lever pivot.
  tv=outer*.60
  housing=pb('traction_quadrant_housing',-.005,tv,.056,(.47,.24,.108),'cab_graphite',.009);contact(housing,deck,.002)
  gate=pb('traction_gate_insert',-.005,tv,.110,(.325,.065,.014),'rubber_boot',.004);contact(gate,housing,.006)
  pivot=pc('traction_pivot_gland',-.03,tv,.121,.039,.023,'steel');contact(pivot,gate,.007)
  boot=pc('traction_flexible_boot',-.03,tv,.139,.031,.024,'rubber_boot');contact(boot,pivot,.005)
  a=p(-.03,tv,.142);b=p(-.10,tv,.296)
  lever=rod(tag+'traction_lever',a,b,.017);contact(lever,boot,.009)
  handle=cylinder(tag+'traction_grip',b,.030,.135,'black',A@Vector((0,1,0)),12,w=.003);contact(handle,lever,.017)
  for u in [-.20,.19]:
   for dv in [-.09,.09]:
    screw=pc('traction_mount_bolt',u,tv+dv,.111,.011,.009,verts=6);contact(screw,housing,.004)
  for j in range(5):pb('traction_detent',-.145+j*.065,tv+.075,.112,(.012,.018,.006),'control_ivory',.001)
  # Pair of analogue dials with mounted housings, needles and non-text tick marks.
  for gy in [-.13,.13]:
   base=pc('gauge_gasket',.183,gy,.013,.073,.022,'rubber_boot');contact(base,deck,.003)
   body=pc('gauge_bezel',.183,gy,.028,.067,.016,'steel',20);contact(body,base,.004)
   face=pc('gauge_face',.183,gy,.036,.057,.006,'black',20);contact(face,body,.003)
   for j in range(9):
    t=math.radians(-135+j*33.75);a=p(.183+math.sin(t)*.046,gy+math.cos(t)*.046,.040);b=p(.183+math.sin(t)*.052,gy+math.cos(t)*.052,.040)
    rod(tag+'gauge_tick',a,b,.0015,'control_ivory')
   hub=pc('gauge_needle_hub',.183,gy,.042,.008,.007,'steel');contact(hub,face,.001)
   needle=rod(tag+'gauge_needle',p(.183,gy,.043),p(.209,gy+.031,.043),.0025,'control_ivory');contact(needle,hub,.005)
  # Monitor clamped to actual desk with fork pivots; screen flush with bezel.
  bezel=sorted([o for o in COL.objects if o.name.startswith('main_terminal_bezel')],key=lambda o:o.location.y)[idx]
  screen=sorted([o for o in COL.objects if o.name.startswith('main_terminal_screen')],key=lambda o:o.location.y)[idx]
  B=bezel.rotation_euler.to_matrix();normal=B@Vector((0,0,1));screen.location=bezel.location+normal*.041;screen.rotation_euler=bezel.rotation_euler
  contact(screen,bezel,.0025)
  foot=box(tag+'monitor_bolted_foot',(-15.10,y,6.064),(.27,.59,.032),'cab_frame',w=.008);contact(foot,desk,.002)
  for yy in [-.23,.23]:
   a=Vector((-15.10,y+yy,6.075));b=bezel.location+B@Vector((.03,yy,-.055))
   support=rod(tag+'monitor_fork_arm',a,b,.025);contact(support,foot,.005)
   joint=cylinder(tag+'monitor_tilt_pivot',b,.041,.058,'steel',(0,1,0));contact(joint,support,.023)
   bracket=box(tag+'monitor_rear_bracket',bezel.location+B@Vector((.03,yy,-.047)),(.16,.075,.028),'cab_frame',B,.002);contact(bracket,bezel,.004)
  for dx in [-.08,.08]:
   for dy in [-.23,.23]:
    bolt=cylinder(tag+'monitor_foot_fixing',(-15.10+dx,y+dy,6.081),.010,.008,n=6);contact(bolt,foot,.003)
  # Pedal base fastened to cab floor, hinge axle, face-attached ribs in pedal-local coordinates.
  for dy in [-.15,.15]:
   yy=y+dy;floor=box(tag+'pedal_floor_bracket',(-15.89,yy,5.115),(.39,.20,.058),'black',w=.008)
   axle=cylinder(tag+'pedal_hinge_axle',(-16.01,yy,5.16),.024,.205,'steel',(0,1,0));contact(axle,floor,.008)
   PA=Matrix.Rotation(math.radians(-20),3,'Y');P=Vector((-15.90,yy,5.20));pedal=box(tag+'pedal_cast_body',P,(.29,.17,.041),'rubber_boot',PA,.005)
   rod(tag+'pedal_hinge_web',(-16.01,yy,5.16),P,.022);contact(pedal,axle,.002,'hinge axle via solid web')
   for j in range(5):
    rib=box(tag+'pedal_nonslip_rib',P+PA@Vector((-.112+j*.055,0,.023)),(.014,.15,.011),'steel',PA,.001);contact(rib,pedal,.003)
   for dx in [-.145,.145]:cylinder(tag+'pedal_floor_fixing',(-15.89+dx,yy,5.146),.011,.009,n=6)
 # Brow screens: embed rear side in front of bezels, without any labels.
 for screen in [o for o in COL.objects if o.name.startswith('brow_monitor_screen')]:
  bezel=min([o for o in COL.objects if o.name.startswith('brow_monitor_bezel')],key=lambda o:abs(o.location.y-screen.location.y))
  screen.location.x=bezel.location.x-.054;contact(screen,bezel,.002)
 # Physical front-only lettering, planar +X outward, directly bonded to armoured nose.
 for letter,y in [('G',-1.05),('R',1.05)]:
  cu=bpy.data.curves.new('Front national letter','FONT');cu.body=letter;cu.align_x='CENTER';cu.align_y='CENTER';cu.size=.73;cu.extrude=.020;cu.bevel_depth=.003;cu.bevel_resolution=0;cu.resolution_u=6
  ob=bpy.data.objects.new('v073_front_letter_'+letter,cu);COL.objects.link(ob);ob.parent=ROOT;cu.materials.append(M['lettering']);ob.location=(19.9918,y,5.03)
  ob.rotation_euler=Matrix(((0,0,1),(1,0,0),(0,1,0))).to_euler()
 # No invented/substitute emblem. Exact supplied reference binary is required to finish central relief.
 bpy.context.view_layer.update()
# Text-free graphical screen art is generated outside Blender; replace packed image pixels in native scene.
for m in bpy.data.materials:
 if m.name.startswith('packed_preview_'):
  idx=m.name.rsplit('_',1)[-1];kind='console' if 'console' in m.name else 'instrument'
  path=Q/'screen_art'/f'{kind}_{idx}.png'
  if not path.exists():continue
  image=bpy.data.images.load(str(path),check_existing=False);image.pack()
  for n in m.node_tree.nodes:
   if n.type=='TEX_IMAGE':n.image=image
qa={'revision':'v07.3_working','controls_rebuilt_in_shared_panel_local_coordinates':True,'designed_mounting_contacts':contacts,'changes':changes,'all_original_locomotive_text_removed':True,'only_front_GR_text_retained':True,'emblem_status':'BLOCKED_original_user_attachment_not_present_on_workspace','native_compiler_executed':False,'game_executed':False}
(R/'metadata/CAB_MOUNTING_REBUILD_V07_3.json').write_text(json.dumps(qa,indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(R/'native_scene/railway_cab_mounted_controls_v07_3.blend'),compress=True)
print('CAB_REBUILD_SAVED',len(contacts),flush=True)
