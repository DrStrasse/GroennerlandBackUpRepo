import bpy,json,hashlib
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parents[1];O=R/'design/v15';rows=[]
def sha(x):return hashlib.sha256(repr(x).encode()).hexdigest()
def rigsig(r):return sha([(b.name,b.parent.name if b.parent else None,list(map(tuple,b.matrix_local))) for b in r.data.bones])
for path in sorted(O.glob('male*.blend')):
 ident,fam,role=path.stem.split('_');bpy.ops.wm.open_mainfile(filepath=str(R/f'design/v14/{fam}_{role}.blend'));r0=rigsig(bpy.data.objects['male_04_rig']);front={n:[tuple(bpy.data.objects[n].matrix_world@bpy.data.objects[n].data.vertices[i].co) for i in range(4)] for n in ['V08_CAP_DEVICE_RIM','V08_CAP_DEVICE_ENAMEL']}
 bpy.ops.wm.open_mainfile(filepath=str(path));rig=bpy.data.objects['male_04_rig'];cap=bpy.data.objects['V07_CAP_CROWN_AND_BAND'];tree=BVHTree.FromPolygons([cap.matrix_world@v.co for v in cap.data.vertices],[tuple(p.vertices) for p in cap.data.polygons]);rim=bpy.data.objects['V08_CAP_DEVICE_RIM'];pts=[rim.matrix_world@v.co for v in rim.data.vertices];depth=(pts[4]-pts[0]).y;gaps=[];A,B,C,D=pts[:4]
 for j in range(13):
  for i in range(13):
   u=i/12;v=j/12;p=A*(1-u)*(1-v)+B*u*(1-v)+D*(1-u)*v+C*u*v;hit,*_=tree.ray_cast(Vector((p.x,-20,p.z)),Vector((0,1,0)),40)
   if hit is not None:gaps.append(hit.y-p.y)
 head=bpy.data.objects[bpy.context.scene['V15_head_object']];bad=0
 for ob in [head,rim,bpy.data.objects['V08_CAP_DEVICE_ENAMEL']]:
  for v in ob.data.vertices:
   w=[g.weight for g in v.groups if g.weight>1e-7];bad+=not w or len(w)>3 or abs(sum(w)-1)>1e-5
 r={'variant':path.stem,'rig_unchanged':r0==rigsig(rig),'accepted_front_exact':all(front[n]==[tuple(bpy.data.objects[n].matrix_world@bpy.data.objects[n].data.vertices[i].co) for i in range(4)] for n in front),'rear_support_samples':len(gaps),'rear_min_overlap':depth-max(gaps),'rim_depth':depth,'head_object':head.name,'head_vertices':len(head.data.vertices),'head_and_badge_bad_weights':bad,'rank_objects':sum(o.name.startswith('V10_RANK_') for o in bpy.data.objects),'not_animation_acceptance':True}
 r['pass']=r['rig_unchanged'] and r['accepted_front_exact'] and len(gaps)==169 and r['rear_min_overlap']>.02 and not bad and r['rank_objects']==136;assert r['pass'],r;rows.append(r);(O/'audit.json').write_text(json.dumps({'results':rows,'compiled':False},indent=2));print('V15_BADGE_AUDIT',path.stem,r['pass'],flush=True)
assert len(rows)==10;print('V15_SAVED_AUDIT_COMPLETE',flush=True)
