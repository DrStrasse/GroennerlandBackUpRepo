"""V13 physical cap assembly and component-correct trouser/shoe materials. New copies only."""
import bpy,bmesh,math,json,hashlib,sys
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
R=Path(__file__).resolve().parents[1];O=R/'design/v13';O.mkdir(exist_ok=True)
args=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
tags=args or [f'{f}_{role}' for f in ['fg','orpo','army','sec'] for role in ['office','parade']]
for tag in tags:
 bpy.ops.wm.open_mainfile(filepath=str(R/f'design/v11/{tag}.blend'));s=bpy.context.scene;rig=bpy.data.objects['male_04_rig'];family,role=tag.split('_');par=role=='parade';report={'variant':tag,'source':'design/v11/'+tag+'.blend','changes':[],'not_compiled':True}
 for p in rig.pose.bones:p.rotation_euler=(0,0,0)
 bpy.context.view_layer.update()
 def sig(o):return hashlib.sha256(str([tuple(o.matrix_world@v.co) for v in o.data.vertices]).encode()).hexdigest()
 untouched={o.name:sig(o) for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith(('V07_CAP_','V08_CAP_','V11_'+family.upper()+'_trouser_piping_')) and o.name!='04_pants_slacks'}
 oldc=bpy.data.objects['V07_CAP_CROWN_AND_BAND'];cloth=oldc.material_slots[0].material;visor=bpy.data.objects['V07_CAP_VISOR_BLACK'];visorhash=sig(visor);oldmax=max((oldc.matrix_world@v.co).z for v in oldc.data.vertices)
 accent=bpy.data.materials.get('V11_'+tag+'_department_piping');assert accent
 for ob in list(bpy.data.objects):
  if ob.name.startswith(('V07_CAP_CROWN_AND_BAND','V07_CAP_FLAT_FRONT_STRAP','V07_CAP_STRAP_STUD_','V11_'+family.upper()+'_trouser_piping_')):bpy.data.objects.remove(ob,do_unlink=True)
 col=bpy.data.collections.new('V13_CAP_ASSEMBLY');s.collection.children.link(col);new=[]
 def mat(name,rgb,metal=0,rough=.8):
  m=bpy.data.materials.new('V13_'+tag+'_'+name);m.use_nodes=True;m.diffuse_color=(*rgb,1);p=m.node_tree.nodes.get('Principled BSDF');p.inputs['Base Color'].default_value=(*rgb,1);p.inputs['Metallic'].default_value=metal;p.inputs['Roughness'].default_value=rough;return m
 bandmat=mat('black_band',(.010,.014,.014),0,.9);leather=mat('black_leather',(.010,.013,.013),.01,.43);silver=mat('silver_cord',(.39,.43,.42),.74,.42);hardware=mat('satin_studs',(.30,.34,.33),.7,.38)
 def mesh(name,vs,fs,ma,uvs=None,bone='ValveBiped.Bip01_Head1'):
  me=bpy.data.meshes.new(name);me.from_pydata(vs,[],fs);me.update();me.materials.append(ma);uv=me.uv_layers.new(name='UVMap')
  for p in me.polygons:
   p.use_smooth=True
   for li in p.loop_indices:
    i=me.loops[li].vertex_index;uv.data[li].uv=uvs[i] if uvs else ((vs[i][0]+5)/10,(vs[i][1]+5)/10)
  ob=bpy.data.objects.new('V13_'+name,me);col.objects.link(ob)
  if bone:
   vg=ob.vertex_groups.new(name=bone);vg.add(list(range(len(vs))),1,'REPLACE');m=ob.modifiers.new('Rigid head attachment','ARMATURE');m.object=rig
  bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();new.append(ob);return ob
 def tube(name,points,r,ma,sides=6,closed=False):
  vs=[];uv=[];fs=[];points=[Vector(p) for p in points]
  if closed and (points[0]-points[-1]).length<1e-6:points.pop()
  N=len(points)
  for j,p in enumerate(points):
   tangent=(points[(j+1)%N]-points[(j-1)%N]).normalized() if closed else (points[min(N-1,j+1)]-points[max(0,j-1)]).normalized();ref=Vector((0,0,1))
   if abs(tangent.dot(ref))>.95:ref=Vector((0,1,0))
   u=tangent.cross(ref).normalized();v=tangent.cross(u).normalized()
   for k in range(sides):vs.append(tuple(p+r*(u*math.cos(k*2*math.pi/sides)+v*math.sin(k*2*math.pi/sides))));uv.append((j/max(1,N-1),k/sides))
  for j in range(N if closed else N-1):
   jj=(j+1)%N
   for k in range(sides):kk=(k+1)%sides;fs.append((j*sides+k,j*sides+kk,jj*sides+kk,jj*sides+k))
  if not closed:fs.extend([tuple(reversed(range(sides))),tuple((N-1)*sides+k for k in range(sides))])
  return mesh(name,vs,fs,ma,uv)
 # Structural black band is independent of the floppy crown, never selected by a global Z paint cut.
 RX,RY,CY=3.36,4.64,.55;BOTTOM,TOP=70.89,72.16;N=96
 def radial(a,off=0):
  p=Vector((RX*math.sin(a),CY-RY*math.cos(a),0));n=Vector((math.sin(a)/RX,-math.cos(a)/RY,0)).normalized();return p+n*off,n
 vs=[];uv=[];fs=[]
 for j,z in enumerate([BOTTOM,TOP]):
  for i in range(N):
   a=2*math.pi*i/N;p,n=radial(a);p.z=z;vs.append(tuple(p));uv.append((i/N,j))
 for i in range(N):k=(i+1)%N;fs.append((i,k,N+k,N+i))
 band=mesh('CAP_BAND',vs,fs,bandmat,uv)
 # Closed inner rim returns below the cloth overhang, so underside never inherits a broad department patch.
 vs=[];uv=[];fs=[];qs=[1,.94,.80,.62,.44,.25,.10]
 raw=[]
 for j,q in enumerate(qs):
  for i in range(N):
   a=2*math.pi*i/N;z=TOP+1.4*(1-q**1.4)+1.5*math.sin(math.pi*q)*math.cos(a);raw.append((4.35*q*math.sin(a),CY-4.80*q*math.cos(a),z));uv.append((.5+.5*q*math.sin(a),.5-.5*q*math.cos(a)))
 scale=(oldmax-TOP)/(max(p[2] for p in raw)-TOP);vs=[(x,y,TOP+(z-TOP)*scale) for x,y,z in raw]
 for j in range(len(qs)-1):
  for i in range(N):k=(i+1)%N;fs.append((j*N+i,j*N+k,(j+1)*N+k,(j+1)*N+i))
 center=len(vs);vs.append((0,CY,TOP+1.4*scale));uv.append((.5,.5))
 for i in range(N):fs.append(((len(qs)-1)*N+i,(len(qs)-1)*N+(i+1)%N,center))
 start=len(vs)
 for i in range(N):
  a=2*math.pi*i/N;p,n=radial(a,.008);p.z=TOP-.025;vs.append(tuple(p));uv.append((i/N,0))
 for i in range(N):k=(i+1)%N;fs.append((i,start+i,start+k,k))
 crown=mesh('CAP_CROWN',vs,fs,cloth,uv)
 # Narrow piping follows the true crown perimeter. All lower band remains black.
 tube('CAP_CROWN_PIPING',[(4.35*math.sin(2*math.pi*i/N),CY-4.8*math.cos(2*math.pi*i/N),TOP+.012) for i in range(N)],.024,accent,6,True)
 # A second, restrained seam on the top of the band, not a broad colored sheet.
 tube('CAP_BAND_TOP_PIPING',[tuple(radial(2*math.pi*i/N,.018)[0]+Vector((0,0,TOP-.045))) for i in range(N)],.018,accent,6,True)
 END=math.radians(96);M=120;strapz=71.36
 def path(a,z,off=.055):
  p,n=radial(a,off);p.z=z;return p,n
 if not par:
  # Real thick leather strap, with continuous front/back and edge returns, anchored at the temples.
  vs=[];uv=[];fs=[]
  for off in [.095,.035]:
   for z in [strapz-.18,strapz+.18]:
    for i in range(M+1):p,n=path(-END+2*END*i/M,z,off);vs.append(tuple(p));uv.append((i/M,(z-strapz+.18)/.36))
  L=2*(M+1)
  for i in range(M):
   a=i;b=i+1;c=i+M+2;d=i+M+1;fs.extend([(a,b,c,d),(a+L,d+L,c+L,b+L),(a,a+L,b+L,b),(d,c,c+L,d+L)])
  fs.extend([(0,M+1,M+1+L,L),(M,M+L,2*M+1+L,2*M+1)])
  mesh('CAP_LEATHER_STRAP',vs,fs,leather,uv)
  for side in [-1,1]:
   for da in [-.035,.035]:
    a=side*math.radians(76)+da;pts=[]
    for k in range(25):
     ph=2*math.pi*k/24;p,n=path(a,strapz+.205*math.sin(ph),.078+.052*math.cos(ph));pts.append(tuple(p))
    tube('CAP_LEATHER_KEEPER_'+str(side)+'_'+str(da),pts,.021,leather,5,True)
 else:
  # Two substantial multifilament cords. Geometry is a detail master, not a claimed final game LOD.
  for row,z in enumerate([71.235,71.485]):
   tube('CAP_CORD_CORE_'+str(row),[tuple(path(-END+2*END*i/M,z,.105)[0]) for i in range(M+1)],.065,silver,8)
   for strand in range(6):
    pts=[]
    for i in range(M+1):
     a=-END+2*END*i/M;phi=2*math.pi*(14*i/M+strand/6);p,n=path(a,z+.060*math.sin(phi),.105+.060*math.cos(phi));pts.append(tuple(p))
    tube('CAP_CORD_'+str(row)+'_'+str(strand),pts,.026,silver,5)
  for side in [-1,1]:
   for k in range(6):
    a=side*math.radians(77)+(k-2.5)*.015;pts=[]
    for i in range(25):
     ph=2*math.pi*i/24;p,n=path(a,strapz+.255*math.sin(ph),.10+.13*math.cos(ph));pts.append(tuple(p))
    tube('CAP_CORD_SLIDER_'+str(side)+'_'+str(k),pts,.025,silver,5,True)
 # Visible mounting studs at both temples, aligned normal to the ellipse rather than pointed upward.
 for side in [-1,1]:
  p,n=path(side*END,strapz,.11);bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=1,location=p);ob=bpy.context.object;ob.name='V13_CAP_SIDE_STUD_'+str(side);ob.scale=(.17,.17,.065);ob.rotation_euler=n.to_track_quat('Z','Y').to_euler();bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
  ob.data.materials.append(hardware)
  for p0 in ob.data.polygons:p0.use_smooth=True
  vg=ob.vertex_groups.new(name='ValveBiped.Bip01_Head1');vg.add(list(range(len(ob.data.vertices))),1,'REPLACE');mod=ob.modifiers.new('Rigid head attachment','ARMATURE');mod.object=rig
  for c in list(ob.users_collection):c.objects.unlink(ob)
  col.objects.link(ob);new.append(ob)
 # Preserve flat badge geometry and height; shift the complete pair only if required for the new support.
 trees=BVHTree.FromPolygons([v.co for ob in [crown,band] for v in ob.data.vertices],[] ) if False else None
 cvs=[crown.matrix_world@v.co for v in crown.data.vertices]+[band.matrix_world@v.co for v in band.data.vertices];cfs=[tuple(p.vertices) for p in crown.data.polygons]+[tuple(i+len(crown.data.vertices) for i in p.vertices) for p in band.data.polygons];tree=BVHTree.FromPolygons(cvs,cfs);shift=0
 badges=[bpy.data.objects[n] for n in ['V08_CAP_DEVICE_RIM','V08_CAP_DEVICE_ENAMEL']]
 for ob in badges:
  for v in ob.data.vertices:
   p=ob.matrix_world@v.co;hit,*_=tree.ray_cast(Vector((p.x,-20,p.z)),Vector((0,1,0)),40)
   if hit is not None:shift=min(shift,hit.y-.035-p.y)
 for ob in badges:ob.location.y+=shift
 report['badge_rigid_y_shift']=shift;report['badge_z_unchanged']=True;assert sig(visor)==visorhash
 # Pants and footwear: actual connected components, not centroid height.
 pants=bpy.data.objects['04_pants_slacks'];me=pants.data;adj={v.index:set() for v in me.vertices}
 for e in me.edges:a,b=e.vertices;adj[a].add(b);adj[b].add(a)
 unseen=set(adj);components=[]
 while unseen:
  stack=[unseen.pop()];ids=set()
  while stack:
   i=stack.pop();ids.add(i)
   for j in adj[i]&unseen:unseen.remove(j);stack.append(j)
  components.append(ids)
 assert sorted(map(len,components))==[114,114,389]
 clothids=max(components,key=len);bootids=set().union(*(ids for ids in components if ids!=clothids));clothmat=pants.material_slots[0].material;bootmat=pants.material_slots[1].material;changed=0
 for p in me.polygons:
  want=0 if all(i in clothids for i in p.vertices) else 1;changed+=p.material_index!=want;p.material_index=want
 report['pants']={'components_vertices':sorted(map(len,components)),'faces_reassigned':changed,'cloth_miscolored':sum(p.material_index!=0 for p in me.polygons if all(i in clothids for i in p.vertices)),'shoe_miscolored':sum(p.material_index!=1 for p in me.polygons if all(i in bootids for i in p.vertices)),'geometry_uv_weights_unchanged':True}
 # Rebuild stripe against CLOTH only; find its real hem, never cast against a boot surface.
 me.calc_loop_triangles();vs=[pants.matrix_world@v.co for v in me.vertices];ts=[tuple(t.vertices) for t in me.loop_triangles if all(i in clothids for i in t.vertices)];ptree=BVHTree.FromPolygons(vs,ts,all_triangles=True);names={g.index:g.name for g in pants.vertex_groups}
 def hit(side,y,z):return ptree.ray_cast(Vector((side*30,y,z)),Vector((-side,0,0)),30)[0]
 for side in [-1,1]:
  lo=next(z/100 for z in range(100,800) if all(hit(side,y,z/100) is not None for y in [-.09,.09]))+.06;vs2=[];fs=[];uv=[]
  for j in range(113):
   z=lo+(39-lo)*j/112
   for k,y in enumerate([-.09,.09]):
    h=hit(side,y,z);assert h is not None,(side,z);vs2.append(tuple(h+Vector((side*.035,0,0))));uv.append((k,j/112))
   if j:fs.append((2*j-2,2*j-1,2*j+1,2*j))
  ob=mesh('TROUSER_PIPING_'+str(side),vs2,fs,accent,uv,bone=None)
  for vert in ob.data.vertices:
   h,n,idx,d=ptree.find_nearest(vert.co);ids=ts[idx];b=barycentric_transform(h,*[vs[i] for i in ids],Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)));b=[max(0,w) for w in b];total=sum(b);ws={}
   for vi,f in zip(ids,b):
    for g in me.vertices[vi].groups:ws[names[g.group]]=ws.get(names[g.group],0)+g.weight*f/total
   best=[(n,w) for n,w in sorted(ws.items(),key=lambda p:-p[1])[:3] if w>1e-8];tot=sum(w for n,w in best)
   for n,w in best:(ob.vertex_groups.get(n) or ob.vertex_groups.new(name=n)).add([vert.index],w/tot,'REPLACE')
  mod=ob.modifiers.new('Source skeleton','ARMATURE');mod.object=rig;report.setdefault('stripe_hem_z',{})[str(side)]=lo
 assert all(sig(bpy.data.objects[n])==h for n,h in untouched.items())
 qa={'new_vertices':sum(len(ob.data.vertices) for ob in new),'new_triangles':0,'unweighted':0,'bad_weights':0,'zero_area':0,'missing_uv':[]}
 for ob in new:
  ob.data.calc_loop_triangles();qa['new_triangles']+=len(ob.data.loop_triangles);qa['zero_area']+=sum(t.area<1e-10 for t in ob.data.loop_triangles)
  if not ob.data.uv_layers:qa['missing_uv'].append(ob.name)
  for v in ob.data.vertices:
   ws=[g.weight for g in v.groups if g.weight>1e-7];qa['unweighted']+=not bool(ws);qa['bad_weights']+=bool(ws) and (len(ws)>3 or abs(sum(ws)-1)>1e-5)
 report['qa']=qa;report['crown_shape_sha256']=sig(crown);report['visor_shape_sha256']=sig(visor);report['crown_max_z']=max(v.co.z for v in crown.data.vertices);report['old_crown_max_z']=oldmax;report['new_band_z']=[BOTTOM,TOP];report['strap']='double multifilament silver cord with sliders' if par else 'thick leather strap with keepers';report['temple_studs_degrees']=96;report['non_target_geometry_unchanged']=True
 s['design_stage']='V13: component-correct pants/shoes, independent crown/black band, properly anchored strap/cord. Detail master; new Source export and final bake/LOD pending.'
 cam=s.camera;cam.data.type='ORTHO';cam.location=(75,-230,92);cam.rotation_euler=(Vector((0,0,37))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=86;s.render.resolution_x=850;s.render.resolution_y=1150
 bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/(tag+'.blend')),compress=True);(O/(tag+'_qa.json')).write_text(json.dumps(report,ensure_ascii=False,indent=2))
 s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.use_simplify=True;s.cycles.texture_limit='1024';s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG'
 shots=[('cap',(-85,-150,80),(0,-.1,71.8),12.5,1100,850),('feet',(18,-100,20),(0,-1.8,3.6),18,1100,750)]
 if family=='fg':
  shots.append(('cap_front',(0,-160,77.7),(0,-.3,71.8),11.8,1100,850))
  shots.append(('upper',(25,-160,80),(0,0,59),34,1100,1100))
  if par:shots.append(('cap_side',(150,-25,78),(0,0,71.8),12.8,1100,850))
 for name,pos,target,scale,w,h in shots:
  cam.location=pos;cam.rotation_euler=(Vector(target)-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=scale;s.render.resolution_x=w;s.render.resolution_y=h;s.render.filepath=str(O/(tag+'_'+name+'.png'));bpy.ops.render.render(write_still=True);print('V13_RENDER',tag,name,flush=True)
 print('V13_VARIANT_COMPLETE',tag,json.dumps(qa),flush=True)
print('V13_PIPELINE_COMPLETE',flush=True)
