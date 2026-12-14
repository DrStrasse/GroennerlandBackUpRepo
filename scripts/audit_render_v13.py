import bpy,json,hashlib,math
from pathlib import Path
from mathutils import Vector
R=Path(__file__).resolve().parents[1];O=R/'design/v13';results=[]
def sha(x):return hashlib.sha256(repr(x).encode()).hexdigest()
def geom(o):return sha(([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons],list(map(tuple,o.matrix_world))))
def uv(o):return sha([[tuple(d.uv) for d in u.data] for u in o.data.uv_layers])
def weights(o):return sha(([(g.index,g.name) for g in o.vertex_groups],[[(g.group,g.weight) for g in v.groups] for v in o.data.vertices]))
def rigsig():
 r=bpy.data.objects['male_04_rig'];return sha([(b.name,b.parent.name if b.parent else None,list(map(tuple,b.matrix_local))) for b in r.data.bones])
for f in ['fg','orpo','army','sec']:
 for role in ['office','parade']:
  tag=f+'_'+role;bpy.ops.wm.open_mainfile(filepath=str(R/'design/v11'/f'{tag}.blend'))
  old={o.name:(geom(o),uv(o),weights(o)) for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith(('V07_CAP_FLAT_FRONT_STRAP','V07_CAP_STRAP_STUD_','V11_'+f.upper()+'_trouser_piping_','V08_CAP_DEVICE_'))};rigold=rigsig()
  bpy.ops.wm.open_mainfile(filepath=str(O/f'{tag}.blend'));r={'variant':tag,'rig_unchanged':rigold==rigsig(),'preserved_meshes':len(old),'geometry_uv_weights_mismatches':[],'scene_mesh_triangles_including_hidden_reference_not_source_budget':0,'new_mesh_triangles':0,'rank_objects':sum(o.name.startswith('V10_RANK_') for o in bpy.data.objects),'new_unweighted':0,'new_bad_weights':0,'new_zero_area':0}
  for name,sigs in old.items():
   ob=bpy.data.objects.get(name)
   if ob is None or sigs!=(geom(ob),uv(ob),weights(ob)):r['geometry_uv_weights_mismatches'].append(name)
  for o in bpy.data.objects:
   if o.type!='MESH':continue
   o.data.calc_loop_triangles();r['scene_mesh_triangles_including_hidden_reference_not_source_budget']+=len(o.data.loop_triangles)
   if o.name.startswith('V13_'):
    r['new_mesh_triangles']+=len(o.data.loop_triangles);r['new_zero_area']+=sum(t.area<1e-10 for t in o.data.loop_triangles)
    for v in o.data.vertices:
     w=[g.weight for g in v.groups if g.weight>1e-7];r['new_unweighted']+=not bool(w);r['new_bad_weights']+=bool(w) and (len(w)>3 or abs(sum(w)-1)>1e-5)
  r['static_integrity_pass']=r['rig_unchanged'] and not r['geometry_uv_weights_mismatches'] and not any(r[k] for k in ['new_unweighted','new_bad_weights','new_zero_area']);results.append(r)
  (O/'audit.json').write_text(json.dumps({'results':results,'source_export_version':'V11_STALE_FOR_V13','compiled':False,'author_accepted':False},indent=2))
  assert r['static_integrity_pass'],r
  s=bpy.context.scene;cam=s.camera;cam.data.type='ORTHO';cam.location=(75,-230,92);cam.rotation_euler=(Vector((0,0,37))-cam.location).to_track_quat('-Z','Y').to_euler();cam.data.ortho_scale=86
  s.render.engine='CYCLES';s.cycles.samples=24;s.cycles.use_denoising=False;s.render.threads_mode='FIXED';s.render.threads=2;s.render.resolution_x=900;s.render.resolution_y=1250;s.render.resolution_percentage=100;s.render.image_settings.file_format='PNG';s.render.filepath=str(O/f'{tag}_full.png');bpy.ops.render.render(write_still=True)
  print('V13_AUDIT_RENDER_COMPLETE',tag,json.dumps(r),flush=True)
print('V13_ALL_AUDITS_RENDERS_COMPLETE',flush=True)
