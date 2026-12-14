import bpy,math,json,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v05');s=bpy.context.scene
allowed=['CWTC_SS_Body.smd','CWTC_SS_Head.smd','eyeball.smd']
for o in list(bpy.data.objects):
 if o.type=='MESH' and o.get('source_smd') and o.get('source_smd') not in allowed:bpy.data.objects.remove(o,do_unlink=True)
for c in bpy.data.collections:c.hide_render=False;c.hide_viewport=False
for o in bpy.data.objects:o.hide_render=False;o.hide_set(False)
rig=next(o for o in bpy.data.objects if o.type=='ARMATURE');rig.hide_render=True
body=next(o for o in bpy.data.objects if o.get('source_smd')=='CWTC_SS_Body.smd');body.data=body.data.copy()
# Remove all disconnected field pouches, groin shield and holster. Keep continuous suit and boots.
m=body.data;adj={v.index:set() for v in m.vertices}
for e in m.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
seen=set();keep=set();removed=[]
for v in m.vertices:
 if v.index in seen:continue
 st=[v.index];seen.add(v.index);ids=[]
 while st:
  i=st.pop();ids.append(i)
  for j in adj[i]-seen:st.append(j);seen.add(j)
 if len(ids)>500:keep.update(ids)
 else:removed.append(len(ids))
bm=bmesh.new();bm.from_mesh(m);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in keep],context='VERTS');bm.to_mesh(m);bm.free();m.update()
col=bpy.data.collections.new('V05_CYBORG_PARADE_GEOMETRY');s.collection.children.link(col)
def mat(name,c,metal=0,rough=.6):
 m=bpy.data.materials.new('V05_C_'+name);m.diffuse_color=(*c,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
cloth=mat('technical_graphite',(.014,.022,.020),0,.83);shell=mat('enamel_grey_green',(.095,.14,.12),.32,.4);joint=mat('joint_elastomer',(.009,.013,.014),.12,.55);edge=mat('satin_metal',(.25,.32,.29),.75,.3);black=mat('boots_and_gloves',(.012,.017,.016),.1,.32);blue=mat('status_inlay',(.10,.31,.39),.4,.32)
body.data.materials.clear()
for material in [cloth,shell,black,joint]:body.data.materials.append(material)
# Original reinforcement polygons identified by material and position: preserve rig/geometry, change finish.
for p in body.data.polygons:
 center=sum((body.data.vertices[i].co for i in p.vertices),Vector())/len(p.vertices)
 old=p.material_index;p.material_index=1 if old==1 else 0
 if center.z<12 or abs(center.x)>24:p.material_index=2
head=next(o for o in bpy.data.objects if o.get('source_smd')=='CWTC_SS_Head.smd');head.data=head.data.copy();head.data.materials.clear()
for material in [shell,edge,joint]:head.data.materials.append(material)
for p in head.data.polygons:p.material_index=min(p.material_index,2)
sv=[body.matrix_world@v.co for v in body.data.vertices];body.data.calc_loop_triangles();tris=[list(t.vertices) for t in body.data.loop_triangles];tree=BVHTree.FromPolygons(sv,tris,all_triangles=True)
new=[]
def finish(o,name,material,bone=None):
 o.name='V05_C_'+name
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(material)
 if o.type!='MESH':
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.object;o.select_set(False)
 if bone:
  assert bone in rig.data.bones,bone
  vg=o.vertex_groups.new(name=bone);vg.add(list(range(len(o.data.vertices))),1,'REPLACE')
 else:
  names={g.index:g.name for g in body.vertex_groups}
  for v in o.data.vertices:
   p=o.matrix_world@v.co;hit,n,idx,d=tree.find_nearest(p);weights={};ids=tris[idx];ds=[1/max((sv[i]-hit).length,1e-4)**2 for i in ids];total=sum(ds)
   for i,f in zip(ids,ds):
    for g in body.data.vertices[i].groups:weights[names[g.group]]=weights.get(names[g.group],0)+g.weight*f/total
   best=sorted(weights.items(),key=lambda p:-p[1])[:3];total=sum(w for _,w in best)
   for name,w in best:
    vg=o.vertex_groups.get(name) or o.vertex_groups.new(name=name);vg.add([v.index],w/total,'REPLACE')
 mod=o.modifiers.new('original NPCMedium rig','ARMATURE');mod.object=rig;new.append(o);return o

def curve(name,pts,r,material,bone=None):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r;cu.bevel_resolution=1;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,cu);col.objects.link(o);return finish(o,name,material,bone)
def box(name,loc,dims,material,bone,bevel=.08):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);be=o.modifiers.new('machined radius','BEVEL');be.width=bevel;be.segments=2;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=be.name);return finish(o,name,material,bone)
# Fitted curved shell panels projected onto actual suit: side and back return surfaces, no floating flat shields.
def fitted_panel(name,xlim,zlim,material,back=False):
 nx,nz=20,30;verts=[];faces=[]
 for j in range(nz+1):
  v=j/nz;z=zlim[0]+v*(zlim[1]-zlim[0]);half=xlim*(.72+.28*math.sin(math.pi*v)**.35)
  for i in range(nx+1):
   x=-half+2*half*i/nx;origin=Vector((x,40 if back else -40,z));direction=Vector((0,-1 if back else 1,0));hit,n,idx,d=tree.ray_cast(origin,direction,80)
   if not hit:raise RuntimeError(('no suit support',name,x,z))
   # A clean molded front with a broad supported perimeter bevel, not a copy of field-vest wrinkles.
   y=hit.y+(.16 if back else -.16)
   if not back:
    ideal=-8.9+.025*x*x+.005*(z-54)**2
    blend=min(1,min(i/nx,1-i/nx,v,1-v)/.10)
    y=(1-blend)*y+blend*min(ideal,y)
   verts.append((x,y,z))
 for j in range(nz):
  for i in range(nx):a=j*(nx+1)+i;faces.append((a,a+1,a+nx+2,a+nx+1) if not back else (a+1,a,a+nx+1,a+nx+2))
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new(name,me);col.objects.link(o)
 # Actual thickness lies inside suit, not a second floating shield.
 solid=o.modifiers.new('shell thickness','SOLIDIFY');solid.thickness=.10;solid.offset=0;bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=solid.name);o.select_set(False)
 for p in me.polygons:p.use_smooth=True
 finish(o,name,material,'NPCMedium-Spine2')
 # Fine border follows same support locations and cannot float away from panel.
 outer=[verts[i] for i in range(nx+1)]+[verts[j*(nx+1)+nx] for j in range(1,nz+1)]+[verts[nz*(nx+1)+i] for i in range(nx-1,-1,-1)]+[verts[j*(nx+1)] for j in range(nz-1,0,-1)]+[verts[0]]
 curve(name+'_seal',outer,.055,joint,'NPCMedium-Spine2')
 return o
front=fitted_panel('fitted_sternum_casing',6.75,(46.3,61.7),shell)
ftree=BVHTree.FromPolygons([front.matrix_world@v.co for v in front.data.vertices],[list(p.vertices) for p in front.data.polygons])
back=fitted_panel('rear_service_cover',5.7,(46.5,61),shell,True)
# Flush central service rail, not a human medal board. Project every sample to chest casing.
pts=[]
for j in range(70):
 z=47.1+j*(60.3-47.1)/69;hit,n,i,d=ftree.ray_cast(Vector((0,-40,z)),Vector((0,1,0)),80);pts.append((0,hit.y-.075,z))
curve('center_service_seam',pts,.10,joint,'NPCMedium-Spine2')
# Three discreet status cells seated against the casing, no giant text blocks.
for j in range(3):
 z=57.5-j*.65;hit,n,i,d=ftree.ray_cast(Vector((0,-40,z)),Vector((0,1,0)),80)
 box('service_cell',(0,hit.y-.13,z),(.42,.15,.19),blue,'NPCMedium-Spine2',.035)
# Head/neck original casing retained; no unsupported collar cord added.
# Mechanical head keeps its own face and optics. No human cap/epaulettes/awards.
# Remove unused original historical material datablocks.
for m in list(bpy.data.materials):
 if not m.users:bpy.data.materials.remove(m)
s['design_stage']='V05 cyborg parade study; CWTC source, not canonically assigned to Army';s['design_role']='No human shoulder boards or awards. Field pouches/radio/helmet removed; fitted technical covers added.'
for im in bpy.data.images:
 if im.source=='FILE' and im.packed_file is None:
  try:im.pack()
  except:pass
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100
cam=s.camera;cam.data.type='ORTHO';cam.location=(90,-240,86);cam.rotation_euler=(Vector((0,0,37))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=87
bpy.ops.wm.save_as_mainfile(filepath=str(O/'cyborg_parade.blend'))
r={'source':'CWTC; affiliation not canon','rig':rig.name,'bones':len(rig.data.bones),'removed_field_components':removed,'new_meshes':len(new),'unweighted_new':sum(not v.groups for o in new for v in o.data.vertices),'note':'Shell weights transferred from actual underlying suit, joint movement and GMod not yet verified.'};(O/'cyborg_parade_report.json').write_text(json.dumps(r,indent=2));print('V05_CYBORG_BUILT',r,flush=True)
for suffix,pos,target,scale,res in [('front',(75,-240,88),(0,0,37),87,(720,1000)),('detail',(42,-180,80),(0,-1,59),38,(900,1000)),('back',(-80,220,88),(0,0,37),87,(720,1000))]:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/('cyborg_parade_'+suffix+'.png'));bpy.ops.render.render(write_still=True);print('V05_CYBORG_RENDER',suffix,flush=True)
print('V05_CYBORG_COMPLETE',flush=True)
