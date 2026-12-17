from pathlib import Path
import bpy,json,hashlib,math,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent;trace=json.loads((R/'references/state_symbol_trace_from_train.json').read_text());region=trace['regions']['crest'];w,h=region['crop_px'][2:];rows=[]
def digest(o):
 return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])).encode()).hexdigest()
for sex in ['male','female']:
 for party in [False,True]:
  tag=sex+('_party' if party else '_gov');src=R/'cap/scenes'/(tag+'_peaked_v12.blend');bpy.ops.wm.open_mainfile(filepath=str(src));caps=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith(('original_component_','v12_cap_','v05_state_crest'))];old={o.name:digest(o) for o in caps};crests=[o for o in caps if o.name.startswith('v05_state_crest')];detail=None
  if party:
   crown=bpy.data.objects['v12_cap_local_burr_removed'];tree=BVHTree.FromPolygons([v.co.copy() for v in crown.data.vertices],[tuple(p.vertices) for p in crown.data.polygons]);zc=72.15-(2.88 if sex=='female' else 0);samples=[]
   for x in [-.25,0,.25]:
    for dz in [-.35,0,.35]:
     hit=tree.ray_cast(Vector((x,-20,zc+dz)),Vector((0,1,0)),40);assert hit[0] is not None;samples.append((dz,hit[0].y))
   slope,intercept=np.linalg.lstsq(np.array([[a,1] for a,b in samples]),np.array([b for a,b in samples]),rcond=None)[0];up=Vector((0,float(slope),1)).normalized();right=Vector((1,0,0));front=Vector((0,-1,float(slope))).normalized();origin=Vector((0,float(intercept),zc));scale=(3.2/2.54)/(h-1)*.9
   flatpoints=[]
   for layer,key in [('silver','outer_relief'),('dark','dark_inlay')]:
    for no,poly in enumerate(region[key]):
     for px,pz in poly['vertices']:flatpoints.append(origin+right*((px-(w-1)/2)*scale)+up*(((h-1)/2-pz)*scale))
   # Rigid planar pin, NOT per-vertex surface projection. Move whole pin outward
   # just enough to leave positive clearance everywhere, preserving sword line.
   needed=0
   for p in flatpoints:
    hit=tree.ray_cast(p+front*5,-front,10);assert hit[0] is not None
    needed=max(needed,(hit[0]-p).dot(front)+.018)
   origin+=front*needed
   maxerr=0
   for layer,key,depth in [('silver','outer_relief',.047),('dark','dark_inlay',.064)]:
    for no,poly in enumerate(region[key]):
     o=bpy.data.objects[f'v05_state_crest_{layer}_{no}'];n=len(poly['vertices']);assert len(o.data.vertices)==n*2
     for k,off in enumerate([.010,depth]):
      for j,(px,pz) in enumerate(poly['vertices']):
       p=origin+right*((px-(w-1)/2)*scale)+up*(((h-1)/2-pz)*scale)+front*off;o.data.vertices[k*n+j].co=p;maxerr=max(maxerr,abs((p-origin).dot(front)-off))
     o.data.update();o.data.normals_split_custom_set([(0,0,0)]*len(o.data.loops))
     for face in o.data.polygons:face.use_smooth=False
     o['emblem_mount']='Rigid planar pin; no cylindrical or per-vertex warping';o['uniform_scale_relative_to_V12']=.9;o['straight_sword_preserved']=True
   assert maxerr<1e-5
   detail={'state_emblem_scale':.9,'height_cm':2.88,'exact_trace_rigid_plane':True,'max_plane_error_su':maxerr,'basis_right':list(right),'basis_up':list(up),'basis_front':list(front),'origin':list(origin),'contour_scale_su_per_px':scale,'source_contour_sha256':trace['sha256']}
  unchanged=[o.name for o in caps if not o.name.startswith('v05_state_crest')];assert all(digest(bpy.data.objects[n])==old[n] for n in unchanged)
  bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(src),compress=True)
  rows.append({'variant':tag,'no_sword_in_government_original_diamond':not party,'government_badge_unchanged':not party,'all_non_emblem_objects_geometry_unchanged':True,'unchanged_object_count':len(unchanged),'changed_only_state_pin':detail})
(R/'CAP_EMBLEM_QA.json').write_text(json.dumps(rows,indent=2));print('CAP_EMBLEMS_COMPLETE',flush=True)
