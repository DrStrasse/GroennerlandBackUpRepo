from pathlib import Path
import bpy,bmesh,sys,json,math,hashlib,struct
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from smd_io_v26 import read_smd
C=json.loads((R/'peaked_components.json').read_text());records=[]
def snapshot(o):
 me=o.data;h=hashlib.sha256()
 for v in me.vertices:h.update(struct.pack('3f',*v.co))
 for p in me.polygons:h.update(struct.pack(str(len(p.vertices))+'I',*p.vertices))
 for n in me.corner_normals:h.update(struct.pack('3f',*n.vector))
 if me.uv_layers.active:
  for v in me.uv_layers.active.data:h.update(struct.pack('2f',*v.uv))
 return h.hexdigest()
def regions(src):
 return {tuple(map(float,v[1:4])) for fi in C[src[0]][0]['face_indices'] for v in src[1]['triangles'][fi][1]}
for p in sorted((R/'scenes').glob('*.blend')):
 sex=p.name.split('_')[0];party='_party_' in p.name;dz=0 if sex=='male' else -2.88
 # V09 is included only for independent comparison when present in baseline/.
 baseline=R/'baseline'/p.name.replace('v11','v09')
 assert baseline.exists(),baseline
 bpy.ops.wm.open_mainfile(filepath=str(baseline))
 before={o.name:snapshot(o) for o in bpy.context.scene.objects if o.type=='MESH' and o.name not in ['original_component_0','v09_corrected_original_visor']}
 oldvisor=bpy.data.objects['v09_corrected_original_visor'];oldtip=min(v.co.z for v in oldvisor.data.vertices)
 bpy.ops.wm.open_mainfile(filepath=str(p));shell=bpy.data.objects['v11_original_cap_with_welded_visor'];assert not shell.modifiers
 after={o.name:snapshot(o) for o in bpy.context.scene.objects if o.type=='MESH' and o!=shell}
 assert before==after,{'missing':list(set(before)-set(after)),'changed':[n for n in before if n in after and before[n]!=after[n]]}
 bm=bmesh.new();bm.from_mesh(shell.data);todo=set(bm.verts);components=[]
 while todo:
  st=[todo.pop()];n=0
  while st:
   v=st.pop();n+=1
   for e in v.link_edges:
    w=e.other_vert(v)
    if w in todo:todo.remove(w);st.append(w)
  components.append(n)
 boundary=sum(e.is_boundary for e in bm.edges);nonmanifold=sum(not e.is_manifold for e in bm.edges)
 assert len(components)==1 and boundary==nonmanifold==0,(p.name,components,boundary,nonmanifold)
 vol=bm.calc_volume(signed=True);assert vol>0;bm.free()
 me=shell.data;assert all(math.isfinite(x) for v in me.vertices for x in v.co)
 assert all(math.isfinite(x) for n in me.corner_normals for x in n.vector)
 src=read_smd(R/'assets'/f'{sex}_peaked_v01.smd');original=regions((sex,src));kd=KDTree(len(me.vertices))
 for v in me.vertices:kd.insert(v.co,v.index)
 kd.balance();outside=[v for v in original if not(v[1]<.10 and v[2]<71.80+dz)]
 errors=[kd.find(Vector(v))[2] for v in outside];assert max(errors)<.00002,(p.name,max(errors))
 # Independent SMD positional weld: visor and crown must share a connected graph.
 exp=read_smd(R/'draft'/p.name.replace('.blend','.smd'));index={};adj=[];coords=[]
 for material,verts in exp['triangles']:
  ids=[]
  for v in verts:
   key=tuple(round(float(x),5) for x in v[1:4])
   if key not in index:index[key]=len(coords);coords.append(key);adj.append(set())
   ids.append(index[key])
  for a,b in [(ids[0],ids[1]),(ids[1],ids[2]),(ids[2],ids[0])]:adj[a].add(b);adj[b].add(a)
 tip=min(range(len(coords)),key=lambda i:coords[i][2] if coords[i][1]<-4* (1 if sex=='male' else 1.12) else 999)
 crown=max(range(len(coords)),key=lambda i:coords[i][2]);seen={tip};stack=[tip]
 while stack:
  i=stack.pop()
  for j in adj[i]-seen:seen.add(j);stack.append(j)
 assert crown in seen,(p.name,'SMD visor disconnected')
 darkfaces=[tuple(f.vertices) for f in me.polygons if me.materials[f.material_index].name.startswith('uniform_visor_material')]
 head=next(o for o in bpy.context.scene.objects if o.type=='MESH' and not o.get('is_hat'))
 ht=BVHTree.FromPolygons([v.co.copy() for v in head.data.vertices],[tuple(f.vertices) for f in head.data.polygons]);vt=BVHTree.FromPolygons([v.co.copy() for v in me.vertices],darkfaces)
 overlaps=len(vt.overlap(ht));assert overlaps==0,(p.name,'visor/head surface crossings',overlaps)
 tipz=min(v.co.z for v in me.vertices if v.co.y<(-4 if sex=='male' else -4.48))
 print('JOINT_CHECKED',p.name,'tip_lowered_cm',(oldtip-tipz)*2.54,'head_overlap_pairs',overlaps,flush=True)
 records.append({'scene':p.name,'actual_union_connected_components':len(components),'open_boundary_edges':boundary,'nonmanifold_edges':nonmanifold,'signed_volume_source_units_cubed':vol,'joined_vertices':len(me.vertices),'joined_faces':len(me.polygons),'unchanged_other_meshes_sha256':before,'original_crown_and_rear_vertices_outside_local_joint_checked':len(outside),'max_original_vertex_position_error_source_units':max(errors),'draft_smd_visor_and_crown_connected_after_positional_weld':True,'v09_visor_front_min_z':oldtip,'v11_visor_front_min_z':tipz,'front_tip_lowered_cm':(oldtip-tipz)*2.54,'visor_head_surface_overlap_pairs':overlaps,'local_shell_joint_vertices_fitted':shell.get('local_joint_vertices_fitted',0)})
assert len(records)==4
(R/'CHANGE_QA.json').write_text(json.dumps({'status':'PASS_PHYSICAL_VISOR_JOINT','scope':'Original V09 cap; visor and local front mating edge only. No replacement crown, rear plate, strap or overlay.','records':records,'native_compiler_executed':False,'game_executed':False},indent=2));print('JOINT_QA_PASS',json.dumps([{'scene':r['scene'],'tip_lower_cm':r['front_tip_lowered_cm'],'head_overlap_pairs':r['visor_head_surface_overlap_pairs']} for r in records]))
