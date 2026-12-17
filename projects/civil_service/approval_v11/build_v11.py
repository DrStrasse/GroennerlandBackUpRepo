"""V11: restore V09 inclination, translate vertically without rotation; retain physical joint.
Self-contained Blender preview source, no production installation."""
from pathlib import Path
import bpy,bmesh,math,json,os,sys
from mathutils import Vector
ROOT=Path(__file__).resolve().parent
exec(compile((ROOT/'preview_helpers.py').read_text(),'preview_helpers.py','exec'))
TAU=math.tau;A=ROOT/'assets';N=96

def mesh(name,verts,faces,mat,smooth=True):
 me=bpy.data.meshes.new(name);me.from_pydata(verts,[],faces);me.update();ob=bpy.data.objects.new(name,me);bpy.context.collection.objects.link(ob);me.materials.append(mat)
 for p in me.polygons:p.use_smooth=smooth
 # Actual UV coordinates, generated consistently in source units; detailed garment atlas remains pending.
 uv=me.uv_layers.new()
 for l in me.loops:
  p=me.vertices[l.vertex_index].co;uv.data[l.index].uv=(p.x/8+.5,p.y/10+.5)
 bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update();ob['is_hat']=True
 return ob

def tube(name,points,mat,r=.009,closed=False):
 pts=[Vector(p) for p in points];vs=[];fs=[];k=4
 for i,p in enumerate(pts):
  d=(pts[(i+1)%len(pts)]-pts[i-1]) if closed else pts[min(i+1,len(pts)-1)]-pts[max(0,i-1)];d.normalize();u=d.cross(Vector((0,0,1)))
  if u.length<1e-6:u=d.cross(Vector((1,0,0)))
  u.normalize();v=d.cross(u).normalized()
  vs.extend(tuple(p+r*(u*math.cos(TAU*j/k)+v*math.sin(TAU*j/k))) for j in range(k))
 for i in range(len(pts) if closed else len(pts)-1):
  for j in range(k):fs.append((i*k+j,i*k+(j+1)%k,((i+1)%len(pts))*k+(j+1)%k,((i+1)%len(pts))*k+j))
 if not closed:fs.extend([tuple(reversed(range(k))),tuple((len(pts)-1)*k+j for j in range(k))])
 return mesh(name,vs,fs,mat)

def stitched(name,pts,mat,r=.005):
 # One mesh per row; alternating tiny two-point stitches rather than hundreds of scene objects.
 verts=[];faces=[]
 for i in range(0,len(pts)-1,2):
  a=Vector(pts[i]);b=Vector(pts[i+1]);d=(b-a).normalized();u=d.cross(Vector((0,0,1)))
  if u.length<1e-7:u=d.cross(Vector((1,0,0)))
  u.normalize();v=d.cross(u);off=len(verts)
  for p in [a,b]:verts.extend(tuple(p+r*(u*math.cos(TAU*j/3)+v*math.sin(TAU*j/3))) for j in range(3))
  faces.extend((off+j,off+(j+1)%3,off+3+(j+1)%3,off+3+j) for j in range(3))
 return mesh(name,verts,faces,mat)

COMP=json.loads((ROOT/'peaked_components.json').read_text());TRACE=json.loads((ROOT/'references/state_symbol_trace_from_train.json').read_text())

def mount_badge(crown,sex):
 from mathutils.bvhtree import BVHTree
 tree=BVHTree.FromPolygons([v.co.copy() for v in crown.data.vertices],[tuple(p.vertices) for p in crown.data.polygons])
 dz=0 if sex=='male' else -2.88;crop=TRACE['regions']['crest']['crop_px'];w,h=crop[2:];scale=(3.2/2.54)/(h-1);created=[]
 for layer,key,depth,col in [('silver','outer_relief',.047,'C7CBC9'),('dark','dark_inlay',.064,'151918')]:
  mat=solid('v05_state_crest_'+layer,col,.46,.58 if layer=='silver' else .12)
  for no,poly in enumerate(TRACE['regions']['crest'][key]):
   n=len(poly['vertices']);vs=[]
   for off in [.010,depth]:
    for px,pz in poly['vertices']:
     x=(px-(w-1)/2)*scale;z=72.15+dz+((h-1)/2-pz)*scale
     hit=tree.ray_cast(Vector((x,-20,z)),Vector((0,1,0)),40)
     assert hit[0] is not None,(sex,x,z)
     vs.append((x,hit[0].y-off,z))
   faces=[]
   for a,b,c in poly['triangles']:faces.extend([(a,b,c),(c+n,b+n,a+n)])
   k=0
   for ring in poly['rings']:
    m=len(ring)
    for j in range(m):a=k+j;b=k+(j+1)%m;faces.append((a,b,b+n,a+n))
    k+=m
   ob=mesh('v05_state_crest_'+layer+'_'+str(no),vs,faces,mat,False);created.append(ob.name)
 return {'height_cm':3.2,'original_diamond_removed':True,'state_symbol_source_sha256':TRACE['sha256'],'source':'Exact crest contours/holes used on train, no letters, no backing plaque','created':created}

def corrected_visor(sex):
 sx=1 if sex=='male' else 1.025;sy=1 if sex=='male' else 1.12;dz=0 if sex=='male' else -2.88;NU=96;NV=14
 from mathutils.bvhtree import BVHTree
 head=next(o for o in bpy.context.scene.objects if o.type=='MESH' and not o.get('is_hat'));ht=BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices],[tuple(p.vertices) for p in head.data.polygons]);vs=[];fs=[]
 for j in range(NV+1):
  v=j/NV
  for i in range(NU+1):
   q=2*i/NU-1;k=math.sqrt(max(0,1-q*q));x=(-.04+3.14*q)*sx;root=(-.762-3.45*k)*sy;tip=(-.762-4.779*k)*sy;y=root*(1-v)+tip*v;z=70.28+.684*k-1.551*k*v+dz+.20*(1-v)**2
   if sex=='female':
    r=math.hypot(x,y+.45);d=Vector((x/r,(y+.45)/r,0));hit=ht.ray_cast(Vector((d.x*15,-.45+d.y*15,z)),-d,30)
    if hit[0] is not None:
     need=math.hypot(hit[0].x,hit[0].y+.45)+.18
     if r<need:x=d.x*need;y=-.45+d.y*need
   y-=.16*(1-v)**2*k
   # A rigid vertical displacement of the V09 sheet, never a rotation.
   z-=.08
   # Only two hidden attachment rows are fitted back into the old shell.
   w=max(0,1-j/2)**3
   y+=.22*k*w;z+=(.10*k-.20*(1-k)**2)*w;x+=.26*q*(1-k)**3*w
   vs.append((x,y,z))
 for j in range(NV):
  for i in range(NU):a=j*(NU+1)+i;fs.append((a,a+1,a+NU+2,a+NU+1))
 ob=mesh('v09_corrected_original_visor',vs,fs,solid('uniform_visor_material','161817',.67,grain=True));ob['original_component_id']=1
 bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bmesh.ops.dissolve_degenerate(bm,edges=list(bm.edges),dist=.00001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(ob.data);bm.free();ob.data.update()
 if sex=='female':su=ob.modifiers.new('Smooth visor','SUBSURF');su.levels=1;su.render_levels=1
 so=ob.modifiers.new('Original visor core thickness','SOLIDIFY');so.thickness=.070;so.offset=-1
 be=ob.modifiers.new('Visor edge rounding','BEVEL');be.width=.018;be.segments=3
 return ob


def original_part(sex,row,mat):
 data=read_smd(A/(sex+'_peaked_v01.smd'));vs=[];fs=[];ns=[];uvs=[]
 for fi in row['face_indices']:
  face=[]
  for v in data['triangles'][fi][1]:
   face.append(len(vs));vs.append(tuple(map(float,v[1:4])));ns.append(tuple(map(float,v[4:7])));uvs.append(tuple(map(float,v[7:9])))
  fs.append(face)
 me=bpy.data.meshes.new('original_component_'+str(row['id']));me.from_pydata(vs,[],fs);me.update();me.materials.append(mat);uv=me.uv_layers.new()
 for l in me.loops:uv.data[l.index].uv=uvs[l.vertex_index]
 for p in me.polygons:p.use_smooth=True
 me.normals_split_custom_set(ns);ob=bpy.data.objects.new(me.name,me);bpy.context.collection.objects.link(ob);ob['is_hat']=True;ob['original_component_id']=row['id'];return ob

def fuse_visor(obs):
 shell=obs[0];visor=obs[1]
 normal_source=shell.copy();normal_source.data=shell.data.copy();bpy.context.collection.objects.link(normal_source)
 for ob in [shell,visor]:
  bpy.context.view_layer.objects.active=ob
  for mod in list(ob.modifiers):bpy.ops.object.modifier_apply(modifier=mod.name)
  bm=bmesh.new();bm.from_mesh(ob.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));
  bmesh.ops.triangulate(bm,faces=list(bm.faces))
  print('PRE_UNION',ob.name,bm.calc_volume(signed=True),len(bm.verts),flush=True)
  if bm.calc_volume(signed=True)<0:bmesh.ops.reverse_faces(bm,faces=list(bm.faces))
  bm.to_mesh(ob.data);bm.free();ob.data.update()
 from mathutils.bvhtree import BVHTree
 visor_tree=BVHTree.FromPolygons([v.co.copy() for v in visor.data.vertices],[tuple(p.vertices) for p in visor.data.polygons])
 bpy.context.view_layer.objects.active=shell
 # Local manifold solid union: intersection edges become shared topology, not just one object.
 for m in visor.data.materials:
  if m.name not in shell.data.materials:shell.data.materials.append(m)
 mod=shell.modifiers.new('Visor sewn into original cap shell','BOOLEAN');mod.operation='UNION';mod.solver='MANIFOLD';mod.object=visor
 bpy.ops.object.modifier_apply(modifier=mod.name)
 shell.name='v11_original_cap_with_welded_visor';shell['visor_physically_unioned']=True

 # Local mating-edge retopology. The original band below the strap meets the
 # visor on the visor's actual surface; no exposed floating lip is retained.
 import numpy as np
 strap=obs[9];bm=bmesh.new();bm.from_mesh(strap.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.00001);bm.normal_update()
 bottom=set(v for f in bm.faces if f.normal.z<-.8 for v in f.verts);bins={}
 for v in bottom:
  ang=math.atan2(v.co.x,-v.co.y);key=round(ang/.04)
  if key not in bins or v.co.z<bins[key][1]:bins[key]=(ang,v.co.z)
 pts=sorted(bins.values());coef=np.polyfit([p[0] for p in pts],[p[1] for p in pts],8);bm.free()
 def scalar(co):return co.z-float(np.polyval(coef,math.atan2(co.x,-co.y)))-.06
 dark=next(i for i,m in enumerate(shell.data.materials) if m.name.startswith('uniform_visor_material'))
 # Triangulate union n-gons BEFORE splitting/material classification so a
 # low centroid cannot recolour an entire high side-band polygon.
 bm=bmesh.new();bm.from_mesh(shell.data);bmesh.ops.triangulate(bm,faces=list(bm.faces));bm.normal_update();cutset=set()
 for e in list(bm.edges):
  a,b=e.verts
  if min(a.co.y,b.co.y)>.02:continue
  fa,fb=scalar(a.co),scalar(b.co)
  if fa*fb<0:
   en,v=bmesh.utils.edge_split(e,a,fa/(fa-fb));cutset.add(v)
 for f in list(bm.faces):
  cut=[v for v in f.verts if v in cutset]
  if len(cut)==2:
   bmesh.ops.connect_verts(bm,verts=cut,check_degenerate=True)
 bm.normal_update();polish=set()
 for f in bm.faces:
  c=f.calc_center_median()
  if c.y<-.65 and scalar(c)<0:
   was_cloth=f.material_index!=dark;f.material_index=dark;d=Vector((c.x,c.y,0))
   if was_cloth and d.length and f.normal.dot(d.normalized())>.15:polish.update(v for v in f.verts if scalar(v.co)<.005)
 moved=0
 for v in polish:
  p=v.co;d=Vector((p.x,p.y,0)).normalized();hit=visor_tree.ray_cast(Vector((d.x*15,d.y*15,p.z)),-d,30)
  if hit[0] is not None and (hit[0]-p).length<.40:
   v.co=hit[0];moved+=1
 bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(shell.data);bm.free();shell.data.update();shell['local_joint_vertices_fitted']=moved

 bm=bmesh.new();bm.from_mesh(shell.data);bmesh.ops.remove_doubles(bm,verts=list(bm.verts),dist=.000001);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(shell.data);bm.free();shell.data.update()
 # Copy normals PER LOOP/material, never through a vertex-group that also
 # changes cloth-side loops sharing the seam. This preserves the side fitting.
 from mathutils.geometry import barycentric_transform
 def sampler(ob):
  me=ob.data;me.calc_loop_triangles();tris=list(me.loop_triangles);tree=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],[tuple(t.vertices) for t in tris],all_triangles=True);cache={}
  def at(vi):
   if vi in cache:return cache[vi]
   p=shell.data.vertices[vi].co;hit=tree.find_nearest(p)
   if hit[0] is None:return Vector((0,0,1))
   tri=tris[hit[2]];a,b,c=[me.vertices[v].co for v in tri.vertices];na,nb,nc=[me.corner_normals[l].vector for l in tri.loops]
   n=barycentric_transform(hit[0],a,b,c,na,nb,nc)
   if n.length<.01:n=tri.normal.copy()
   n.normalize();cache[vi]=n;return n
  return at
 base=shell.modifiers.new('Preserve original cloth corner normals','DATA_TRANSFER');base.object=normal_source;base.use_loop_data=True;base.data_types_loops={'CUSTOM_NORMAL'};base.loop_mapping='POLYINTERP_NEAREST';bpy.ops.object.modifier_apply(modifier=base.name)
 visornorm=sampler(visor);normals=[n.vector.copy() for n in shell.data.corner_normals]
 for f in shell.data.polygons:
  if f.material_index!=dark:continue
  for li in f.loop_indices:normals[li]=visornorm(shell.data.loops[li].vertex_index)
 shell.data.normals_split_custom_set(normals)
 bpy.data.objects.remove(normal_source,do_unlink=True);bpy.data.objects.remove(visor,do_unlink=True)
 # Count actual connected components and manifold edges after union.
 bm=bmesh.new();bm.from_mesh(shell.data);todo=set(bm.verts);sizes=[]
 while todo:
  stack=[todo.pop()];n=0
  while stack:
   v=stack.pop();n+=1
   for e in v.link_edges:
    w=e.other_vert(v)
    if w in todo:todo.remove(w);stack.append(w)
  sizes.append(n)
 qa={'union_components':len(sizes),'component_vertex_counts':sorted(sizes,reverse=True),'boundary_edges':sum(e.is_boundary for e in bm.edges),'nonmanifold_edges':sum(not e.is_manifold for e in bm.edges),'vertices':len(bm.verts),'faces':len(bm.faces)};bm.free();print('UNION_QA',qa,flush=True);return qa

def original_peaked(sex,party):
 cloth=solid('original_cloth_black_242424' if party else 'original_cloth_gov_olive','242424' if party else '2E3829',.91,grain=True)
 visor=solid('correct_entire_original_visor','161817',.67,grain=True);metal=solid('existing_gov_diamond_metal','7A817D',.43,.65)
 obs={}
 for row in COMP[sex]:
  i=row['id']
  if party and i in [2,3]:continue
  mat=visor if i==1 else metal if i in [2,3,10,11] else cloth
  obs[i]=corrected_visor(sex) if i==1 else original_part(sex,row,mat)
 badge=mount_badge(obs[0],sex) if party else None
 unionqa=fuse_visor(obs)
 assert unionqa['union_components']==1 and unionqa['boundary_edges']==0 and unionqa['nonmanifold_edges']==0,unionqa
 return {'sex':sex,'party':party,'construction':'V09 visor inclination restored: rigid vertical translation only on visible sheet; only hidden attachment rows and local seam fitted; existing cap retained','original_component_ids':list(obs),'entire_visor_uses_one_material':True,'visor_vertical_translation_source_units':-.08,'visible_visor_rotation_degrees':0,'inclination_reference':'V09','geometry_scope':['V09 visor restored and shifted vertically','hidden attachment rows','restricted local front mating edge'],'rest_of_original_cap_not_redesigned':True,'decorative_parts_added':0,'visor_joint_qa':unionqa,'authorized_party_badge':badge}

records=[]
for sex in ['male','female']:
 for party in [False,True]:
  if os.environ.get('SEX_ONLY') and os.environ['SEX_ONLY']!=sex:continue
  if os.environ.get('PARTY_ONLY') and not party:continue
  if os.environ.get('GOV_ONLY') and party:continue
  dz=0 if sex=='male' else -2.88;name=sex+('_party_peaked_v11' if party else '_gov_peaked_v11');head=A/('male04_head.smd' if sex=='male' else 'female01_head.smd')
  scene((0,-1.5,69.6+dz),(18,-43,12),19.5,950,950);bpy.context.scene.cycles.samples=24;import_smd(head);row=original_peaked(sex,party);save_hat_sources(sex,'party_peaked_v11' if party else 'gov_peaked_v11',head)
  cam=bpy.context.scene.camera;target=Vector((0,-1.5,69.6+dz))
  angles=[('threequarter',(18,-43,12)),('side',(44,-.5,5)),('front',(0,-45,4)),('rear',(18,42,9)),('joint_left',(-22,-32,1)),('joint_right',(22,-32,1))]
  if os.environ.get('TEST_ONLY'):angles=[('joint_left',(-22,-32,1)),('joint_right',(22,-32,1))]
  for label,ofs in angles:
   if os.environ.get('ONE_VIEW') and label!=os.environ['ONE_VIEW']:continue
   viewtarget=Vector((0,1.0,71.2+dz)) if label=='rear' else Vector((0,-2,70.8+dz)) if label.startswith('joint') else target;cam.data.ortho_scale=12.5 if label=='rear' else 9.5 if label.startswith('joint') else 19.5
   cam.location=viewtarget+Vector(ofs);cam.rotation_euler=(viewtarget-cam.location).to_track_quat('-Z','Y').to_euler();render(name+'_'+label)
  if party and not os.environ.get('TEST_ONLY'):
   target=Vector((0,-3.5,72+dz));cam.location=target+Vector((0,-40,1));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=10.5;render(name+'_badge_detail')
  bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'scenes'/(name+'.blend')),compress=True);records.append(row)
(ROOT/'BUILD.json').write_text(json.dumps(records,indent=2));print('V11_VISOR_WELDED_INTO_ORIGINAL_CAP')
