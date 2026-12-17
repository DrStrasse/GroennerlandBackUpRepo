from pathlib import Path
import bpy,bmesh,json,sys,hashlib,math
from mathutils import Vector
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from smd_io_v26 import read_smd
exec(compile((R/'preview_helpers.py').read_text(),'preview_helpers.py','exec'))
DRAFT=R/'cap/draft';DRAFT.mkdir(parents=True,exist_ok=True);(R/'cap/scenes').mkdir(parents=True,exist_ok=True)
records=[]
for sex in ['male','female']:
 for party in [False,True]:
  tag=sex+('_party' if party else '_gov');src=Path('/tmp/gr_peaked_v11/scenes')/(tag+'_peaked_v11.blend');bpy.ops.wm.open_mainfile(filepath=str(src));o=bpy.data.objects['v11_original_cap_with_welded_visor'];dz=0 if sex=='male' else -2.88
  bm=bmesh.new();bm.from_mesh(o.data);bm.verts.ensure_lookup_table();old={v: v.co.copy() for v in bm.verts};selected=[]
  for v in bm.verts:
   p=v.co
   if 2.75<abs(p.x)<3.65 and -1.9<p.y<-.40 and 70.02+dz<p.z<70.65+dz:selected.append(v)
  for step in range(4):
   co={v:v.co.copy() for v in bm.verts}
   for v in selected:
    p=old[v];w=math.sin(math.pi*(p.y+1.9)/1.5)**2*math.sin(math.pi*(p.z-70.02-dz)/.63)**2
    neighbors=[e.other_vert(v) for e in v.link_edges]
    if not neighbors:continue
    avg=sum((co[n] for n in neighbors),Vector())/len(neighbors);candidate=co[v].lerp(avg,.65*w);delta=candidate-old[v]
    if delta.length>.07:candidate=old[v]+delta.normalized()*.07
    v.co=candidate
  moved=[v for v in selected if (v.co-old[v]).length>1e-7]
  assert len(moved)>0
  boundary=sum(e.is_boundary for e in bm.edges);nm=sum(not e.is_manifold for e in bm.edges);assert boundary==nm==0
  maxmove=max((v.co-old[v]).length for v in moved);bm.to_mesh(o.data);bm.free();o.data.update();o.name='v12_cap_local_burr_removed';o['scope']='Only tiny side-junction lip relaxed; visor inclination/main surface and all fittings untouched';o['patch_max_mm']=maxmove*25.4
  bpy.context.preferences.filepaths.save_version=0;bpy.ops.file.pack_all();bpy.ops.wm.save_as_mainfile(filepath=str(R/'cap/scenes'/(tag+'_peaked_v12.blend')),compress=True)
  save_hat_sources(sex,'party_peaked_v12' if party else 'gov_peaked_v12',R/'assets'/('male04_head.smd' if sex=='male' else 'female01_head.smd'))
  cam=bpy.context.scene.camera;target=Vector((0,-2,70.8+dz));cam.data.ortho_scale=9.5;bpy.context.scene.cycles.samples=16
  for label,ofs in [('joint_right',(22,-32,1)),('joint_left',(-22,-32,1))]:
   cam.location=target+Vector(ofs);cam.rotation_euler=(target-cam.location).to_track_quat('-Z','Y').to_euler();bpy.context.scene.render.filepath=str(R/'visuals'/(tag+'_cap_v12_'+label+'.png'));bpy.ops.render.render(write_still=True)
  records.append({'variant':tag,'changed_object':o.name,'vertices_adjusted':len(moved),'max_displacement_mm':maxmove*25.4,'rotation_applied_degrees':0,'boundary_edges':boundary,'nonmanifold_edges':nm,'other_objects_untouched':True})
(R/'CAP_PATCH_QA.json').write_text(json.dumps(records,indent=2));print('LOCAL_CAP_PATCH_COMPLETE',flush=True)
