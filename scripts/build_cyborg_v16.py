"""Real Blender V16 paint, UV camouflage and mounted cybernetic equipment.
Original V01/V05/V15 preserved. No fabricated gameplay functions or animations.
"""
import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path('/home/user');O=R/'design/v16';O.mkdir(exist_ok=True);reports=[]
variants=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['woodland','urban','winter','parade']
def material(name,c,metal=0,rough=.6,image=None,emit=0):
 m=bpy.data.materials.new('V16_'+name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough
 if image:
  t=m.node_tree.nodes.new('ShaderNodeTexImage');t.image=bpy.data.images.load(str(O/'textures'/image),check_existing=True);m.node_tree.links.new(t.outputs['Color'],p.inputs['Base Color'])
  if emit:m.node_tree.links.new(t.outputs['Color'],p.inputs['Emission Color']);p.inputs['Emission Strength'].default_value=emit
 elif emit:p.inputs['Emission Color'].default_value=(*c,1);p.inputs['Emission Strength'].default_value=emit
 return m
for variant in variants:
 parade=variant=='parade';src='design/v05/cyborg_parade.blend' if parade else 'design/v15/cyborg_core_field.blend';bpy.ops.wm.open_mainfile(filepath=str(R/src));s=bpy.context.scene;bpy.context.preferences.edit.use_global_undo=False;bpy.context.preferences.filepaths.save_version=0
 rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');rig.data.pose_position='REST';body=next(o for o in bpy.data.objects if o.get('source_smd')=='CWTC_SS_Body.smd');head=next(o for o in bpy.data.objects if o.get('source_smd')=='CWTC_SS_Head.smd')
 # Restore meaningful original head material regions in V05, whose previous paint collapsed all slots.
 if parade:
  with bpy.data.libraries.load(str(R/'design/v15/cyborg_core_field.blend'),link=False) as (a,b):b.meshes=[head.data.name]
  ref=b.meshes[0]
  if ref and len(ref.polygons)==len(head.data.polygons):head_regions=[p.material_index for p in ref.polygons]
  else:head_regions=[0]*len(head.data.polygons)
 else:head_regions=[p.material_index for p in head.data.polygons]
 cloth=material('technical_graphite',(.012,.019,.022),0,.9);rubber=material('joint_rubber',(.006,.009,.010),0,.82);metal=material('satin_titanium',(.23,.28,.29),.72,.4);dark=material('housing',(.024,.038,.042),.3,.54);blue=material('status_blue',(.11,.36,.44),.25,.4,emit=.13);warning=material('safety_ochre',(.51,.35,.10),.12,.6);ivory=material('ceremonial_ivory',(.56,.59,.55),.24,.4);camo=material('camo_'+variant,(.15,.2,.15),.05,.78,image=None if parade else 'camo_'+variant+'.png');screen=material('terminal_display',(.08,.15,.17),.05,.45,image='terminal.png',emit=.18);armor=ivory if parade else camo
 original=[o for o in bpy.data.objects if o.type=='MESH' and not o.hide_render and o.name!='Studio floor']
 for ob in original:
  if ob.get('source_smd')=='eyeball.smd':continue
  ob.data=ob.data.copy();old=[p.material_index for p in ob.data.polygons]
  if ob==body:
   ob.data.materials.clear()
   for m in [cloth,armor,rubber]:ob.data.materials.append(m)
   for p,oldid in zip(ob.data.polygons,old):
    z=p.center.z;coords=[ob.matrix_world@ob.data.vertices[i].co for i in p.vertices];center=sum(coords,Vector())/len(coords)
    p.material_index=(2 if oldid==2 else 0) if parade else (1 if oldid==1 else 0)
    if center.z<13 or abs(center.x)>26:p.material_index=2
  elif ob==head:
   ob.data.materials.clear()
   for m in [armor,metal,rubber]:ob.data.materials.append(m)
   for p,i in zip(ob.data.polygons,head_regions):p.material_index=min(i,2)
  else:
   oldname=' '.join(m.name.lower() for m in ob.data.materials if m);n=ob.name.lower();m=dark if any(x in n for x in ['seal','seam','back_ss_power']) else blue if any(x in n for x in ['optic','slot','cell']) else armor;ob.data.materials.clear();ob.data.materials.append(m)
   for p in ob.data.polygons:p.material_index=0
  # Explicit per-face world projection for camouflage, retaining fine surface-grain scale.
  if not parade:
   uv=ob.data.uv_layers.active or ob.data.uv_layers.new(name='V16_camo_uv')
   for p in ob.data.polygons:
    if ob.data.materials[p.material_index]!=camo:continue
    normal=ob.matrix_world.to_3x3()@p.normal;axis=max(range(3),key=lambda i:abs(normal[i]));axes=[i for i in range(3) if i!=axis]
    for vi,li in zip(p.vertices,p.loop_indices):co=ob.matrix_world@ob.data.vertices[vi].co;uv.data[li].uv=(co[axes[0]]/18,co[axes[1]]/18)
 # Actual supporting surfaces, including existing plates. New housings get recessed docking bases.
 vs=[];ts=[]
 for ob in original:
  ob.data.calc_loop_triangles();offset=len(vs);vs.extend(ob.matrix_world@v.co for v in ob.data.vertices);ts.extend(tuple(offset+i for i in t.vertices) for t in ob.data.loop_triangles)
 tree=BVHTree.FromPolygons(vs,ts,all_triangles=True);col=bpy.data.collections.new('V16_CYBER_EQUIPMENT');s.collection.children.link(col);new=[];mounts=[]
 def finish(ob,name,m,bone):
  ob.name='V16_'+name
  for c in list(ob.users_collection):c.objects.unlink(ob)
  col.objects.link(ob)
  if ob.type!='MESH':bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.convert(target='MESH');ob=bpy.context.object;ob.select_set(False)
  ob.data.materials.clear();ob.data.materials.append(m)
  vg=ob.vertex_groups.new(name=bone);vg.add(list(range(len(ob.data.vertices))),1,'REPLACE');am=ob.modifiers.new('Common NPCMedium rig','ARMATURE');am.object=rig;mw=ob.matrix_world.copy();ob.parent=rig;ob.matrix_world=mw
  if not ob.data.uv_layers:ob.data.uv_layers.new(name='UVMap')
  new.append(ob);return ob
 def box(name,loc,dims,m,bone,bev=.1):
  bpy.ops.mesh.primitive_cube_add(size=1,location=loc);ob=bpy.context.object;ob.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  if bev:mod=ob.modifiers.new('machined chamfer','BEVEL');mod.width=bev;mod.segments=2;bpy.context.view_layer.objects.active=ob;bpy.ops.object.modifier_apply(modifier=mod.name)
  return finish(ob,name,m,bone)
 def line(name,pts,r,m,bone):
  cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.bevel_depth=r;cu.bevel_resolution=1;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
  for p,co in zip(sp.points,pts):p.co=(*co,1)
  ob=bpy.data.objects.new(name,cu);col.objects.link(ob);return finish(ob,name,m,bone)
 def label(name,text,loc,size,bone,back=False):
  cu=bpy.data.curves.new(name,'FONT');cu.body=text;cu.size=size;cu.extrude=.005;cu.align_x='CENTER';ob=bpy.data.objects.new(name,cu);col.objects.link(ob);ob.location=loc;ob.rotation_euler=(math.pi/2,0,math.pi if back else 0);return finish(ob,name,metal,bone)
 def mount(name,x,z,width,height,depth,bone,back=False,m=None):
  origin=Vector((x,70 if back else -70,z));h,n,idx,dist=tree.ray_cast(origin,Vector((0,-1 if back else 1,0)),140)
  if h is None:raise RuntimeError(('No surface support',name,x,z))
  sign=1 if back else -1;box(name+'_dock',(x,h.y+sign*.08,z),(width+.32,.28,height+.32),rubber,bone);cy=h.y+sign*(depth/2+.1);ob=box(name,(x,cy,z),(width,depth,height),m or dark,bone);mounts.append({'name':name,'bone':bone,'support_point':list(h),'dock_embed':.06,'back':back});return ob,cy+sign*depth/2
 def display(name,x,y,z,w,h,bone,back=False):
  ob=box(name,(x,y,z),(w,.04,h),screen,bone,.02);uv=ob.data.uv_layers.active
  for p in ob.data.polygons:
   for vi,li in zip(p.vertices,p.loop_indices):co=ob.data.vertices[vi].co;uv.data[li].uv=(co.x/w+.5,co.z/h+.5)
  return ob
 spine='NPCMedium-Spine2';pelvis='NPCMedium-Pelvis';headbone='NPCMedium-Head';assert pelvis in rig.data.bones
 if not parade:
  # Twin removable rear power cassettes, positive docks and captive retaining bars.
  for x,name in [(-2.65,'cell_A'),(2.65,'cell_B')]:
   ob,y=mount(name,x,52,3.8,8.2,2.3,spine,True)
   for z in [49.2,54.8]:box(name+'_retainer',(x,y+.10,z),(4.15,.38,.48),metal,spine)
   box(name+'_charge',(x,y+.08,52),(.5,.12,2.2),blue,spine);label(name+'_legend','48V / '+name[-1],(x,y+.17,55.4),.4,spine,True)
  radio,y=mount('encrypted_radio',-6,58,2.8,4.7,1.8,'NPCMedium-Spine3',True);box('radio_latch',(-6,y+.1,57),(3,.22,.45),metal,'NPCMedium-Spine3');label('radio_label','LINK',(-6,y+.12,59.2),.43,'NPCMedium-Spine3',True);line('radio_antenna',[(-6,y-.3,60.2),(-6.5,y-.1,62.8),(-5.8,y-.2,65.2)],.10,rubber,'NPCMedium-Spine3')
  # Portable terminal in a thigh dock: independent on/off group in Source export.
  terminal,y=mount('portable_terminal',-5.8,34.5,3.3,5.8,1.1,'NPCMedium-R-Thigh');display('terminal_screen',-5.8,y-.06,34.9,2.75,3.9,'NPCMedium-R-Thigh');box('terminal_dock_lock',(-5.8,y-.15,31.95),(3.75,.32,.5),metal,'NPCMedium-R-Thigh')
  _,y=mount('reserve_power',6.4,41.2,2.7,4.4,1.5,pelvis);box('reserve_release',(6.4,y-.08,42.5),(1.4,.18,.45),warning,pelvis)
  # Short retained cable follows actual rear suit, not a loose hanging loop.
  pts=[]
  for x,z in [(4.6,50),(5,48),(5.4,46),(5.7,44)]:
   h,*_=tree.ray_cast(Vector((x,70,z)),Vector((0,-1,0)),140)
   if h:pts.append((h.x,h.y+.24,h.z))
  if len(pts)>1:
   line('power_bus',pts,.13,rubber,spine)
   for i,p in enumerate(pts):box('bus_clip_'+str(i),p,(.55,.42,.48),metal,spine,.04)
 # Readable fitted chest service display and small multi-channel optical head sensor.
 _,y=mount('service_terminal',-3.0,55.2,3.6,2.8,.45,spine,m=metal if parade else dark);display('service_screen',-3,y-.035,55.2,3.0,1.95,spine)
 _,y=mount('optical_sensor',2.5,68.5,1.4,1.4,.7,headbone)
 for x,z in [(2.22,68.75),(2.77,68.4)]:
  bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=.24,location=(x,y-.1,z));finish(bpy.context.object,'sensor_lens',blue,headbone)
 if parade:
  # Parade is a clean service shell, not field gear pasted onto a dress model.
  _,ly=mount('parade_serial_plate',2.5,57.5,5.6,1.0,.15,spine,m=armor);label('parade_serial','G R O E N N E R',(2.5,ly-.04,57.35),.31,spine)
  # Surface-mounted identification plate with restrained silver/blue treatment, no invented medals.
  _,y=mount('service_ident',3,54.3,2.4,1.1,.15,spine,m=metal);box('ident_blue',(3,y-.035,54.3),(1.7,.05,.14),blue,spine,.01)
 # Group equipment by functional family, while retaining real weight/armature attachment.
 for ob in new:
  n=ob.name.lower();ob['V16_gear_group']='power' if any(x in n for x in ['cell_','reserve','power_bus','bus_clip']) else 'radio' if 'radio' in n else 'terminal' if 'portable_terminal' in n or 'terminal_screen' in n or 'terminal_dock' in n else 'sensors' if 'sensor' in n else 'service'
 # Ensure every visible mesh is weighted and on the common armature; no studio floor in export.
 bad=[]
 for ob in bpy.data.objects:
  if ob.type!='MESH' or ob.hide_render or ob.name=='Studio floor':continue
  if not ob.data.uv_layers:ob.data.uv_layers.new(name='UVMap')
  for v in ob.data.vertices:
   ws=[g.weight for g in v.groups if g.weight>1e-7]
   if not ws or len(ws)>3 or abs(sum(ws)-1)>1e-5:bad.append([ob.name,v.index])
 assert not bad,bad[:10];s['V16_variant']=variant;s['V16_status']='New paint/UV camouflage and mounted functional equipment. Static fit only; motion/Source acceptance pending.'
 bpy.ops.wm.save_as_mainfile(filepath=str(O/('cyborg_'+variant+'.blend')),compress=True)
 report={'variant':variant,'source':src,'new_equipment_objects':len(new),'mounts':mounts,'bad_weights':len(bad),'common_skeleton_bones':len(rig.data.bones),'gear_groups':sorted(set(ob['V16_gear_group'] for ob in new)),'compiled':False,'not_validated':['Equipment articulation/cable behavior in motion','Source compiler and game','Final LOD/normal baking']};(O/('cyborg_'+variant+'_qa.json')).write_text(json.dumps(report,indent=2));reports.append(report)
 s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=True;s.render.threads_mode='FIXED';s.render.threads=1;s.render.resolution_x=900;s.render.resolution_y=1250;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';cam=s.camera;cam.data.type='ORTHO';cam.data.ortho_scale=89;target=Vector((0,0,38));cam.location=(43,-160,82);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/('cyborg_'+variant+'_front.png'));bpy.ops.render.render(write_still=True)
 if variant in ['woodland','parade']:
  cam.location=(-48,150,81);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();s.render.filepath=str(O/('cyborg_'+variant+'_back.png'));bpy.ops.render.render(write_still=True)
 print('V16_CYBORG_COMPLETE',variant,len(new),flush=True)
(O/'cyborg_build_summary.json').write_text(json.dumps(reports,indent=2));print('V16_ALL_CYBORGS_COMPLETE',flush=True)
