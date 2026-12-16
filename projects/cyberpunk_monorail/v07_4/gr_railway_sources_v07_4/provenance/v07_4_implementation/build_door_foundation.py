"""Non-destructive V07.4 door foundation. All edits occur in the new scene only."""
import bpy,json,math,re
from pathlib import Path
from mathutils import Vector,Matrix
Q=Path('/var/tmp/gr_rail_v07_4');BASE=Q/'gr_railway_sources_v07_3';OUT=Q/'gr_railway_sources_v07_4';OUT.mkdir(exist_ok=True);(OUT/'native_scene').mkdir(exist_ok=True);(OUT/'metadata').mkdir(exist_ok=True)
bpy.ops.wm.open_mainfile(filepath=str(BASE/'native_scene/railway_compile_v07_3.blend'))
for c in bpy.data.collections:
 if c.name.startswith('gr_') or c.name=='FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW':
  if c.name not in bpy.context.scene.collection.children:bpy.context.scene.collection.children.link(c)
  c.hide_viewport=False;c.hide_render=False
  for o in c.objects:o.hide_viewport=False;o.hide_set(False)
bpy.context.view_layer.update()
plan=[]
def base(o):return re.sub(r'\.\d+$','',o.name)
def center(o):return sum((o.matrix_world@Vector(v) for v in o.bound_box),Vector())/8
def box(c,name,loc,size,mat,bevel=.008):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name=name;o.dimensions=size;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for old in list(o.users_collection):old.objects.unlink(o)
 c.objects.link(o);o.data.materials.append(bpy.data.materials.get(mat) or bpy.data.materials['black'])
 if bevel:
  m=o.modifiers.new('edge bevel','BEVEL');m.width=bevel;m.segments=1
 return o
def leaf(c,key,objects,pivot,translation=None,angle=0,collision=None):
 assert objects,key
 for o in objects:o['v074_door']=key
 row={'key':key,'objects':[o.name for o in objects],'pivot_m':list(pivot),'open_translation_m':translation or [0,0,0],'open_rotation_z_deg':angle,'collision_panel':collision.name if collision else objects[0].name}
 return row
def tag(c,kind,leaves,default,meta):
 row={'collection':c.name,'kind':kind,'default_state':default,'leaves':leaves,**meta};plan.append(row)
 # Real named armature foundation for authoring; export uses exactly these pivots and rigid groups.
 bpy.ops.object.select_all(action='DESELECT')
 arm=bpy.data.armatures.new(c.name+'_v074_rig');ob=bpy.data.objects.new(c.name+'_v074_rig',arm);c.objects.link(ob);bpy.context.view_layer.update();bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT');root=arm.edit_bones.new('root');root.head=(0,0,0);root.tail=(0,0,.5)
 for l in leaves:
  b=arm.edit_bones.new(l['key']);b.head=l['pivot_m'];b.tail=b.head+Vector((0,0,.35));b.parent=root;b.use_connect=False
 bpy.ops.object.mode_set(mode='OBJECT');ob.select_set(False);ob.show_in_front=True
 for l in leaves:
  # Closed is the bind basis for every group. Rendering/physics states are exported explicitly.
  for name in l['objects']:
   o=bpy.data.objects[name];g=o.vertex_groups.new(name=l['key']);g.add(list(range(len(o.data.vertices))),1,'REPLACE')
 return row
# Freight wagon: clear travel outside stiffeners; top/bottom rails span the entire actual travel.
c=bpy.data.collections['gr_freight_wagon_v06']
for o in list(c.objects):
 if base(o)=='door_center_seal':bpy.data.objects.remove(o,do_unlink=True)
for o in c.objects:
 if base(o) in ['sliding_door_top_rail','sliding_door_bottom_guide']:
  mw=o.matrix_world.copy();p=center(o);o.location.y+=(.39 if p.y>0 else -.39);o.scale.x*=1.95
leaves=[]
for sy in [-1,1]:
 for sx in [-1,1]:
  obs=[o for o in c.objects if o.type=='MESH' and base(o) in ['cargo_sliding_door','cargo_door_stiffener','cargo_door_horizontal_rib','cargo_door_grab'] and center(o).y*sy>0 and center(o).x*sx>0]
  for o in obs:
   m=o.matrix_world.copy();m.translation.y+=sy*.39;o.matrix_world=m
  panel=next(o for o in obs if base(o)=='cargo_sliding_door')
  # Centre seal belongs to a moving leaf, never a fixed obstacle in the opening.
  if sx==-1:obs.append(box(c,'v074_moving_center_seal',(0,sy*3.46,4.63),(.10,.22,4.72),'black'))
  leaves.append(leaf(c,f'door_{"port" if sy<0 else "starboard"}_{"rear" if sx<0 else "front"}',obs,[sx*1.78,sy*3.46,2.27],[sx*3.7,0,0],collision=panel))
 for sx in [-1,1]:
  box(c,'v074_wagon_interior_side_liner',(sx*9.06,sy*2.835,4.7),(10.76,.055,4.9),'freight_inset')
  box(c,'v074_door_pocket_reveal',(sx*3.71,sy*3.12,4.7),(.42,.48,4.9),'edge_metal')
 box(c,'v074_door_header',(0,sy*2.94,7.06),(7.48,.20,.24),'freight_armor')
for sx in [-1,1]:box(c,'v074_interior_end_liner',(sx*14.425,0,4.70),(.05,5.63,4.9),'freight_inset')
tag(c,'wagon',leaves,'closed',{'opening_m':{'x_min':-3.49,'x_max':3.49,'floor_z':2.315,'header_z':6.94,'wall_y':2.94},'empty_interior':True,'sliding_stroke_m':3.7,'door_track_extended':True})
# Container: preserve external design, replace old full-volume collision during export; hinges at each corner.
c=bpy.data.collections['gr_cargo_container_24m_v06'];leaves=[]
for sx in [-1,1]:
 for sy in [-1,1]:
  obs=[o for o in c.objects if o.type=='MESH' and base(o) in ['container_end_door','container_end_door_inset','door_vertical_lockbar','door_lock_handle','door_end_hinge'] and center(o).x*sx>0 and center(o).y*sy>0]
  panel=next(o for o in obs if base(o)=='container_end_door');leaves.append(leaf(c,f'door_{"rear" if sx<0 else "front"}_{"port" if sy<0 else "starboard"}',obs,[sx*12.1,sy*2.47,.37],angle=sx*sy*105,collision=panel))
box(c,'v074_container_floor',(0,0,.36),(23.72,4.92,.12),'edge_metal')
tag(c,'container',leaves,'closed',{'opening_m':{'y_min':-2.34,'y_max':2.34,'floor_z':.42,'header_z':5.10,'end_x':12},'empty_interior':True,'door_open_angle_deg':105})
# Both locomotives: keep exact emblem and mounted controls. Existing open door is our open target, closed bind shifts -1.48m.
for cname in ['gr_m1_locomotive_blockout','FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW']:
 c=bpy.data.collections[cname];obs=[o for o in c.objects if o.type=='MESH' and base(o) in ['sliding_door_parked_open','door_recessed_lower_panel','door_inspection_window','sliding_door_grab','door_track_roller']]
 for o in obs:
  m=o.matrix_world.copy();m.translation.x-=1.48;o.matrix_world=m
 panel=next(o for o in obs if base(o)=='sliding_door_parked_open')
 leaves=[leaf(c,'cab_entry_sliding',obs,[-17.75,-2.76,3.37],[1.48,0,0],collision=panel)]
 tag(c,'locomotive_r600' if cname.startswith('FIT') else 'locomotive',leaves,'open',{'opening_m':{'x_min':-18.51,'x_max':-17.06,'floor_z':3.335,'header_z':5.73,'wall_y':-2.7},'sliding_stroke_m':1.48,'cab_controls_unchanged':True,'front_emblem_unchanged':True})
# Relay cabinet: old solid cube is not an interior. Replace only box with a hollow shell.
c=bpy.data.collections['gr_relay_cabinet_blockout'];old=next(o for o in c.objects if base(o)=='relay_cabinet');mat=old.data.materials[0].name;bpy.data.objects.remove(old,do_unlink=True)
for name,loc,size in [('back',(-.455,0,1.21),(.04,.72,1.92)),('side_port',(0,-.34,1.21),(.95,.04,1.92)),('side_starboard',(0,.34,1.21),(.95,.04,1.92)),('floor',(0,0,.285),(.95,.72,.07)),('top',(0,0,2.14),(.95,.72,.06))]:box(c,'v074_cabinet_'+name,loc,size,mat)
# Split ventilation/label decorations at centre so each follows its actual door.
for o in list(c.objects):
 if base(o).startswith('cabinet_vent') or base(o)=='cabinet_caution_label':
  bb=[o.matrix_world@Vector(p) for p in o.bound_box];lo=[min(p[i] for p in bb) for i in range(3)];hi=[max(p[i] for p in bb) for i in range(3)];m=o.data.materials[0].name;bpy.data.objects.remove(o,do_unlink=True)
  for sy in [-1,1]:
   a=max(lo[1],.016) if sy>0 else lo[1];b=hi[1] if sy>0 else min(hi[1],-.016)
   if b>a:box(c,'v074_cabinet_door_decoration',((lo[0]+hi[0])/2,(a+b)/2,(lo[2]+hi[2])/2),(hi[0]-lo[0],b-a,hi[2]-lo[2]),m,.001)
leaves=[]
for sy in [-1,1]:
 obs=[o for o in c.objects if o.type=='MESH' and base(o) in ['cabinet_front_door','cabinet_handle','v074_cabinet_door_decoration'] and center(o).y*sy>0]
 # suffix stripping means v074 decoration all correctly included.
 panel=next(o for o in obs if base(o)=='cabinet_front_door');leaves.append(leaf(c,'door_port' if sy<0 else 'door_starboard',obs,[.49,sy*.335,.4],angle=sy*105,collision=panel))
tag(c,'cabinet',leaves,'closed',{'opening_m':{'y_min':-.315,'y_max':.315,'floor_z':.40,'header_z':2.10,'front_x':.49},'door_open_angle_deg':105,'hollow_shell':True})
# Metadata-driven exporter is the authority for states and physics; no Lua/handlers/drivers.
(OUT/'metadata/DOOR_FOUNDATION_V07_4.json').write_text(json.dumps({'status':'AUTHORING_FOUNDATION','units':'metres','lua':False,'fixed_collision_per_model':True,'bodygroups_do_not_change_collision':True,'assets':plan},indent=2))
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'native_scene/railway_compile_v07_4.blend'));print('V074_DOOR_FOUNDATION_SAVED',sum(len(x['leaves']) for x in plan),flush=True)
