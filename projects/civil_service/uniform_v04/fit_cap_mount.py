from pathlib import Path
import bpy,json,math,hashlib,statistics
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent;S=R/'source';oldqa=json.loads((S/'CAP_EMBLEM_QA.json').read_text());rows=[]
def signature(o):return hashlib.sha256(repr(([tuple(v.co) for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons])).encode()).hexdigest()
for sex in ['male','female']:
 file=S/'cap/scenes'/(sex+'_party_peaked_v12.blend');bpy.ops.wm.open_mainfile(filepath=str(file));ref=next(x for x in oldqa if x['variant']==sex+'_party')['changed_only_state_pin'];front=Vector(ref['basis_front']);oldorigin=Vector(ref['origin']);crests=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.name.startswith('v05_state_crest')];others={o.name:signature(o) for o in bpy.context.scene.objects if o.type=='MESH' and o not in crests};crown=bpy.data.objects['v12_cap_local_burr_removed'];tree=BVHTree.FromPolygons([v.co.copy() for v in crown.data.vertices],[tuple(p.vertices) for p in crown.data.polygons]);base=[];scale=.86
 for o in crests:
  n=len(o.data.vertices)//2
  for v in list(o.data.vertices)[:n]:base.append(v.co-front*.010)
 def gap_stats(points):
  ds=[]
  for p in points:
   hit=tree.ray_cast(p+front*3,-front,6);assert hit[0] is not None;ds.append((p-hit[0]).dot(front)*25.4)
  return {'min_mm':min(ds),'mean_mm':statistics.mean(ds),'max_mm':max(ds)}
 before=gap_stats(base);base_scaled=[oldorigin+(p-oldorigin)*scale for p in base];dz=0 if sex=='male' else -2.88;delta=Vector((0,0,72.04+dz-oldorigin.z));moved=[p+delta for p in base_scaled]
 # Rigid mounting with uniform14percent size reduction. Entire footprint now lies on the straight band
 # panel rather than bridging its bend into the crown. No per-vertex wrapping.
 offsets=[]
 for p in moved:
  hit=tree.ray_cast(p+front*3,-front,6);assert hit[0] is not None;offsets.append((p-hit[0]).dot(front))
 delta+=front*(.006-min(offsets))
 for o in crests:
  for v in o.data.vertices:v.co=oldorigin+(v.co-oldorigin)*scale+delta
  o.data.update();o['mount_v04']='Close fitting: uniform0.86scale and rigid shift, no contour bending or rotation'
 after=gap_stats([p+delta for p in base_scaled]);assert after['min_mm']>.14 and after['max_mm']<1.4,(sex,after);assert after['mean_mm']<before['mean_mm']*.3
 assert all(signature(bpy.data.objects[n])==h for n,h in others.items());bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(file),compress=True)
 rows.append({'sex':sex,'delta':list(delta),'old_origin':list(oldorigin),'new_origin':list(oldorigin+delta),'basis_front':list(front),'basis_up':ref['basis_up'],'basis_right':ref['basis_right'],'back_clearance_before':before,'back_clearance_after':after,'all_non_emblem_geometry_unchanged':True,'scale_change':scale,'rotation_change_degrees':0,'rigid_translation_and_uniform_scale_only':True,'note':'Distances sampled over exact pin footprint back plane; face thickness is additional, retained unchanged.'});print('FITTED',sex,before,after,flush=True)
(R/'CAP_MOUNT_QA.json').write_text(json.dumps(rows,indent=2))
