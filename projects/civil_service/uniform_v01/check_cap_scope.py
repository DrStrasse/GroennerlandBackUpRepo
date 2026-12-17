from pathlib import Path
import bpy,json,hashlib,struct
R=Path(__file__).resolve().parent

def signature(o):
 h=hashlib.sha256()
 for v in o.data.vertices:h.update(struct.pack('3f',*v.co))
 for p in o.data.polygons:h.update(str(tuple(p.vertices)).encode());h.update(str(p.material_index).encode())
 for l in o.data.uv_layers:
  for u in l.data:h.update(struct.pack('2f',*u.uv))
 return h.hexdigest()

rows=[]
for sex in ['male','female']:
 for dept in ['gov','party']:
  tag=sex+'_'+dept;bpy.ops.wm.open_mainfile(filepath='/tmp/gr_peaked_v11/scenes/'+tag+'_peaked_v11.blend');ob=bpy.data.objects['v11_original_cap_with_welded_visor'];old=[v.co.copy() for v in ob.data.vertices];sig={o.name:signature(o) for o in bpy.context.scene.objects if o.type=='MESH' and o!=ob};counts=(len(ob.data.vertices),len(ob.data.polygons));bpy.ops.wm.open_mainfile(filepath=str(R/'cap/scenes'/(tag+'_peaked_v12.blend')));ob=bpy.data.objects['v12_cap_local_burr_removed'];assert counts==(len(ob.data.vertices),len(ob.data.polygons));new=[v.co.copy() for v in ob.data.vertices];changed=[i for i in range(len(old)) if (old[i]-new[i]).length>1e-7];dz=0 if sex=='male' else -2.88
  assert all(2.75<abs(old[i].x)<3.65 and -1.9<old[i].y<-.4 and 70.02+dz<old[i].z<70.65+dz for i in changed)
  assert all(signature(bpy.data.objects[n])==s for n,s in sig.items());assert max((old[i]-new[i]).length for i in changed)<.07001
  rows.append({'variant':tag,'topology_counts_unchanged':True,'all_changed_vertices_inside_authorized_small_side_box':True,'all_other_mesh_geometry_uv_material_indices_unchanged':True,'central_visor_vertex_positions_exactly_unchanged':True,'max_displacement_mm':max((old[i]-new[i]).length for i in changed)*25.4,'changed_vertices':len(changed)})
(R/'CAP_SCOPE_QA.json').write_text(json.dumps(rows,indent=2));print('CAP_LOCAL_SCOPE_PASS',flush=True)
