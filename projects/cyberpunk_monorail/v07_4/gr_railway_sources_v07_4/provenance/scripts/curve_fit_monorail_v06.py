"""Actual lower-geometry R600 sweep test and preview; does NOT alter canonical V05 loco."""
import bpy,math,json
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
R=Path('/home/user');Q=Path('/var/tmp/gr_train_v06');O=Q/'renders';bpy.ops.wm.open_mainfile(filepath=str(Q/'freight_and_track_kit_v06.blend'));scene=bpy.context.scene;M={m.name:m for m in bpy.data.materials}
s=(R/'scripts/blockout_cyberpunk_monorail_v02.py').read_text();exec(s[s.index('COL=None;ROOT=None;SOURCES={}'):s.index('# LOCOMOTIVE:')]);f=(R/'scripts/structure_and_access_monorail_v05.py').read_text();exec(f[f.index('# Direct data API'):f.index("COL=bpy.data.collections['gr_m1_locomotive_blockout']")])
col=bpy.data.collections['FIT_ONLY_LOCO_ARTICULATED_R600_PREVIEW'];root=next(o for o in col.objects if o.type=='EMPTY');offset=json.loads((Q/'NETWORK_QA.json').read_text())['loco_articulation_required']['body_datum_lateral_offset_at_R600_m'];ROOT=root;COL=col
scene.collection.children.link(col)
# Copy-on-write only the inner lips of the two plow jaws. Extra200mm clearance each side.
changed=[]
for ob in col.objects:
 if ob.name.startswith('beam_clear_plow_jaw'):
  ob.data=ob.data.copy();mw=ob.matrix_world.copy();inv=mw.inverted()
  for v in ob.data.vertices:
   p=mw@v.co
   if abs(p.y)<1.31:p.y=math.copysign(1.50,p.y);v.co=inv@p
  changed.append(ob.name)
# Geometry check against structural running beam, excluding guide wear strips (roller contact is intended).
pts=[];rad=600
for i in range(281):
 x=-35+i*.25;angle=math.asin(x/rad);pts.append([x,rad-math.sqrt(rad*rad-x*x),0,angle,0,1/rad])
profile=[(-1,0),(1,0),(1,-1.45),(1.2,-1.45),(1.2,-1.8),(-1.2,-1.8),(-1.2,-1.45),(-1,-1.45)];vs=[]
for x,y,z,a,p,k in pts:
 for yy,zz in profile:vs.append(Vector((x-math.sin(a)*yy,y+math.cos(a)*yy,zz)))
faces=[tuple(reversed(range(8))),tuple(range(280*8,281*8))]+[(i*8+j,i*8+(j+1)%8,(i+1)*8+(j+1)%8,(i+1)*8+j) for i in range(280) for j in range(8)];beam=BVHTree.FromPolygons(vs,faces)
bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get();intersections=[];checked=0
for ob in col.objects:
 if ob.type!='MESH':continue
 boxpts=[ob.matrix_world@Vector(p) for p in ob.bound_box]
 if min(p.z for p in boxpts)>.005 or max(p.z for p in boxpts)<-1.8:continue
 ev=ob.evaluated_get(dg);me=ev.to_mesh();v=[ob.matrix_world@p.co+Vector((0,offset,0)) for p in me.vertices];fs=[tuple(p.vertices) for p in me.polygons];hits=BVHTree.FromPolygons(v,fs).overlap(beam);checked+=1
 if hits:intersections.append({'part':ob.name,'face_pairs':len(hits)})
 ev.to_mesh_clear()
assert not intersections,str(intersections)
scene.collection.children.unlink(col)
fitqa={'radius_m':600,'type':'actual evaluated lower mesh against curved structural beam surface BVH','lower_mesh_objects_checked':checked,'surface_intersections':intersections,'guide_wear_strip_contact_not_tested':True,'wheel_contact_and_native_physics_not_tested':True,'preview_body_lateral_offset_m':offset,'preview_mechanical_cassettes_yaw_and_transverse_shift':True,'preview_plow_inner_lips_opened_to_halfwidth_m':1.50,'copy_on_write_parts':changed,'canonical_v05_locomotive_modified':False,'game_tested':False};(Q/'CURRENT_CURVE_FIT_QA.json').write_text(json.dumps(fitqa,indent=2)+'\n')
bpy.ops.wm.save_as_mainfile(filepath=str(Q/'freight_and_track_kit_v06.blend'),compress=True);print('V06_ACTUAL_LOWER_MESH_R600_TEST_PASS',json.dumps(fitqa),flush=True)
