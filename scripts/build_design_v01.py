import bpy,math,json
from pathlib import Path
from mathutils import Vector
K=bpy.context.scene['package'];C=K=='cwtc';O=Path('/home/user/design/v01');O.mkdir(parents=True,exist_ok=True)
s=bpy.context.scene
# Keep one source character only; no changes to source files.
ident='cwtc_cwtc_supersoldierv2' if C else 'army_male_04'
for o in list(bpy.data.objects):
 if o.get('model_id') and o.get('model_id')!=ident:bpy.data.objects.remove(o,do_unlink=True)
for col in bpy.data.collections:col.hide_render=False;col.hide_viewport=False
base=[]
for o in bpy.data.objects:
 if o.type=='MESH' and o.get('model_id')==ident:
  group=o.get('bodygroup');src=o.get('source_smd','')
  chosen=({'Body':'CWTC_SS_Body.smd','Head':'CWTC_SS_Head.smd','helmet':'CWTC_SS_Shtalhelm.smd','Back Power':'Back_SS_Power.smd'} if C else {'Body':'wehrmachtbody.smd','Hands':'hands_glove.smd','hats':'stahlhelm_04_male.smd','Belt':'officer_belt.smd','Pistol Holster':'officer_holster.smd'})
  visible=group=='Base' or chosen.get(group)==src
  o.hide_render=not visible;o.hide_set(not visible)
  if visible:base.append(o)
new=bpy.data.collections.new('V01_NEW_CONCEPT_GEOMETRY');s.collection.children.link(new)

def material(name,color,metal=0,rough=.65,emit=0):
 m=bpy.data.materials.new(name);m.diffuse_color=(*color,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*color,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if emit:p.inputs['Emission Color'].default_value=(*color,1);p.inputs['Emission Strength'].default_value=emit
 return m
cloth=material('V01_Army_field_grey_green',(.085,.12,.10));black=material('V01_graphite_elastomer',(.023,.032,.033));plate=material('V01_ceramic_grey_green',(.12,.17,.145),.32,.42);edge=material('V01_brushed_edge',(.28,.34,.31),.7,.35);blue=material('V01_status_ice_blue',(.1,.40,.53),.25,.3,.35);ink=material('V01_identification',(.6,.69,.63),.05,.6)
# Preserve human face and eyes; replace only clothing/gear presentation materials.
for o in base:
 if o.get('bodygroup')=='Base' or (C and o.get('bodygroup')=='Head'):continue
 o.data=o.data.copy()
 for slot in o.material_slots:
  name=slot.material.name.lower() if slot.material else ''
  slot.material=(cloth if ('top' in name or 'lower' in name) else plate if ('waffen' in name or 'id_2' in name or 'id_3' in name) else blue if 'glow' in name else black)

def move_new(o,name,mat):
 o.name='V01_'+name
 for c in list(o.users_collection):c.objects.unlink(o)
 new.objects.link(o);o.data.materials.append(mat);o['concept_stage']='static blockout; not rigged or export validated';return o

def box(name,loc,dim,mat,bevel=.15):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);move_new(o,name,mat)
 if bevel:
  mod=o.modifiers.new('manufactured edge','BEVEL');mod.width=bevel;mod.segments=2;o.modifiers.new('weighted corner normals','WEIGHTED_NORMAL')
 return o

def panel(name,outline,y,depth,mat):
 n=len(outline);verts=[(x,y,z) for x,z in outline]+[(x,y+depth,z) for x,z in outline];faces=[tuple(range(n-1,-1,-1)),tuple(range(n,2*n))]+[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)];me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);new.objects.link(o);o.data.materials.append(mat);o['concept_stage']='new static concept geometry';b=o.modifiers.new('edge radius','BEVEL');b.width=.18;b.segments=2;o.modifiers.new('weighted normals','WEIGHTED_NORMAL');return o

def text(name,content,loc,size,mat):
 cu=bpy.data.curves.new(name,'FONT');cu.body=content;cu.size=size;cu.extrude=.006;cu.space_character=1.12;o=bpy.data.objects.new(name,cu);new.objects.link(o);o.location=loc;o.rotation_euler=(math.pi/2,0,0);cu.materials.append(mat);return o

if C:
 # CWTC is an existing cybernetic-form study base, not an assigned canonical army unit.
 panel('cyborg_sternum_shell',[(-6,60),(-4.5,63),(4.5,63),(6,60),(5.4,53),(0,51),(-5.4,53)],-10.0,.9,plate)
 box('cyborg_sternum_spine',(0,-10.65,57),(1.1,.35,8),black)
 for z in [57.7,56.8,55.9]:box('cyborg_recessed_service_slot',(0,-10.88,z),(.55,.12,.18),blue,.04)
 for side in [-1,1]:
  panel('cyborg_split_abdominal_'+str(side),[(side*.65,50.6),(side*5.1,52),(side*5,48),(side*.65,47)],-9.25,.7,plate)
  box('cyborg_shoulder_id_'+str(side),(side*12.6,-4.0,60.9),(3.8,1,2.1),black)
  box('cyborg_forearm_guard_'+str(side),(side*22.7,-3.0,43.2),(3.7,1.7,6.2),plate,.35)
  box('cyborg_tibia_strip_'+str(side),(side*5,-6.1,12.3),(2.4,1.0,10),plate,.3)
 text('cyborg_unit_id','RA / 014',(-4.8,-10.55,60),.9,ink)
 text('cyborg_maintenance','SERVICE 03',(-4.5,-10.55,58.8),.42,ink)
 box('cyborg_visor',(0,-6.4,69.2),(5.6,1,1.25),black,.3)
 for x in [-1.4,1.4]:box('cyborg_optic',(x,-6.96,69.2),(.75,.12,.25),blue,.07)
else:
 panel('human_plate_carrier',[(-6.5,59),(-4.8,62),(4.8,62),(6.5,59),(5.8,47),(-5.8,47)],-7.65,1.15,black)
 panel('human_front_plate',[(-5.7,57.9),(-3.9,60),(3.9,60),(5.7,57.9),(5.1,51),(-5.1,51)],-8.25,.55,plate)
 for side in [-1,1]:
  box('human_carrier_strap_'+str(side),(side*5.5,-5.6,60.5),(1.4,3.6,3.8),black)
  box('human_low_profile_pouch_'+str(side),(side*3.1,-8.7,48.7),(4.2,1.9,3.5),cloth,.25)
  box('human_knee_shell_'+str(side),(side*4.7,-5.9,20),(3.6,1.1,4.8),plate,.45)
 # Compact data terminal replaces large source radio rather than simply scaling its mesh.
 box('human_data_terminal',(-3,-8.8,56.2),(2.7,.75,3.2),black)
 box('human_terminal_screen',(-3,-9.22,56.6),(1.8,.09,1.05),blue,.04)
 box('human_helmet_sensor',(-4.7,-1.7,69.4),(1.3,2.8,1.5),black)
 box('human_helmet_sensor_lens',(-4.7,-3.15,69.4),(.6,.08,.5),blue,.05)
 text('human_unit_id','RA / 04',(.2,-8.88,58.9),.7,ink)
 text('human_plate_id','REGULAR ARMY',(-3.9,-8.88,53),.48,ink)
 box('human_collar_clasp',(0,-5.65,62.0),(1.4,.4,.65),edge)
# Record exact new vs reused scope.
s['design_stage']='V01 static concept, original base meshes reused. New parts unrigged. No game compatibility claim.'
s['design_role']='Army cyborg exploration on CWTC base; assignment proposed, not canon' if C else 'Regular Army human field concept'
s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_percentage=100;s.render.resolution_x=800;s.render.resolution_y=1100
s.render.use_simplify=True;s.render.simplify_subdivision=0;s.cycles.texture_limit='1024'
cam=s.camera;cam.data.type='ORTHO';floor=bpy.data.objects.get('Studio floor')
if floor:floor.location.z=-.8
name='cyborg_field' if C else 'human_field'
bpy.ops.wm.save_as_mainfile(filepath=str(O/(name+'.blend')))
for suffix,pos,target,scale,res in [('front',(95,-230,90),(0,0,37),87,(800,1100)),('detail',(-90,-180,80),(0,-1,58),40,(1000,1000))]:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(name+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True)
print('DESIGN_V01_DONE',name,flush=True)
