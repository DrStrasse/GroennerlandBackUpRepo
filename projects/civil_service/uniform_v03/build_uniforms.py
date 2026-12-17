"""Actual male/female garment meshes, separate native rigs, first tailoring pass.
Not compiled or animation-approved. Original sources are never overwritten."""
from pathlib import Path
import bpy,bmesh,math,json,sys,os,hashlib
from mathutils import Vector,Matrix,Euler
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from smd_io_v26 import read_smd,weights,header
exec(compile((R/'preview_helpers.py').read_text(),'preview_helpers.py','exec'))
A=R/'assets';TRACE=json.loads((R/'references/state_symbol_trace_from_train.json').read_text());RECORDS=[]
CONFIG={'army':('Пехота','45524A','C5A13E',None),'fg':('Жандармерия','3D483F','A3232A','FG_LOGO.png'),'orpo':('Полиция Порядка','274834','599FCE','ORPO_LOGO.png'),'gestapo':('Гестапо','182027','23516B','GESTAPO_LOGO.png'),'komitet':('Комитет','182027','23516B','KOMITET_LOGO.png'),'party':('Партийная форма','242424','FFFFFF',None)}

def world(d):
 out={}
 def at(i):
  if i not in out:
   v=d['frames'][0][i];m=Euler(v[3:6],'XYZ').to_matrix().to_4x4();m.translation=Vector(v[:3]);p=d['nodes'][i][1];out[i]=at(p)@m if p>=0 else m
  return out[i]
 for i in d['nodes']:at(i)
 return {d['nodes'][i][0]:m for i,m in out.items()}

def cloth(name,col):
 m=solid(name,col,.86);p=m.node_tree.nodes.get('Principled BSDF');t=m.node_tree.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=32;t.inputs['Detail'].default_value=2;tc=m.node_tree.nodes.new('ShaderNodeTexCoord');m.node_tree.links.new(tc.outputs['Object'],t.inputs['Vector']);b=m.node_tree.nodes.new('ShaderNodeBump');b.inputs['Strength'].default_value=.13;b.inputs['Distance'].default_value=.003;m.node_tree.links.new(t.outputs['Fac'],b.inputs['Height']);m.node_tree.links.new(b.outputs['Normal'],p.inputs['Normal']);return m

def rig_from(d,name):
 W=world(d);arm=bpy.data.armatures.new(name);ob=bpy.data.objects.new(name,arm);bpy.context.collection.objects.link(ob);bpy.context.view_layer.objects.active=ob;ob.select_set(True);bpy.ops.object.mode_set(mode='EDIT')
 for i,(n,p) in d['nodes'].items():
  b=arm.edit_bones.new(n);b.matrix=W[n];b.length=.65
 for i,(n,p) in d['nodes'].items():
  if p>=0:arm.edit_bones[n].parent=arm.edit_bones[d['nodes'][p][0]]
 bpy.ops.object.mode_set(mode='OBJECT');ob.select_set(False);ob.show_in_front=True;return ob,W

def armature(o,rig):
 mod=o.modifiers.new('Native named skeleton','ARMATURE');mod.object=rig;o['export_model']=True

def smdmesh(file,name,matmap,rig,target,skirt=False):
 d=read_smd(file);src=world(d);trans={n:target[n]@m.inverted() for n,m in src.items() if n in target};vs=[];ns=[];uv=[];ws=[];fs=[];mats=[];mi=[]
 for mat,verts in d['triangles']:
  m=matmap(mat)
  if m not in mats:mats.append(m)
  face=[]
  for v in verts:
   p=Vector(tuple(map(float,v[1:4])));n=Vector(tuple(map(float,v[4:7])));pw=Vector();nw=Vector();w0={}
   for i,w in weights(v):
    bn=d['nodes'][i][0]
    if bn not in target:continue
    pw+=(trans[bn]@p)*w;nw+=(trans[bn].to_3x3()@n)*w;w0[bn]=w0.get(bn,0)+w
   if skirt and mat=='eve_skirt':
    # Lengthen ONLY the cloth panel to the approved longer skirt silhouette.
    pw.z=36.93-(36.93-pw.z)*(36.93-18.2)/(36.93-21.96)
   face.append(len(vs));vs.append(pw);ns.append(nw.normalized());uv.append(tuple(map(float,v[7:9])));ws.append(w0)
  fs.append(face);mi.append(mats.index(m))
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o)
 for m in mats:me.materials.append(m)
 layer=me.uv_layers.new()
 for l in me.loops:layer.data[l.index].uv=uv[l.vertex_index]
 for f,i in zip(me.polygons,mi):f.material_index=i;f.use_smooth=True
 me.normals_split_custom_set(ns)
 groups={n:o.vertex_groups.new(name=n) for n in target}
 for j,w in enumerate(ws):
  total=sum(w.values());assert total>0
  for n,v in w.items():groups[n].add([j],v/total,'REPLACE')
 armature(o,rig);o['source_file']=file.name;o['bind_conversion']='source/target matrices matched by bone name, not numeric ID';return o

def newmesh(name,vs,fs,mat,rig,weights_fn,uvs=None):
 me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();o=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(o);me.materials.append(mat);lay=me.uv_layers.new()
 for f in me.polygons:
  f.use_smooth=True
  for li in f.loop_indices:
   vi=me.loops[li].vertex_index;lay.data[li].uv=uvs[vi] if uvs else (me.vertices[vi].co.x/8+.5,me.vertices[vi].co.z/8)
 for v in me.vertices:
  w=weights_fn(v.co);total=sum(w.values());assert total>0
  for n,a in w.items():(o.vertex_groups.get(n) or o.vertex_groups.new(name=n)).add([v.index],a/total,'REPLACE')
 armature(o,rig);o['new_tailoring_mesh']=True;return o

TREE_OBJECTS={};TREE_TRIANGLES={}
def surface(o):
 me=o.data;me.calc_loop_triangles();tri=list(me.loop_triangles);tree=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(t.vertices) for t in tri],all_triangles=True);groups={g.index:g.name for g in o.vertex_groups}
 TREE_OBJECTS[id(tree)]=o
 def weight(p):
  hit=tree.find_nearest(p);t=tri[hit[2]];result={}
  # Stable inverse-distance interpolation on the nearest source triangle.
  ds=[1/max((me.vertices[i].co-p).length,.001)**2 for i in t.vertices];tot=sum(ds)
  for i,f in zip(t.vertices,ds):
   for g in me.vertices[i].groups:
    if g.weight>0:result[groups[g.group]]=result.get(groups[g.group],0)+g.weight*f/tot
  result=dict(sorted(result.items(),key=lambda x:-x[1])[:3]);return result
 return tree,weight

def projected_patch(name,x0,x1,z0,z1,mat,rig,tree,wf,offset=.045,nx=10,nz=3):
 vs=[];uv=[];fs=[]
 for j in range(nz+1):
  for i in range(nx+1):
   x=x0+(x1-x0)*i/nx;z=z0+(z1-z0)*j/nz;hit=tree.ray_cast(Vector((x,-25,z)),Vector((0,1,0)),50)
   if hit[0] is None:raise RuntimeError(('Missing garment surface',name,x,z))
   vs.append((x,hit[0].y-offset,z));uv.append((i/nx,j/nz))
 for j in range(nz):
  for i in range(nx):a=j*(nx+1)+i;fs.append((a,a+1,a+nx+2,a+nx+1))
 o=newmesh(name,vs,fs,mat,rig,wf,uv);so=o.modifiers.new('Cloth construction thickness','SOLIDIFY');so.thickness=.018;so.offset=0;return o

def button(name,x,z,mat,rig,tree,wf,r=.13):
 hit=tree.ray_cast(Vector((x,-25,z)),Vector((0,1,0)),50)
 if hit[0] is None:return
 y=hit[0].y-.07;vs=[];N=12
 for dy in [0,-.065]:
  for i in range(N):a=math.tau*i/N;vs.append((x+r*math.cos(a),y+dy,z+r*math.sin(a)))
 fs=[tuple(reversed(range(N))),tuple(range(N,2*N))]+[(i,(i+1)%N,(i+1)%N+N,i+N) for i in range(N)];newmesh(name,vs,fs,mat,rig,wf)

def sleeve_center(tree,guess,axis,front,u):
 # Intersect the garment with the sleeve station plane. Separate connected
 # section contours so an armpit/torso hit cannot drag the band towards the back.
 me=TREE_OBJECTS[id(tree)].data;me.calc_loop_triangles();points={};edges={}
 for t in TREE_TRIANGLES.get(id(tree),me.loop_triangles):
  ps=[me.vertices[i].co for i in t.vertices];ss=[(p-guess).dot(axis) for p in ps];cross=[]
  for k in range(3):
   q=(k+1)%3
   if ss[k]*ss[q]<0:
    p=ps[k].lerp(ps[q],ss[k]/(ss[k]-ss[q]));key=tuple(round(x,4) for x in p);points[key]=p;cross.append(key)
  if len(cross)==2 and cross[0]!=cross[1]:
   a,b=cross;edges.setdefault(a,set()).add(b);edges.setdefault(b,set()).add(a)
 seen=set();components=[]
 for key in edges:
  if key in seen:continue
  todo=[key];comp=[];seen.add(key)
  while todo:
   k=todo.pop();comp.append(points[k])
   for n in edges[k]:
    if n not in seen:seen.add(n);todo.append(n)
  if len(comp)>5:components.append(comp)
 assert components,'No sleeve cross section'
 def center(comp):
  fu=[(p-guess).dot(front) for p in comp];uu=[(p-guess).dot(u) for p in comp]
  return guess+front*((min(fu)+max(fu))/2)+u*((min(uu)+max(uu))/2)
 comp=min(components,key=lambda c:(center(c)-guess).length)
 cen=center(comp);assert (cen-guess).length<3,('Sleeve section too far',tuple(guess))
 return cen

def arm_wrap(name,top,bottom,mat,rig,W,tree,wf,side='R',texture=None,gov_restore=False):
 source=TREE_OBJECTS[id(tree)];me=source.data;me.calc_loop_triangles();arm_groups={g.index for g in source.vertex_groups if ('Bip01_'+side+'_UpperArm' in g.name or 'Bip01_'+side+'_Forearm' in g.name)}
 start=W['ValveBiped.Bip01_'+side+'_UpperArm'].translation;end=W['ValveBiped.Bip01_'+side+'_Forearm'].translation;ax=(end-start).normalized()
 def sleeve_triangle(t):
  cen=sum((me.vertices[i].co for i in t.vertices),Vector())/3;delta=cen-start;rad=delta-ax*delta.dot(ax)
  if gov_restore:
   influence=sum(sum(g.weight for g in me.vertices[i].groups if g.group in arm_groups) for i in t.vertices)/3
   return rad.length<3.5 and cen.x*start.x>0 and influence>.55
  return rad.length<4.0 and cen.x*start.x>0
 tris=[t for t in me.loop_triangles if sleeve_triangle(t)]
 tree=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(t.vertices) for t in tris],all_triangles=True);TREE_OBJECTS[id(tree)]=source;TREE_TRIANGLES[id(tree)]=tris
 a=W['ValveBiped.Bip01_'+side+'_UpperArm'].translation;e=W['ValveBiped.Bip01_'+side+'_Forearm'].translation;axis=(e-a).normalized();length=(e-a).length;front=Vector((0,-1,0));front=(front-axis*front.dot(axis)).normalized();u=axis.cross(front).normalized();vs=[];uv=[];fs=[]
 def clip(poly,dist,keep_positive):
  result=[]
  for j,p in enumerate(poly):
   q=poly[(j+1)%len(poly)];sp=(p-a).dot(axis)-dist;sq=(q-a).dot(axis)-dist;ip=sp>=-1e-7 if keep_positive else sp<=1e-7;iq=sq>=-1e-7 if keep_positive else sq<=1e-7
   if ip:result.append(p)
   if ip!=iq:result.append(p.lerp(q,sp/(sp-sq)))
  return result
 normals=[]
 from mathutils.geometry import barycentric_transform
 for t in tris:
  poly=[me.vertices[i].co.copy() for i in t.vertices];poly=clip(poly,length*top,True)
  if len(poly)<3:continue
  poly=clip(poly,length*bottom,False)
  if len(poly)<3:continue
  face=[]
  for p in poly:
   t0=(p-a).dot(axis);cen=a+axis*t0;dr=(p-cen).normalized();face.append(len(vs));vs.append(tuple(p+dr*.085));bw=barycentric_transform(p,*[me.vertices[i].co for i in t.vertices],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)));normals.append(sum((me.corner_normals[li].vector*w for li,w in zip(t.loops,bw)),Vector()).normalized());uv.append((math.atan2(dr.dot(u),dr.dot(front))/math.tau+.5,1-(t0/length-top)/(bottom-top)))
  fs.append(face)
 assert fs,'No clipped sleeve triangles'
 ob=newmesh(name,vs,fs,mat,rig,wf,uv);bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00002);seen=set();islands=[]
 for vv in bm.verts:
  if vv in seen:continue
  todo=[vv];seen.add(vv);island=[]
  while todo:
   v=todo.pop();island.append(v)
   for edge in v.link_edges:
    n=edge.other_vert(v)
    if n not in seen:seen.add(n);todo.append(n)
  islands.append(island)
 if len(islands)>1:
  main=max(islands,key=len);bmesh.ops.delete(bm,geom=[v for island in islands if island is not main for v in island],context='VERTS')
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update();so=ob.modifiers.new('Actual cloth band thickness','SOLIDIFY');so.thickness=.022;so.offset=-1
 center=a.lerp(e,(top+bottom)/2);us=[(v.co-center).dot(u) for v in ob.data.vertices];center+=u*((min(us)+max(us))/2);return ob,center,axis,front,u

def crest_on_band(band,center,axis,front,u,rig,wf,materials):
 tree=BVHTree.FromPolygons([v.co.copy() for v in band.data.vertices],[tuple(f.vertices) for f in band.data.polygons]);crop=TRACE['regions']['crest']['crop_px'];w,h=crop[2:];band_height=max(v.co.dot(axis) for v in band.data.vertices)-min(v.co.dot(axis) for v in band.data.vertices);scale=(band_height*.79)/(h-1);band['state_emblem_height_su']=band_height*.79;band['state_emblem_radial_direction']=list(front)
 for layer,key,depth,mat in [('silver','outer_relief',.035,materials[0]),('dark','dark_inlay',.045,materials[1])]:
  for j,poly in enumerate(TRACE['regions']['crest'][key]):
   vs=[];n=len(poly['vertices'])
   for off in [.014,depth]:
    for px,pz in poly['vertices']:
     flat=center+u*((px-(w-1)/2)*scale)-axis*(((h-1)/2-pz)*scale);hit=tree.ray_cast(flat+front*15,-front,30)
     assert hit[0] is not None,('state crest fit',j,px,pz)
     vs.append(tuple(hit[0]+front*off))
   fs=[]
   for a,b,c in poly['triangles']:fs.extend([(a,b,c),(a+n,c+n,b+n)])
   k=0
   for ring in poly['rings']:
    for i in range(len(ring)):a=k+i;b=k+(i+1)%len(ring);fs.append((a,b,b+n,a+n))
    k+=len(ring)
   newmesh('Exact_state_crest_'+layer+'_'+str(j),vs,fs,mat,rig,wf)

def original_crest_on_band(band,center,axis,front,u,rig,wf,materials):
 tree=BVHTree.FromPolygons([v.co.copy() for v in band.data.vertices],[tuple(f.vertices) for f in band.data.polygons]);crop=TRACE['regions']['crest']['crop_px'];w,h=crop[2:];scale=1.9/(h-1)
 for layer,key,depth,mat in [('silver','outer_relief',.035,materials[0]),('dark','dark_inlay',.045,materials[1])]:
  for j,poly in enumerate(TRACE['regions']['crest'][key]):
   vs=[];n=len(poly['vertices'])
   for off in [.014,depth]:
    for px,pz in poly['vertices']:
     flat=center+u*((px-(w-1)/2)*scale)-axis*(((h-1)/2-pz)*scale);hit=tree.ray_cast(flat+front*15,-front,30)
     assert hit[0] is not None,('state crest fit',j,px,pz)
     vs.append(tuple(hit[0]+front*off))
   fs=[]
   for a,b,c in poly['triangles']:fs.extend([(a,b,c),(a+n,c+n,b+n)])
   k=0
   for ring in poly['rings']:
    for i in range(len(ring)):a=k+i;b=k+(i+1)%len(ring);fs.append((a,b,b+n,a+n))
    k+=len(ring)
   newmesh('Exact_state_crest_'+layer+'_'+str(j),vs,fs,mat,rig,wf)

def restored_government_band(dept,rig,W,tree,wf):
 ident=ACTIVE['id'] if ACTIVE['sex']=='male' else 'male_04'
 file=R/'original_government_bands'/(ident+'_'+dept+'.smd')
 mat=solid('Restored_original_government_band_'+dept,'FFFFFF',.86)
 p=mat.node_tree.nodes.get('Principled BSDF');tx=mat.node_tree.nodes.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(R/'original_government_bands'/(dept+'.png')),check_existing=True);tx.image.alpha_mode='NONE';mat.node_tree.links.new(tx.outputs['Color'],p.inputs['Base Color'])
 band=smdmesh(file,'Restored_original_tall_RIGHT_government_band',lambda m:mat,rig,W)
 band['restored_from_verified_V35']=True;band['original_native_band_file']=file.name;band['source_design']='Original tall sleeve band to shoulder; original UV and art, not V02 short strip'
 # Male original geometry is preserved after native bind retargeting. Women
 # reuse its design/bind weights, with radial-only fitting to their sleeve.
 if ACTIVE['sex']=='female':
  # Preserve the complete original tall-band topology and UV. Fit a smooth
  # elliptical sleeve envelope, not independent rays that can hit the torso.
  a=W['ValveBiped.Bip01_R_UpperArm'].translation;e=W['ValveBiped.Bip01_R_Forearm'].translation;axis=(e-a).normalized();lateral=Vector((-1,0,0));lateral=(lateral-axis*lateral.dot(axis)).normalized();front=axis.cross(lateral).normalized()
  if front.y>0:front=-front
  original=[v.co.copy() for v in band.data.vertices];stations=[(p-a).dot(axis) for p in original];lo=min(stations);hi=max(stations);profiles=[];N=24
  for i in range(N+1):
   t=lo+(hi-lo)*i/N;cen=a+axis*t;hits=[]
   for dr in [lateral,front,-front]:
    hit=tree.ray_cast(cen+dr*3.5,-dr,3.5);r=(hit[0]-cen).dot(dr) if hit[0] is not None else 2.0;hits.append(max(1.25,min(2.8,r)))
   profiles.append([hits[0],(hits[1]+hits[2])/2,(hits[1]-hits[2])/2])
  for iteration in range(5):
   old=[v[:] for v in profiles]
   for i in range(1,N):profiles[i]=[(old[i-1][j]+2*old[i][j]+old[i+1][j])/4 for j in range(3)]
  for vert,p,t in zip(band.data.vertices,original,stations):
   q=max(0,min(N-1e-6,(t-lo)/(hi-lo)*N));i=int(q);f=q-i;rx,ry,cy=[profiles[i][j]*(1-f)+profiles[i+1][j]*f for j in range(3)];cen=a+axis*t;dr=p-cen;phi=math.atan2(dr.dot(front),dr.dot(lateral));vert.co=cen+lateral*((rx+.09)*math.cos(phi))+front*(cy+(ry+.09)*math.sin(phi))
   radial=vert.co-cen;dr=radial.normalized()
   if dr.dot(lateral)>-.3:
    hit=tree.ray_cast(cen+dr*7,-dr,7)
    if hit[0] is not None:
     rr=(hit[0]-cen).dot(dr)
     if 0<rr<4.5:vert.co=cen+dr*max(radial.length,rr+.10)
  bm=bmesh.new();bm.from_mesh(band.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00002);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(band.data);bm.free();band.data.normals_split_custom_set([(0,0,0)]*len(band.data.loops))
  for face in band.data.polygons:face.use_smooth=True
  band.data.update();band['female_adaptation']='Original tall band topology and exact UV; smooth elliptical radial sleeve fitting; native retargeted weights; axial stations retained'
 return band

def logo_material(file):
 m=solid('Exact_department_art_'+file,'FFFFFF',.8);nd=m.node_tree.nodes;tx=nd.new('ShaderNodeTexImage');tx.image=bpy.data.images.load(str(R/'references'/file),check_existing=True);p=nd.get('Principled BSDF');m.node_tree.links.new(tx.outputs['Color'],p.inputs['Base Color']);m.node_tree.links.new(tx.outputs['Alpha'],p.inputs['Alpha']);m.surface_render_method='DITHERED';return m

def department_badge(band,center,axis,front,u,mat,rig,wf):
 tree=BVHTree.FromPolygons([v.co.copy() for v in band.data.vertices],[tuple(f.vertices) for f in band.data.polygons]);NX=10;NZ=14
 vv=[v.co.copy() for v in band.data.vertices];amin=min(p.dot(axis) for p in vv);amax=max(p.dot(axis) for p in vv);mid=(amin+amax)/2;center+=axis*(mid-center.dot(axis));near=[p for p in vv if abs(p.dot(axis)-mid)<.2*(amax-amin)];near=near or vv;us=[(p-center).dot(u) for p in near];center+=u*((min(us)+max(us))/2)
 image=next(n.image for n in mat.node_tree.nodes if n.type=='TEX_IMAGE');aspect=image.size[0]/image.size[1];height=(amax-amin)*.68;width=min(1.9,height*aspect);height=width/aspect
 for shrink in [1,.92,.84,.76,.68]:
  vs=[];uv=[];fs=[];failed=False
  for j in range(NZ+1):
   for i in range(NX+1):
    flat=center+u*((i/NX-.5)*width*shrink)-axis*((.5-j/NZ)*height*shrink);hit=tree.ray_cast(flat+front*15,-front,30)
    if hit[0] is None:failed=True;break
    vs.append(tuple(hit[0]+front*.025));uv.append((i/NX,1-j/NZ))
   if failed:break
  if not failed:break
 assert not failed,('Department logo projection',ACTIVE['id'])
 for j in range(NZ):
  for i in range(NX):a=j*(NX+1)+i;fs.append((a,a+1,a+NX+2,a+NX+1))
 ob=newmesh('Exact_department_art_on_RIGHT_sleeve',vs,fs,mat,rig,wf,uv);ob['art_aspect_preserved']=True

def add_hat(sex,party,rig,W,clothmat):
 file=R/'cap/scenes'/(sex+('_party' if party else '_gov')+'_peaked_v12.blend')
 with bpy.data.libraries.load(str(file),link=False) as (src,dst):dst.objects=[n for n in src.objects if n.startswith(('original_component_','v12_cap_','v05_state_crest'))]
 headsrc=world(read_smd(A/('male04_head.smd' if sex=='male' else 'female01_head.smd')));T=W['ValveBiped.Bip01_Head1']@headsrc['ValveBiped.Bip01_Head1'].inverted()
 for ob in dst.objects:
  bpy.context.collection.objects.link(ob)
  for v in ob.data.vertices:v.co=T@v.co
  for slot in ob.material_slots:
   if slot.material and slot.material.name.startswith('original_cloth'):slot.material=clothmat
  ob.vertex_groups.clear();ob.vertex_groups.new(name='ValveBiped.Bip01_Head1').add(list(range(len(ob.data.vertices))),1,'REPLACE');armature(ob,rig);ob['is_hat']=True

def export_model(tag,rig,d):
 ids={n:i for i,(n,p) in d['nodes'].items()};dg=bpy.context.evaluated_depsgraph_get();path=R/'draft'/(tag+'.smd');facecount=0
 with path.open('w') as f:
  f.write('\n'.join(header(d))+'\ntriangles\n')
  for o in bpy.context.scene.objects:
   if o.type!='MESH' or not o.get('export_model'):continue
   ev=o.evaluated_get(dg);me=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg);me.calc_loop_triangles();uv=me.uv_layers.active;gn={g.index:g.name for g in o.vertex_groups}
   for t in me.loop_triangles:
    f.write(me.materials[t.material_index].name.replace(' ','_')+'\n');facecount+=1
    for vi,li in zip(t.vertices,t.loops):
     v=me.vertices[vi];p=o.matrix_world@v.co;n=(o.matrix_world.to_3x3()@me.corner_normals[li].vector).normalized();u=uv.data[li].uv if uv else (0,0);ww=[(ids[gn[g.group]],g.weight) for g in v.groups if gn[g.group] in ids and g.weight>1e-7];ww=sorted(ww,key=lambda p:-p[1])[:3];total=sum(w for i,w in ww);assert total>0
     f.write(str(ww[0][0])+' '+' '.join(f'{x:.6f}' for x in (*p,*n,*u))+' '+str(len(ww))+' '+' '.join(str(i)+' '+f'{w/total:.8f}' for i,w in ww)+'\n')
   ev.to_mesh_clear()
  f.write('end\n')
 import gzip,shutil
 with path.open('rb') as inp,gzip.open(str(path)+'.gz','wb',compresslevel=6) as out:shutil.copyfileobj(inp,out)
 path.unlink()
 return facecount

def build(sex,dept,lower='trousers',accent='A',bandstyle='band1'):
 party=dept=='party';tag=ACTIVE['id']+'_'+dept+'_'+lower+('_'+accent+'_'+bandstyle if party else '');dz=0 if sex=='male' else -2.88;label,col,ac,art=CONFIG[dept]
 scene((0,0,36),(21,-130,15),84,520,700);bpy.context.scene.name=tag;bpy.context.scene.cycles.samples=12;bpy.context.scene.cycles.use_denoising=False
 d=read_smd(R/ACTIVE['head']);rig,W=rig_from(d,sex+'_native_skeleton');cm=cloth(tag+'_cloth_'+col,col);dark=cloth(tag+'_collar',col if party else '1F2925');leather=solid(tag+'_shoe_leather','161817',.6);skin=solid(tag+'_skin','BDA18C',.76);buttonmat=solid(tag+'_buttons','FFFFFF' if party and accent=='A' else '373B3B' if party else 'B9BEB8',.36,.05 if party else .7);silver=solid(tag+'_emblem_silver','C7CBC9',.44,.6);black=solid(tag+'_emblem_inlay','151918',.7);red=cloth(tag+'_right_red_band','A3232A');green=cloth(tag+'_right_green_band','12883C')
 top=smdmesh(A/('male_tunic.smd' if sex=='male' else 'f_tunic_closed.smd'),'Tailored_tunic' if sex=='male' else 'Tailored_womens_jacket',lambda m:cm,rig,W);tree,wf=surface(top)
 bottomfile='male_trousers.smd' if sex=='male' else 'f_skirt_pumps.smd' if lower=='skirt' else 'f_pants.smd'
 low=smdmesh(A/bottomfile,'Skirt_knee_length' if lower=='skirt' else 'Trousers',lambda m:skin if lower=='skirt' and m=='skirt' else leather if m in ['footwear','shoes','eve_boots'] else cm,rig,W,skirt=lower=='skirt')
 hands=smdmesh(A/('male_hands.smd' if sex=='male' else 'f_hands_gloves.smd'),'Hands_gloves',lambda m:leather,rig,W)
 head=smdmesh(R/ACTIVE['head'],'Original_head_unremeshed',head_material,rig,W)
 add_hat(sex,party,rig,W,cm)
 if not party:
  smdmesh(A/('male_epaulette_0.smd' if sex=='male' else 'f_epaulette_0.smd'),'Original_blank_shoulderboards_no_invented_rank',lambda m:dark,rig,W)
 # Actual surface-fitted tailoring, not drawn lines or a recolour-only output.
 projected_patch('Raised_front_closure',-.15,.15,35.2+(.0 if sex=='male' else -.2),59+dz,cm,rig,tree,wf,.055,2,34)
 for side in [-1,1]:
  x=side*(2.95 if sex=='male' else 2.35);width=3.65 if sex=='male' else 3.15;upper=54.5+dz;lowerz=38.4 if sex=='male' else 35.5
 for i,z in enumerate([58.0,54.0,50.0,46.0,42.0,37.2]):button('Closure_button_'+str(i),0,z+dz,buttonmat,rig,tree,wf)
 # The two accepted white-accent treatments remain separate models.
 if party and accent=='B':
  for side in ['R','L']:
   a=W['ValveBiped.Bip01_'+side+'_Forearm'].translation;e=W['ValveBiped.Bip01_'+side+'_Hand'].translation;axis=(e-a).normalized();u=Vector((0,-1,0));u=(u-axis*u.dot(axis)).normalized();v=axis.cross(u);vs=[];fs=[]
   for j,t in enumerate([.78,.82]):
    cen=a.lerp(e,t)
    for k in range(49):
     dr=u*math.cos(math.tau*k/48)+v*math.sin(math.tau*k/48);hit=tree.ray_cast(cen,dr,7);assert hit[0] is not None;vs.append(tuple(hit[0]+dr*.05))
   for k in range(48):fs.append((k,k+1,k+50,k+49))
   newmesh('White_cuff_stripe_'+side,vs,fs,solid(tag+'_white_cuff_'+side,'FFFFFF',.8),rig,wf)
 if party:
  band,cen,axis,front,u=arm_wrap('RIGHT_arm_cloth_band',.42,.87,red,rig,W,tree,wf)
  if bandstyle=='band2':
   cen,outer,tangent=outer_mark_frame(band,cen,axis)
   crest_on_band(band,cen,axis,outer,tangent,rig,wf,(silver,black))
  else:
   original_crest_on_band(band,cen,axis,front,u,rig,wf,(silver,black))
  band['party_band_style']=bandstyle
 elif dept in ['fg','orpo','gestapo','komitet']:
  restored_government_band(dept,rig,W,tree,wf)
 # No claimed rank assignments or invented coats of arms.
 oblist=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('export_model')];unweighted=0;badweights=0
 for o in oblist:
  for v in o.data.vertices:
   ws=[g.weight for g in v.groups if g.weight>1e-7];unweighted+=not bool(ws);badweights+=bool(ws) and abs(sum(ws)-1)>1e-4
 assert unweighted==badweights==0,(tag,unweighted,badweights)
 triangles=export_modular(tag,rig,d)
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'scenes'/(tag+'.blend')),compress=True)
 
 if not os.environ.get('NO_RENDER'):
  bpy.context.scene.render.filepath=str(R/'visuals'/(tag+'_full.png'));bpy.ops.render.render(write_still=True)
 if os.environ.get('DETAIL_VIEWS') and party and accent=='A':
  cam=bpy.context.scene.camera;target=Vector((0,0,50+dz));cam.location=target+Vector((-35,-110,3));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=39;bpy.context.scene.render.resolution_x=1000;bpy.context.scene.render.resolution_y=1000;bpy.context.scene.render.filepath=str(R/'visuals'/(tag+'_tailoring.png'));bpy.ops.render.render(write_still=True)
 if party and bandstyle=='band2' and accent=='A' and lower=='trousers' and not os.environ.get('NO_RENDER'):
  cam=bpy.context.scene.camera;a0=W['ValveBiped.Bip01_R_UpperArm'].translation;e0=W['ValveBiped.Bip01_R_Forearm'].translation;target=a0.lerp(e0,.64);cam.location=target+Vector((-100,-18,8));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=17;bpy.context.scene.render.resolution_x=720;bpy.context.scene.render.resolution_y=720;bpy.context.scene.render.filepath=str(R/'visuals'/(tag+'_outer_shoulder.png'));bpy.ops.render.render(write_still=True)
 RECORDS.append({'id':tag,'label':label,'sex':sex,'lower':lower,'accent':accent if party else None,'cloth_srgb':col,'rig_bones':len(rig.data.bones),'native_rig_preserved_by_name':True,'source_garments':[top['source_file'],low['source_file']],'genuinely_new_tailoring_meshes':sum(bool(o.get('new_tailoring_mesh')) for o in oblist),'mesh_objects':len(oblist),'exported_triangles':triangles,'unweighted_vertices':unweighted,'bad_weight_sums':badweights,'party_no_epaulettes':party and not any('shoulderboard' in o.name for o in oblist),'right_band':party or dept in ['fg','orpo','gestapo','komitet'],'native_model':ACTIVE['id'],'breast_pockets_removed':True,'lower_horizontal_welts_removed':True,'party_band_style':bandstyle if party else None,'female_lower_slit_removed':sex=='female','state_emblem_position':('OUTER_RIGHT_UPPER_ARM' if bandstyle=='band2' else 'ORIGINAL_FRONT') if party else None,'status':'V03_SOURCE_PASS_NOT_GAME_ACCEPTED'});(R/'BUILD.json').write_text(json.dumps(RECORDS,ensure_ascii=False,indent=2));print('UNIFORM_BUILT',tag,flush=True)

# Called by build_roster.py with a concrete native-model record.
