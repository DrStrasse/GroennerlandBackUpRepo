"""V09: restore original peaked-cap construction; replace ONLY the visor.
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
 return {'sex':sex,'party':party,'construction':'Original non-visor V01/V04 geometry and split normals/UV; no added bands, no new crown shell, no added straps','original_component_ids':list(obs),'entire_visor_uses_one_material':True,'non_visor_geometry_vertices_moved':0,'only_visor_geometry_rebuilt':True,'source_parts_added':0,'authorized_party_badge':badge}

records=[]
for sex in ['male','female']:
 for party in [False,True]:
  if os.environ.get('SEX_ONLY') and os.environ['SEX_ONLY']!=sex:continue
  if os.environ.get('PARTY_ONLY') and not party:continue
  if os.environ.get('GOV_ONLY') and party:continue
  dz=0 if sex=='male' else -2.88;name=sex+('_party_peaked_v09' if party else '_gov_peaked_v09');head=A/('male04_head.smd' if sex=='male' else 'female01_head.smd')
  scene((0,-1.5,69.6+dz),(18,-43,12),19.5,950,950);bpy.context.scene.cycles.samples=24;import_smd(head);row=original_peaked(sex,party);save_hat_sources(sex,'party_peaked_v09' if party else 'gov_peaked_v09',head)
  cam=bpy.context.scene.camera;target=Vector((0,-1.5,69.6+dz))
  angles=[('threequarter',(18,-43,12)),('side',(44,-.5,5)),('front',(0,-45,4)),('rear',(18,42,9))]
  if os.environ.get('TEST_ONLY'):angles=[('test',(18,-43,12)),('rear_test',(18,42,9))]
  for label,ofs in angles:
   viewtarget=Vector((0,1.0,71.2+dz)) if label=='rear' else target;cam.data.ortho_scale=12.5 if label=='rear' else 19.5
   cam.location=viewtarget+Vector(ofs);cam.rotation_euler=(viewtarget-cam.location).to_track_quat('-Z','Y').to_euler();render(name+'_'+label)
  if party and not os.environ.get('TEST_ONLY'):
   target=Vector((0,-3.5,72+dz));cam.location=target+Vector((0,-40,1));cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=10.5;render(name+'_badge_detail')
  bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(ROOT/'scenes'/(name+'.blend')),compress=True);records.append(row)
(ROOT/'BUILD.json').write_text(json.dumps(records,indent=2));print('V09_ORIGINAL_GEOMETRY_RESTORED')
