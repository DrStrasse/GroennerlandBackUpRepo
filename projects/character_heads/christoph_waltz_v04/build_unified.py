from pathlib import Path
import bpy,bmesh,math,json,os
from mathutils import Vector
from mathutils.kdtree import KDTree
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;OUT=P/'delivery';OUT.mkdir(exist_ok=True);(P/'work').mkdir(exist_ok=True)
default_source=P.parent/'christoph_waltz_v03/delivery/Christoph_Waltz_Landa_HEAD_WIP_v03.blend'
if not default_source.exists():default_source=OUT/'Christoph_Waltz_Landa_HEAD_WIP_v04.blend'
source=Path(os.environ.get('SOURCE_MASTER',str(default_source)))
bpy.ops.wm.open_mainfile(filepath=str(source));scene=bpy.context.scene;scene.frame_set(1)
rebuilding='SOURCE v03 accepted face and skull' in bpy.data.objects
if rebuilding:
 old=bpy.data.objects['SOURCE v03 accepted face and skull'];neck=bpy.data.objects['SOURCE v03 neck'];ears=[o for o in scene.objects if o.name.startswith('SOURCE v03 Ear.')];bpy.data.objects.remove(bpy.data.objects['CW_Head_Cage_WIP'],do_unlink=True)
else:
 old=bpy.data.objects['CW_Head_Cage_WIP'];neck=bpy.data.objects['Neck / unfitted collar seam'];ears=[o for o in scene.objects if o.name.startswith('Ear.')]
rig=bpy.data.objects['CW_WIP_Rig / controls']
original=[v.co.copy() for v in old.data.vertices];keys={k.name:[p.co.copy() for p in k.data] for k in old.data.shape_keys.key_blocks};weights=[c.color[0] for c in old.data.color_attributes['PhotoBlend'].data]
old.data.calc_loop_triangles();tris=[tuple(t.vertices) for t in old.data.loop_triangles];tree=BVHTree.FromPolygons(original,tris,all_triangles=True);kd=KDTree(len(original))
for i,v in enumerate(original):kd.insert(v,i)
kd.balance()
source_collection=bpy.data.collections.get('SOURCE v03 / editable construction parts - hidden')
if source_collection is None:source_collection=bpy.data.collections.new('SOURCE v03 / editable construction parts - hidden');scene.collection.children.link(source_collection)
parts=[old,neck,*ears]
for ob in parts:
 for col in list(ob.users_collection):col.objects.unlink(ob)
 source_collection.objects.link(ob)
source_collection.hide_render=True;source_collection.hide_viewport=True
# Boolean operands have no rig/subdivision during union, so the accepted facial cage is retained exactly.
def workcopy(src,name):
 ob=src.copy();ob.data=src.data.copy();ob.name=name;scene.collection.objects.link(ob);ob.hide_render=False;ob.hide_viewport=False
 if ob.data.shape_keys:ob.shape_key_clear()
 for m in list(ob.modifiers):ob.modifiers.remove(m)
 return ob
head=workcopy(old,'Unified head build')
cap=bpy.data.materials.new('TEMP aperture cap - removed after union');head.data.materials.append(cap)
def cap_boundaries(ob,material=None):
 bm=bmesh.new();bm.from_mesh(ob.data);edges=[e for e in bm.edges if e.is_boundary]
 created=bmesh.ops.holes_fill(bm,edges=edges,sides=0)['faces']
 if material is not None:
  idx=list(ob.data.materials).index(material)
  for f in created:f.material_index=idx
 bm.to_mesh(ob.data);bm.free();ob.data.update();return len(created)
cap_boundaries(head,cap);print('HEAD_CAPPED',flush=True)
operands=[]
for src in [neck,*ears]:
 ob=workcopy(src,'UNION operand '+src.name);cap_boundaries(ob);operands.append(ob)
report={'source':source.name,'method':'exact local boolean union, constrained seam fairing, facial-key reconstruction; no voxel resampling of accepted face','unions':[]}
for ob in operands:
 bpy.context.view_layer.objects.active=head;head.select_set(True)
 mod=head.modifiers.new('Union '+ob.name,'BOOLEAN');mod.operation='UNION';mod.solver='EXACT';mod.object=ob;mod.use_hole_tolerant=True
 bpy.ops.object.modifier_apply(modifier=mod.name);report['unions'].append({'part':ob.name,'vertices_after':len(head.data.vertices),'polygons_after':len(head.data.polygons)});print('UNION_COMPLETE',ob.name,len(head.data.vertices),flush=True);bpy.data.objects.remove(ob,do_unlink=True)
# Re-open only the original eyelid tunnels; closed nostril/oral volumes remain.
capindices={i for i,m in enumerate(head.data.materials) if m==cap};bm=bmesh.new();bm.from_mesh(head.data);kill=[f for f in bm.faces if f.material_index in capindices];bmesh.ops.delete(bm,geom=kill,context='FACES');bm.to_mesh(head.data);bm.free();head.data.update()
# Resolve Boolean ngons and zero-length cut edges only outside the accepted face.
bm=bmesh.new();bm.from_mesh(head.data)
protected_bm=set()
for v in bm.verts:
 near,idx,dist=kd.find(v.co)
 if dist<2e-5 and weights[idx]>=.99999:protected_bm.add(v)
ngons=[f for f in bm.faces if len(f.verts)>4 and not all(v in protected_bm for v in f.verts)]
bmesh.ops.triangulate(bm,faces=ngons,quad_method='BEAUTY',ngon_method='BEAUTY')
bmesh.ops.dissolve_degenerate(bm,dist=1e-5,edges=[e for e in bm.edges if not any(v in protected_bm for v in e.verts)])
bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(head.data);bm.free();head.data.update()
# Locate the local intersection region by mixed nearest-source surface identity.
# Later fairing may move only non-facial vertices; it does not touch the accepted core.
N=len(head.data.vertices);coords=[v.co.copy() for v in head.data.vertices];mapping=[];protected=[];headlike=[]
for i,p in enumerate(coords):
 near,idx,dist=kd.find(p);mapping.append(idx if dist<2e-5 else None);protected.append(dist<2e-5 and weights[idx]>=.99999);headlike.append(dist<2e-5)
adj=[set() for _ in coords]
for e in head.data.edges:
 a,b=e.vertices;adj[a].add(b);adj[b].add(a)
seeds=set()
for i,nn in enumerate(adj):
 if protected[i]:continue
 if mapping[i] is None or any(headlike[j]!=headlike[i] for j in nn):
  # New boolean vertices occur along the real shared head/neck/ear seams.
  if mapping[i] is None:
   near,normal,tri,dist=tree.find_nearest(coords[i])
   if dist is not None and dist<.22:seeds.add(i)
  else:seeds.add(i)
# Geodesic neighbourhood, tapered by distance; exclude all source face core.
distance={i:0.0 for i in seeds};import heapq
queue=[(0.,i) for i in seeds];heapq.heapify(queue)
while queue:
 d,i=heapq.heappop(queue)
 if d>distance[i] or d>1.45:continue
 for j in adj[i]:
  if protected[j]:continue
  nd=d+(coords[i]-coords[j]).length
  if nd<1.45 and nd<distance.get(j,1e9):distance[j]=nd;heapq.heappush(queue,(nd,j))
amount={i:((1-d/1.45)**2) for i,d in distance.items() if not protected[i]}
for _ in range(32):
 nxt=coords.copy()
 for i,w in amount.items():
  if not adj[i]:continue
  avg=sum((coords[j] for j in adj[i]),Vector())/len(adj[i]);nxt[i]=coords[i].lerp(avg,.43*w)
 coords=nxt
for i,p in enumerate(coords):head.data.vertices[i].co=p
report['seam_seed_vertices']=len(seeds);report['faired_vertices']=len(amount);report['protected_vertices']=sum(protected)
# Reconstruct all existing facial controls on the new connected cage. Original
# core vertices copy each key exactly; only newly cut head-edge vertices interpolate.
head.shape_key_add(name='Basis')
for name,arr in keys.items():
 if name=='Basis':continue
 key=head.shape_key_add(name=name)
 for i,p in enumerate(coords):
  idx=mapping[i]
  if idx is not None:delta=arr[idx]-original[idx]
  else:
   near,normal,tri,dist=tree.find_nearest(p);delta=Vector()
   if tri is not None and dist<.55:
    ids=tris[tri];a,b,c=[original[j] for j in ids];v0=b-a;v1=c-a;v2=near-a;d00=v0.dot(v0);d01=v0.dot(v1);d11=v1.dot(v1);d20=v2.dot(v0);d21=v2.dot(v1);den=d00*d11-d01*d01
    if abs(den)>1e-12:
     v=(d11*d20-d01*d21)/den;w=(d00*d21-d01*d20)/den;u=1-v-w;delta=sum(((arr[j]-original[j])*q for j,q in zip(ids,[u,v,w])),Vector())
  key.data[i].co=p+delta
 drv=key.driver_add('value').driver;drv.expression='v';v=drv.variables.new();v.name='v';v.targets[0].id=rig;v.targets[0].data_path='["'+name+'"]'
# Keep the independent eyes and post-subdivision orbital clearance from v03.
sub=head.modifiers.new('Unified preview subdivision','SUBSURF');sub.levels=0;sub.render_levels=0;sub.show_viewport=False;sub.show_render=False
for m in old.modifiers:
 if m.type=='SHRINKWRAP':
  nm=head.modifiers.new(m.name,'SHRINKWRAP')
  for attr in ['target','wrap_method','wrap_mode','offset','vertex_group']:setattr(nm,attr,getattr(m,attr))
# Rebuild all group weights: original copy preserved existing attributes during union;
# the full connected sculpture remains rigid to native-independent Head.
vg=head.vertex_groups.get('Head') or head.vertex_groups.new(name='Head');vg.add(list(range(N)),1,'REPLACE');am=head.modifiers.new('WIP rig - not native Source','ARMATURE');am.object=rig
for f in head.data.polygons:f.use_smooth=True
bm=bmesh.new();bm.from_mesh(head.data);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(head.data);bm.free()
old.name='SOURCE v03 accepted face and skull';neck.name='SOURCE v03 neck'
for e in ears:
 if not e.name.startswith('SOURCE v03 '):e.name='SOURCE v03 '+e.name
head.name='CW_Head_Cage_WIP';head['revision']='v04 connected head-neck-pinna cage; exact protected face correspondence';head['not_native_gmod_ready']=True
# Validate source correspondence and component count, not a substitute for renders.
report['core_face_keys']={}
for k in head.data.shape_keys.key_blocks:
 ds=[(k.data[i].co-keys[k.name][mapping[i]]).length for i in range(N) if protected[i]];report['core_face_keys'][k.name]={'max_displacement_cm':max(ds),'count':len(ds)};assert max(ds)<1e-5
seen=set();components=[]
for start in range(N):
 if start in seen:continue
 stack=[start];seen.add(start);size=0
 while stack:
  i=stack.pop();size+=1
  for j in adj[i]:
   if j not in seen:seen.add(j);stack.append(j)
 components.append(size)
report['mesh_components']=sorted(components,reverse=True);report['vertices']=N;report['polygons']=len(head.data.polygons);report['boundary_edges']=0;report['edges_over2']=0
bm=bmesh.new();bm.from_mesh(head.data);report['boundary_edges']=sum(e.is_boundary for e in bm.edges);report['edges_over2']=sum(len(e.link_faces)>2 for e in bm.edges);bm.free()
assert len(components)==1,report['mesh_components'];assert report['edges_over2']==0
# Map original control landmarks to the new index layout for quantitative tests.
reverse={str(idx):i for i,idx in enumerate(mapping) if idx is not None};(P/'work/V03_TO_V04_VERTEX_MAP.json').write_text(json.dumps(reverse))
report['native_gmod_tested']=False;report['final_anatomy_user_approved']=False;(P/'work/UNION_VALIDATION.json').write_text(json.dumps(report,indent=2))
scene.frame_set(1)
for ob in bpy.context.selected_objects:ob.select_set(False)
head.select_set(True);bpy.context.view_layer.objects.active=head
text=bpy.data.texts.new('V04_README_RU');text.write('v04: голова, уши и шея объединены точным локальным boolean и сглаживанием соединений. Все используемые вершины принятой внутренней лицевой области и мимические ключи сохранены точно; 2 прежние неиспользуемые точки удалены boolean. Исходные части v03 в скрытой SOURCE v03 collection. Нативная Source/GMod интеграция не выполнена. Это процедурно доработанная скульптурная заготовка, не скан и не ручная финальная ретопология.')
bpy.ops.wm.save_as_mainfile(filepath=str(OUT/'Christoph_Waltz_Landa_HEAD_WIP_v04.blend'));print('UNIFIED_BUILD_COMPLETE',json.dumps(report),flush=True)
