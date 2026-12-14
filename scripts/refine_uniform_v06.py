import bpy,math,json,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
O=Path('/home/user/design/v06');O.mkdir(exist_ok=True)
role=Path(bpy.data.filepath).stem;PAR='parade' in role;s=bpy.context.scene
rig=bpy.data.objects['male_04_rig'];tunic=bpy.data.objects['04_tunic'];cap=bpy.data.objects['04_cap_black_male04']
# Work only in the loaded V05 copy; retain V05 files and all author sources untouched.
remove_prefix=('V05_woven_identifier','V05_identifier_bar','V05_parade_waist_belt','V05_belt_rectangular_clasp','V05_cap_neutral_service_device','V05_cap_device_center')
for o in list(bpy.data.objects):
 if o.name.startswith(remove_prefix) or o.name=='04_epaulette_0':bpy.data.objects.remove(o,do_unlink=True)
col=bpy.data.collections.new('V06_FITTED_DETAILS');s.collection.children.link(col)
def material(name,c,metal=0,rough=.6):
 m=bpy.data.materials.new('V06_'+name);m.use_nodes=True;m.diffuse_color=(*c,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*c,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
collar=material('collar_and_cuffs_graphite_green',(.018,.032,.026),0,.86)
boardmat=material('shoulder_board_woven',(.027,.045,.034),0,.83)
silver=material('satin_silver_hardware',(.32,.38,.36),.78,.38)
edgeink=material('office_tonal_piping',(.06,.09,.065),0,.86)
leather=material('black_leather_belt',(.009,.015,.013),.04,.51)
thread=material('belt_tonal_stitch',(.06,.075,.061),0,.9)
backing=material('ribbon_carrier_charcoal',(.012,.020,.017),0,.85)
ribbon_mats=[material('ribbon_slate_blue',(.06,.13,.16),0,.9),material('ribbon_grey_silver',(.33,.38,.33),0,.92),material('ribbon_muted_red',(.19,.035,.032),0,.9),material('ribbon_ochre',(.24,.17,.07),0,.92),material('ribbon_green',(.045,.09,.058),0,.9)]
# Correct color separation using the existing garment topology, not floating cuffs.
tunic.data=tunic.data.copy();tunic.data.materials.append(collar);collaridx=len(tunic.data.materials)-1
for p in tunic.data.polygons:
 pts=[tunic.data.vertices[i].co for i in p.vertices];c=sum(pts,Vector())/len(pts)
 iscollar=c.z>61.5 and abs(c.x)<3.1
 iscuff=False
 for side in ['L','R']:
  wrist=rig.data.bones[f'ValveBiped.Bip01_{side}_Hand'].head_local;elbow=rig.data.bones[f'ValveBiped.Bip01_{side}_Forearm'].head_local;axis=wrist-elbow
  t=(c-elbow).dot(axis)/axis.length_squared
  if t>.80 and (c-wrist).length<3.8:iscuff=True
 if iscollar or iscuff:p.material_index=collaridx
# Restore an intentional distinction between cap crown, dark band and leather visor.
cap.data=cap.data.copy();cap.data.materials.append(collar);bandidx=len(cap.data.materials)-1
for p in cap.data.polygons:
 c=sum((cap.data.vertices[i].co for i in p.vertices),Vector())/len(p.vertices)
 if p.material_index==0 and 69.3<c.z<71.6:p.material_index=bandidx
# Reduce plastic shine in inherited leather presentation.
for m in bpy.data.materials:
 if m.use_nodes and 'black_leather' in m.name:
  p=m.node_tree.nodes.get('Principled BSDF')
  if p:p.inputs['Roughness'].default_value=.48;p.inputs['Metallic'].default_value=.04

def bvh(o):
 o.data.calc_loop_triangles();vs=[o.matrix_world@v.co for v in o.data.vertices];ts=[list(t.vertices) for t in o.data.loop_triangles];return BVHTree.FromPolygons(vs,ts,all_triangles=True),vs,ts
tree,vs,tris=bvh(tunic);captree,_,_=bvh(cap)
def sample_front(x,z,support=tree):
 hit,n,i,d=support.ray_cast(Vector((x,-40,z)),Vector((0,1,0)),80)
 if hit is None:raise RuntimeError(('no front support',x,z))
 return hit

def weights(o,src=tunic,bone=None):
 o.vertex_groups.clear()
 if bone:
  assert bone in rig.data.bones
  g=o.vertex_groups.new(name=bone);g.add(list(range(len(o.data.vertices))),1,'REPLACE')
 else:
  names={g.index:g.name for g in src.vertex_groups}
  for v in o.data.vertices:
   hit,n,idx,d=tree.find_nearest(o.matrix_world@v.co);ids=tris[idx]
   bary=list(barycentric_transform(hit,*[vs[i] for i in ids],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1))));bary=[max(0,w) for w in bary];tot=sum(bary);ws={}
   for i,f in zip(ids,bary):
    for g in src.data.vertices[i].groups:ws[names[g.group]]=ws.get(names[g.group],0)+f/tot*g.weight
   best=[(n,w) for n,w in sorted(ws.items(),key=lambda p:-p[1])[:3] if w>1e-8];tot=sum(w for n,w in best)
   for n,w in best:
    g=o.vertex_groups.get(n) or o.vertex_groups.new(name=n);g.add([v.index],w/tot,'REPLACE')
 mod=o.modifiers.new('Original ValveBiped','ARMATURE');mod.object=rig
new=[]
def mesh(name,verts,faces,mat,bone=None,uv=None):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();o=bpy.data.objects.new('V06_'+name,me);col.objects.link(o);me.materials.append(mat)
 if uv is not None:
  layer=me.uv_layers.new(name='V06_Parametric')
  for p in me.polygons:
   for li in p.loop_indices:layer.data[li].uv=uv[me.loops[li].vertex_index]
 weights(o,bone=bone);new.append(o);o['design_stage']='V06 fitted, weighted working detail; Source validation pending';return o

def curve(name,pts,r,mat,bone=None):
 cu=bpy.data.curves.new(name,'CURVE');cu.dimensions='3D';cu.resolution_u=1;cu.bevel_depth=r;cu.bevel_resolution=1;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
 for p,co in zip(sp.points,pts):p.co=(*co,1)
 o=bpy.data.objects.new('V06_'+name,cu);col.objects.link(o);cu.materials.append(mat)
 bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o;bpy.ops.object.convert(target='MESH');o=bpy.context.object;o.select_set(False);weights(o,bone=bone);new.append(o);return o

def box(name,loc,dims,mat,bone,bevel=.04):
 bpy.ops.mesh.primitive_cube_add(size=1,location=loc);o=bpy.context.object;o.name='V06_'+name;o.dimensions=dims;bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 if bevel:
  b=o.modifiers.new('Small machined radii','BEVEL');b.width=min(bevel,min(dims)*.28);b.segments=2;bpy.ops.object.modifier_apply(modifier=b.name)
 for c in list(o.users_collection):c.objects.unlink(o)
 col.objects.link(o);o.data.materials.append(mat);weights(o,bone=bone);new.append(o);return o

# Slabs with dense front/back sampling: thickness preserved and all corners supported.
def patch(name,xf,zf,w,h,mat,offset=.08,depth=.04,bone='ValveBiped.Bip01_Spine4',support=tree,diamond=False):
 nx,nz=18,8;verts=[];uv=[]
 for layer in range(2):
  for j in range(nz+1):
   for i in range(nx+1):
    u=i/nx;v=j/nz;x=(u-.5)*w;z=(v-.5)*h
    if diamond:x,z=(x-z)/math.sqrt(2),(x+z)/math.sqrt(2)
    p=sample_front(x+xf,z+zf,support);p.y-=offset if layer==0 else offset-depth;verts.append(tuple(p));uv.append((u,v))
 N=(nx+1)*(nz+1);faces=[]
 for j in range(nz):
  for i in range(nx):
   a=j*(nx+1)+i;faces.extend([(a,a+1,a+nx+2,a+nx+1),(a+N+nx+1,a+N+nx+2,a+N+1,a+N)])
 boundary=list(range(nx+1))+[j*(nx+1)+nx for j in range(1,nz+1)]+[nz*(nx+1)+i for i in range(nx-1,-1,-1)]+[j*(nx+1) for j in range(nz-1,0,-1)]
 faces.extend((a,b,b+N,a+N) for a,b in zip(boundary,boundary[1:]+boundary[:1]))
 return mesh(name,verts,faces,mat,bone,uv)
# Service cap badge is now a thin fitted enamel device, not a floating rotated cube.
patch('cap_device_rim',0,72.25,.66,.66,silver,.065,.035,'ValveBiped.Bip01_Head1',captree,True)
patch('cap_device_enamel',0,72.25,.43,.43,ribbon_mats[0],.086,.018,'ValveBiped.Bip01_Head1',captree,True)

# Award placement sample: wearer LEFT (+X), centered over the real left welt pocket.
# Colors are an unassigned layout study, not invented named awards or a claimed rank.
rows=2 if PAR else 1;cellw=1.00;gap=.07;cellh=.33;rowgap=.09;totalw=3*cellw+2*gap;totalh=rows*cellh+(rows-1)*rowgap
xc=3.70;zbase=55.00
carrier=patch('ribbon_carrier_LEFT',xc,zbase+totalh/2,totalw+.12,totalh+.12,backing,.065,.035)
for row in range(rows):
 for cell in range(3):
  x=xc-totalw/2+cellw/2+cell*(cellw+gap);z=zbase+cellh/2+row*(cellh+rowgap)
  o=patch(f'ribbon_LEFT_r{row+1}_c{cell+1}',x,z,cellw,cellh,ribbon_mats[(row*3+cell)%len(ribbon_mats)],.118,.035)
  # Narrow woven stripes share the same fitted front surface, never separate hovering glyphs.
  for idx in [(cell+1)%5,(cell+3)%5]:o.data.materials.append(ribbon_mats[idx])
  for p in o.data.polygons:
   if p.normal.y<-.3:
    xlocal=sum(o.data.vertices[i].co.x for i in p.vertices)/len(p.vertices)-x
    if abs(xlocal)<.09:p.material_index=1
    elif .27<abs(xlocal)<.36:p.material_index=2

# Shoulder boards rebuilt on the actual garment shoulder, with no source floating hardware.
for side in [-1,1]:
 n=24;m=8;verts=[];uv=[]
 def shoulder(x,y,offset):
  hit,norm,idx,d=tree.ray_cast(Vector((x,y,85)),Vector((0,0,-1)),45)
  if hit is None:raise RuntimeError(('no shoulder support',x,y))
  return (hit.x,hit.y,hit.z+offset)
 for layer in range(2):
  for i in range(n+1):
   u=i/n;x=side*(3.65+4.85*u);half=.82*(1-.12*u)
   for j in range(m+1):
    v=j/m;y=1.83+(2*v-1)*half;verts.append(shoulder(x,y,.15 if layer==0 else .055));uv.append((u,v))
 N=(n+1)*(m+1);faces=[]
 for i in range(n):
  for j in range(m):
   a=i*(m+1)+j;f=(a,a+m+1,a+m+2,a+1);faces.extend([f,tuple(k+N for k in reversed(f))])
 edge=list(range(m+1))+[i*(m+1)+m for i in range(1,n+1)]+[n*(m+1)+j for j in range(m-1,-1,-1)]+[i*(m+1) for i in range(n-1,0,-1)]
 faces.extend((a,b,b+N,a+N) for a,b in zip(edge,edge[1:]+edge[:1]))
 o=mesh('shoulder_board_'+str(side),verts,faces,boardmat,None,uv)
 # Tonal office edging / restrained metal parade edging, seated on top surface.
 curve('shoulder_edge_'+str(side),[shoulder(verts[i][0],verts[i][1],.168) for i in edge+[edge[0]]],.028,silver if PAR else edgeink)
 x=side*4.05;y=1.83;p=shoulder(x,y,.22)
 bpy.ops.mesh.primitive_uv_sphere_add(segments=12,ring_count=6,radius=1,location=p);b=bpy.context.object;b.name='V06_shoulder_fastener_'+str(side);b.scale=(.18,.18,.075);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
 for c in list(b.users_collection):c.objects.unlink(b)
 col.objects.link(b);b.data.materials.append(silver);weights(b,bone='ValveBiped.Bip01_'+('L' if side==1 else 'R')+'_Clavicle');new.append(b)

belt_dims=None
if PAR:
 N=160;Z=6;lo,hi=41.95,44.05;verts=[];uv=[]
 def waist(a,z,offset):
  v=Vector((math.sin(a),-math.cos(a),0));hit,n,i,d=tree.ray_cast(Vector((0,0,z)),v,14)
  if hit is None:raise RuntimeError(('no torso waist support',a,z))
  return (hit.x+v.x*offset,hit.y+v.y*offset,z)
 for layer in range(2):
  for j in range(Z+1):
   for i in range(N):
    u=i/N;v=j/Z;verts.append(waist(u*2*math.pi,lo+v*(hi-lo),.25 if layer==0 else .075));uv.append((u,v))
 L=N*(Z+1);faces=[]
 for j in range(Z):
  for i in range(N):
   a=j*N+i;b=j*N+(i+1)%N;f=(a,b,b+N,a+N);faces.extend([f,tuple(v+L for v in reversed(f))])
 for j in [0,Z]:
  for i in range(N):a=j*N+i;b=j*N+(i+1)%N;faces.append((a,a+L,b+L,b) if j==0 else (b,b+L,a+L,a))
 belt=mesh('parade_belt_WIDE',verts,faces,leather,None,uv)
 for p in belt.data.polygons:p.use_smooth=True
 for z in [lo+.15,hi-.15]:curve('belt_edge_stitch',[waist(i*2*math.pi/N,z,.265) for i in range(N+1)],.016,thread)
 belttree,_,_=bvh(belt);p=sample_front(0,43,belttree)
 # Tangential buckle, broad enough for the new 5 cm-class belt, no oversized floating plate.
 box('buckle_satin_frame',(p.x,p.y-.15,p.z),(2.70,.30,1.64),silver,'ValveBiped.Bip01_Spine',.12)
 box('buckle_recess',(p.x,p.y-.312,p.z),(2.22,.045,1.17),leather,'ValveBiped.Bip01_Spine',.015)
 b=box('buckle_neutral_device',(p.x,p.y-.35,p.z),(.48,.045,.48),silver,'ValveBiped.Bip01_Spine',.012);b.rotation_euler.y=math.pi/4
 # Keepers are shaped around the belt instead of stuck to empty space.
 for x in [-2.1,2.1]:
  pts=[]
  for j in range(25):
   z=lo+.08+j*(hi-lo-.16)/24;h=sample_front(x,z,belttree);pts.append((x,h.y-.045,z))
  curve('belt_keeper',pts,.055,leather)
 belt_dims={'old_height_units':.84,'new_height_units':hi-lo,'ratio':(hi-lo)/.84,'buckle_width_units':2.70,'buckle_height_units':1.64}
# Technical cleanup is restricted to newly made details.
for o in new:
 if o.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.0000005);bmesh.ops.dissolve_degenerate(bm,dist=.000001,edges=list(bm.edges));bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(o.data);bm.free();o.data.update()
# Match existing V05 material proportions but preserve new separate detail colors.
s['design_stage']='V06 human office/parade: placement, color separation, fitted award-layout samples, wide belt.'
s['ribbon_notice']='Unassigned sample ribbon colors/layout only; not canonical awards or assigned rank.'
s['source_status']='Author original rig/rest/hierarchy preserved; no Source/GMod runtime validation.'
# Pack only used resources; never store credentials or workbench scripts in the model.
used={sl.material for o in bpy.data.objects if o.type=='MESH' for sl in o.material_slots if sl.material}
for m in list(bpy.data.materials):
 if m not in used:bpy.data.materials.remove(m,do_unlink=True)
images={n.image for m in used if m.use_nodes for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image}
for im in list(bpy.data.images):
 if im not in images:bpy.data.images.remove(im,do_unlink=True)
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0
bpy.ops.wm.save_as_mainfile(filepath=str(O/(role+'.blend')),compress=True)
report={'role':role,'new_meshes':len(new),'belt':belt_dims,'ribbons':{'wearer_side':'LEFT; +X source coordinates','center_x':xc,'width':totalw,'bottom_z':zbase,'top_z':zbase+totalh,'rows':rows,'meaning':'Unassigned placement/color study only'},'materials':'Separate matte cloth, collar/cuffs, shoulder fields, ribbon cloth, leather, satin hardware.'}
(O/(role+'_changes.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2));print('V06_REFINED',json.dumps(report),flush=True)
