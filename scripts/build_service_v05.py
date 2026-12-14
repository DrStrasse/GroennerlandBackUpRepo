import bpy,math,json,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
O=Path('/home/user/design/v05');O.mkdir(exist_ok=True)
s=bpy.context.scene
PAR='--parade' in sys.argv
role='human_parade' if PAR else 'human_office'
# Delete all unused source bodygroups, including historical insignia. Only neutral uniform survives.
keep=['04_male_04','04_tunic','04_pants_slacks','04_hands_glove' if PAR else '04_hands','04_cap_black_male04','04_epaulette_0','male_04_rig']
for o in list(bpy.data.objects):
 if o.type in {'MESH','ARMATURE'} and (o.get('source_smd') or o.type=='ARMATURE') and o.name not in keep:bpy.data.objects.remove(o,do_unlink=True)
for col in bpy.data.collections:col.hide_render=False;col.hide_viewport=False
for o in bpy.data.objects:
 o.hide_set(False);o.hide_render=False
rig=bpy.data.objects['male_04_rig'];rig.hide_render=True
col=bpy.data.collections.new('V05_'+role);s.collection.children.link(col)
def mat(name,rgb,metal=0,rough=.6):
 m=bpy.data.materials.new('V05_'+name);m.diffuse_color=(*rgb,1);m.use_nodes=True;p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
cloth=mat('parade_graphite_green' if PAR else 'office_slate_green',(.025,.038,.031) if PAR else (.060,.085,.069),0,.84)
black=mat('black_leather',(.012,.017,.017),.1,.3);capcloth=mat('cap_cloth',(.035,.052,.045),0,.82)
trim=mat('restrained_silver',(.38,.43,.40),.75,.31);dark=mat('webbing',(.018,.027,.025),0,.85)
ink=mat('pale_grey_green',(.46,.57,.51),.12,.65);blue=mat('blue_grey_inlay',(.12,.24,.27),.3,.5)
# Replace inherited printed insignia completely; no party emblems retained.
for name in keep:
 o=bpy.data.objects[name]
 if o.type!='MESH' or name in {'04_male_04','04_hands'}:continue
 o.data=o.data.copy();o.data.materials.clear();o.data.materials.append(black if 'hands_glove' in name else capcloth if 'cap_' in name else cloth)
 for p in o.data.polygons:p.material_index=0
# Slacks shoes keep original material; trousers no old red stripe.
pants=bpy.data.objects['04_pants_slacks'];pants.data.materials.append(black)
for p in pants.data.polygons:
 if sum(pants.data.vertices[i].co.z for i in p.vertices)/len(p.vertices)<3.5:p.material_index=1
# Cap: original crown + visor, remove original cord/buttons to make a distinct clean service cap.
cap=bpy.data.objects['04_cap_black_male04'];me=cap.data
adj={v.index:set() for v in me.vertices}
for e in me.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
seen=set();ret=set()
for v in me.vertices:
 if v.index in seen:continue
 st=[v.index];seen.add(v.index);ids=[]
 while st:
  i=st.pop();ids.append(i)
  for j in adj[i]-seen:st.append(j);seen.add(j)
 if len(ids) in [334,68]:ret.update(ids)
# Delete via bmesh to retain original weights/UV.
import bmesh
bm=bmesh.new();bm.from_mesh(me);bm.verts.ensure_lookup_table();bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.index not in ret],context='VERTS');bm.to_mesh(me);bm.free();me.update()
me.materials.append(black)
for p in me.polygons:
 if sum(me.vertices[i].co.y for i in p.vertices)/len(p.vertices)<-3.3 and sum(me.vertices[i].co.z for i in p.vertices)/len(p.vertices)<71:p.material_index=1
# Reshape crown to a lower, tighter service silhouette; visor and bottom band untouched.
for v in me.vertices:
 if v.co.z>71.45:
  f=min(1,(v.co.z-71.45)/.7);v.co.x*=1-.075*f;v.co.y*=1-.065*f;v.co.z=71.45+(v.co.z-71.45)*(.82 if PAR else .70)
me.update()
# Shorter, fitted office hem; parade retains long author silhouette.
tunic=bpy.data.objects['04_tunic']
if not PAR:
 for v in tunic.data.vertices:
  if v.co.z<43:v.co.z=43-(43-v.co.z)*.65
# New pieces use barycentric interpolation of source weights where flexible; no auto weights on entire model.
new=[]
def finish(o,name,material,rigid=None,support=None):
 o.name='V05_'+name
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(material)
 if o.type!='MESH':
  bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.convert(target='MESH');o=bpy.context.object;o.select_set(False)
 if rigid:
  g=o.vertex_groups.new(name=rigid);g.add(list(range(len(o.data.vertices))),1,'REPLACE')
 elif support:
  # nearest source triangle, inverse-distance interpolation, top three weights normalized
  src=support;sv=[src.matrix_world@v.co for v in src.data.vertices];src.data.calc_loop_triangles();tri=[list(t.vertices) for t in src.data.loop_triangles];tree=BVHTree.FromPolygons(sv,tri,all_triangles=True)
  names={g.index:g.name for g in src.vertex_groups}
  for v in o.data.vertices:
   p=o.matrix_world@v.co;hit,n,idx,d=tree.find_nearest(p);ids=tri[idx];ws={}
   ds=list(barycentric_transform(hit,*[sv[i] for i in ids],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))));ds=[max(0,w) for w in ds];total=sum(ds)
   for i,f in zip(ids,ds):
    for g in src.data.vertices[i].groups:ws[names[g.group]]=ws.get(names[g.group],0)+f/total*g.weight
   best=sorted(ws.items(),key=lambda x:-x[1])[:3];total=sum(w for _,w in best)
   for name,w in best:
    vg=o.vertex_groups.get(name) or o.vertex_groups.new(name=name);vg.add([v.index],w/total,'REPLACE')
 mod=o.modifiers.new('Source skeleton','ARMATURE');mod.object=rig;o['v05_part']='new geometry, rig weighted; Source export pending';new.append(o);return o

def curve(name,pts,r,material,rigid=None,support=tunic):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r;cu.bevel_resolution=1;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new(name,cu);col.objects.link(o);return finish(o,name,material,rigid,support)

def box(name,loc,dim,material,bone='ValveBiped.Bip01_Spine2',bevel=.05):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.dimensions=dim;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  b=o.modifiers.new('small edge bevel','BEVEL');b.width=bevel;b.segments=2;bpy.context.view_layer.objects.active=o;bpy.ops.object.modifier_apply(modifier=b.name)
 return finish(o,name,material,bone)
# Ray-project seams onto actual tunic front; fine steps avoid cloth intersections.
verts=[tunic.matrix_world@v.co for v in tunic.data.vertices];polys=[list(p.vertices) for p in tunic.data.polygons];tree=BVHTree.FromPolygons(verts,polys)
def front(x,z,off=.04):
 hit,n,i,d=tree.ray_cast(Vector((x,-40,z)),Vector((0,1,0)),80)
 if hit is None:raise RuntimeError(('front support missing',x,z))
 return (hit.x,hit.y-off,hit.z)
def line(name,coords,r,material):return curve(name,[front(x,z,.05) for x,z in coords],r,material)
# Concealed front closure, narrow well-supported piping on parade only.
hem=32.2 if PAR else 36.1
line('center_fly',[(.22,hem+i*(60-hem)/80) for i in range(81)],.023,dark)
if PAR:
 line('parade_fly_edge',[(-.12,hem+i*(60-hem)/80) for i in range(81)],.032,trim)
# Tailored welt pockets, no floating rectangular badge.
for side in [-1,1]:
 for z,w in [(53.7,3.2),(41.6,3.6)]:
  xs=[side*(2.1+i*w/24) for i in range(25)];line('welt_pocket',[(x,z+.1*(abs(x)-2.1)) for x in xs],.075,dark)
  line('welt_lower',[(x,z-.16+.1*(abs(x)-2.1)) for x in xs],.027,cloth)
# Minimal neutral identifier on upper chest, not invented rank or medal.
x,z=3.7,55.5;pos=front(x,z,.12)
box('woven_identifier',pos,(2.1,.10,.53),dark)
for i in range(3):box('identifier_bar',(pos[0]-.6+i*.32,pos[1]-.07,pos[2]),(.16,.045,.22),ink,bevel=.015)
# Collar seam runs along actual standing collar top, avoids generic floating torus.
# Use local cross-section of original topology as supported edge selection.
for side in [-1,1]:
 pts=[]
 for i in range(21):
  x=side*(.28+i*1.75/20);z=62.2+.15*(abs(x)/2)
  try:pts.append(front(x,z,.055))
  except RuntimeError:pass
 if len(pts)>2:curve('collar_edge',pts,.035,trim if PAR else dark)
# Cap circumferential narrow band follows original crown via BVH radial projection.
cv=[cap.matrix_world@v.co for v in cap.data.vertices];ct=BVHTree.FromPolygons(cv,[list(p.vertices) for p in cap.data.polygons])
def capring(z,radius,material):
 pts=[]
 for i in range(129):
  a=2*math.pi*i/128;origin=Vector((12*math.sin(a),12*math.cos(a),z));direction=Vector((-math.sin(a),-math.cos(a),0));hit,n,idx,d=ct.ray_cast(origin,direction,20)
  if hit is not None:pts.append(tuple(hit-direction*.045))
 if len(pts)>8:curve('cap_band_piping',pts,radius,material,'ValveBiped.Bip01_Head1',None)
capring(71.3,.035,trim if PAR else dark)
# New small abstract service lozenge attached directly to cap front, not historical insignia.
hit,n,idx,d=ct.ray_cast(Vector((0,-20,72.25)),Vector((0,1,0)),30)
if hit:
 badge=box('cap_neutral_service_device',(0,hit.y-.10,72.25),(.85,.18,.85),trim,'ValveBiped.Bip01_Head1',.12);badge.rotation_euler.y=math.pi/4
 box('cap_device_center',(0,hit.y-.215,72.25),(.25,.06,.25),blue,'ValveBiped.Bip01_Head1',.04)
# Parade cord replaced with supported short flat band, no elaborate braid.
if PAR:
 pts=[]
 for i in range(49):
  x=-3.0+i*6/48;z=70.8+.13*(x/3)**2
  hit,n,idx,d=ct.ray_cast(Vector((x,-20,z)),Vector((0,1,0)),30)
  if hit:pts.append((x,hit.y-.09,z))
 if pts:curve('parade_cap_strap',pts,.095,trim,'ValveBiped.Bip01_Head1',None)
 # Flat waist belt: cast outward from torso center so extended arms cannot be mistaken for waist.
 verts=[];n=128
 for z in [42.58,43.42]:
  for i in range(n):
   a=2*math.pi*i/n;v=Vector((math.sin(a),-math.cos(a),0));hit,normal,idx,d=tree.ray_cast(Vector((0,0,z)),v,15)
   if not hit:raise RuntimeError(('waist support missing',i,z))
   verts.append((hit.x+v.x*.12,hit.y+v.y*.12,z))
 faces=[(i,(i+1)%n,(i+1)%n+n,i+n) for i in range(n)]
 me=bpy.data.meshes.new('waist_belt');me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('waist_belt',me);col.objects.link(o)
 mod=o.modifiers.new('leather thickness','SOLIDIFY');mod.thickness=.10;mod.offset=0;bpy.context.view_layer.objects.active=o;o.select_set(True);bpy.ops.object.modifier_apply(modifier=mod.name);o.select_set(False)
 finish(o,'parade_waist_belt',black,support=tunic)
 p=front(0,43,.27);box('belt_rectangular_clasp',p,(1.6,.28,.85),trim,bevel=.12)
# Keep source weights and rest bones unchanged. Strip unused materials from file.
s['design_stage']='V05 office/parade working design, source officer tailoring; no GMod roundtrip'
s['design_role']=role;s['warning']='Neutral service device is proposed design, not established lore or rank.'
s.render.engine='CYCLES';s.cycles.samples=20;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100
cam=s.camera;cam.data.type='ORTHO'
for b in list(bpy.data.materials):
 if not b.users:bpy.data.materials.remove(b)
for im in bpy.data.images:
 if im.source=='FILE' and im.packed_file is None:
  try:im.pack()
  except:pass
# Set best default view before saving.
cam.location=(100,-240,85);cam.rotation_euler=(Vector((0,0,37))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=86
bpy.ops.wm.save_as_mainfile(filepath=str(O/(role+'.blend')))
report={'role':role,'new_meshes':len(new),'original_rig_bones':len(rig.data.bones),'new_vertices':sum(len(o.data.vertices) for o in new),'unweighted_new':sum(not v.groups for o in new for v in o.data.vertices),'note':'Flexible seams inherited nearest source triangle weights, hard devices rigid. Source compilation/animation intersections not yet verified.'}
(O/(role+'_report.json')).write_text(json.dumps(report,indent=2));print('V05_BUILD_READY',role,report,flush=True)
for suffix,pos,target,scale,res in [('front',(70,-240,84),(0,0,37),86,(720,1000)),('detail',(42,-180,78),(0,0,59),36,(900,1000)),('back',(-80,220,85),(0,0,37),86,(720,1000))]:
 cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x,s.render.resolution_y=res;s.render.filepath=str(O/(role+'_'+suffix+'.png'));bpy.ops.render.render(write_still=True);print('V05_RENDER',role,suffix,flush=True)
print('V05_COMPLETE',role,flush=True)
