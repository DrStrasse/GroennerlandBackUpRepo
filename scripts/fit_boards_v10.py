import bpy,bmesh,json
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v10');s=bpy.context.scene;role=Path(bpy.data.filepath).stem;rig=bpy.data.objects['male_04_rig']
for p in rig.pose.bones:p.rotation_euler=(0,0,0)
bpy.context.view_layer.update()
untouched={o.name:[tuple(v.co) for v in o.data.vertices] for o in bpy.data.objects if o.type=='MESH' and not o.name.startswith('V09_RANK_')}
trees={}
for side in [-1,1]:
 o=bpy.data.objects['V09_RANK_ARMY_09_'+('L' if side==1 else 'R')];me=o.data;faces=[tuple(p.vertices) for p in me.polygons if me.materials[p.material_index].name.split('.')[0].endswith('_FIELD')]
 trees[side]=BVHTree.FromPolygons([o.matrix_world@v.co for v in me.vertices],faces)
def support(t,z,side):
 hit,*_=trees[side].ray_cast(Vector((side*(3.65+max(.00001,min(4.84999,t))),1.83+z,85)),Vector((0,0,-1)),45)
 if hit is None:
  # Only perimeter bevel/edge support may need the nearest accepted field surface.
  half=.48+(.70-.48)*t/.24 if t<.24 else .70+(.82-.70)*(t-.24)/(4.85-.39) if t<4.7 else .82+(.65-.82)*(t-4.7)/.15
  zz=max(-half+.0001,min(half-.0001,z));hit,*_=trees[side].ray_cast(Vector((side*(3.65+max(.00001,min(4.84999,t))),1.83+zz,85)),Vector((0,0,-1)),45)
 if hit is None:raise RuntimeError(('missing V08 field',side,t,z))
 return hit.z-.15
with bpy.data.libraries.load(str(O/'Rank_library_v10.blend'),link=False) as (a,b):b.objects=[n for n in a.objects if n.startswith('V10_LIB_') and int(n[-2:])>=9]
cache={};records=[]
for source in b.objects:
 rank=source['rank_id'];family=source['family']
 for side in [-1,1]:
  name=f'V09_RANK_{family}_{rank:02d}_'+('L' if side==1 else 'R');old=bpy.data.objects[name];old.data=source.data.copy() if (rank,side) not in cache else cache[(rank,side)]
  if (rank,side) not in cache:
   me=old.data;at=me.attributes['V08_anchor_t'];az=me.attributes['V08_anchor_s'];ar=me.attributes['V08_rigid_device'];anchors={}
   for v in me.vertices:
    t,z,h=-v.co.y,v.co.x,v.co.z
    if ar.data[v.index].value:
     ta,za=at.data[v.index].value,az.data[v.index].value;key=(ta,za)
     if key not in anchors:
      d=.04;lo=max(0,ta-d);hi=min(4.85,ta+d);dt=(support(hi,za,side)-support(lo,za,side))/(hi-lo);ds=(support(ta,za+d,side)-support(ta,za-d,side))/(2*d);p=Vector((side*(3.65+ta),1.83+za,support(ta,za,side)));et=Vector((side,0,dt)).normalized();ez=Vector((0,1,ds));ez=(ez-ez.dot(et)*et).normalized();anchors[key]=(p,et,ez,et.cross(ez)*side)
     p,et,ez,n=anchors[key];v.co=p+et*(t-ta)+ez*(z-za)+n*h
    else:v.co=(side*(3.65+t),1.83+z,support(t,z,side)+h)
   bm=bmesh.new();bm.from_mesh(me);bmesh.ops.recalc_face_normals(bm,faces=list(bm.faces));bm.to_mesh(me);bm.free();me.update()
   for p in me.polygons:
    if me.materials[p.material_index].name.split('.')[0].endswith('_FIELD') and p.normal.z>.35:p.use_smooth=True
   for a in ['V08_anchor_t','V08_anchor_s','V08_rigid_device']:me.attributes.remove(me.attributes[a])
   cache[(rank,side)]=me
  old.vertex_groups.clear();g=old.vertex_groups.new(name='ValveBiped.Bip01_'+('L' if side==1 else 'R')+'_Clavicle');g.add(list(range(len(old.data.vertices))),1,'REPLACE')
  
  for dst,src in zip(old.material_slots,source.material_slots):
   if src.link=='OBJECT':dst.link='OBJECT';dst.material=src.material
  old['v10_design']='thin cloth backing, button loop, surface-seated insignia';records.append({'object':old.name,'rank':rank,'family':family,'side':side,'vertices':len(old.data.vertices)})
 bpy.data.objects.remove(source,do_unlink=True)
for o in bpy.data.objects:
 if o.name.startswith('V09_RANK_'):o.name=o.name.replace('V09_RANK_','V10_RANK_')
for t in bpy.data.texts:
 if 'V09_RANK_' in t.as_string():t.from_string(t.as_string().replace('V09_RANK_','V10_RANK_'));t.name='V10_SWITCH_RANK.py'
assert all([tuple(v.co) for v in bpy.data.objects[n].data.vertices]==vs for n,vs in untouched.items())
s['design_stage']='V10: historical construction-inspired shoulderboards; author rank canon retained. Thin cloth underlay, button loop, sampled insignia seating. Ranks0–8/body/cap unchanged. Rank16 artwork provisional.'
bpy.ops.outliner.orphans_purge(do_recursive=True);bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(O/(role+'.blend')),compress=True)
(O/(role+'_v10_build.json')).write_text(json.dumps({'role':role,'non_rank_geometry_exactly_unchanged':True,'modified_rank_objects':len(records),'shared_fitted_meshes':len(cache),'records':records},indent=2));print('V10_FITTED',role,len(records),flush=True)
