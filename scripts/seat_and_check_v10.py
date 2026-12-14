import bpy,json,math,bmesh
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v10');role=Path(bpy.data.filepath).stem;records=[];seen=set()
for o in bpy.data.objects:
 if not o.name.startswith(('V10_RANK_','V10_LIB_')) or o['rank_id']<9 or o.data.as_pointer() in seen:continue
 seen.add(o.data.as_pointer());me=o.data;me.calc_loop_triangles();reg=me.attributes['V10_region'];ids=me.attributes['V10_device_id'];gids=[0]+sorted({ids.data[p.index].value for p in me.polygons if reg.data[p.index].value==4})
 def tree():return BVHTree.FromPolygons([v.co for v in me.vertices],[tuple(p.vertices) for p in me.polygons if reg.data[p.index].value in [2,3]])
 def samples(gid):
  pts=[];normal=Vector((0,0,0))
  for tri in me.loop_triangles:
   pi=tri.polygon_index
   if tri.normal.z>-.25:continue
   if gid==0:
    if reg.data[pi].value!=6:continue
    poly=me.polygons[pi];coords=[me.vertices[i].co for i in poly.vertices]
    if max((v-coords[0]).length for v in coords)<.30:continue
   elif reg.data[pi].value!=4 or ids.data[pi].value!=gid:continue
   a,b,c=[me.vertices[i].co for i in tri.vertices];normal-=tri.normal
   n=max(2,min(24,math.ceil(max((a-b).length,(b-c).length,(c-a).length)/.045)))
   for i in range(n+1):
    for j in range(n+1-i):pts.append(a+(b-a)*(i/n)+(c-a)*(j/n))
  return pts,normal.normalized() if normal.length>.01 else Vector((0,0,1))
 tr=tree()
 def gaps(gid):
  pts,n=samples(gid);out=[]
  for p in pts:
   hit,*_=tr.ray_cast(Vector((p.x,p.y,85)),Vector((0,0,-1)),100)
   if hit is not None:out.append(p.z-hit.z)
  return out,n
 for gid in gids:
  initial,n=gaps(gid);moved=0
  for it in range(3):
   gg,n=gaps(gid)
   if not gg or abs(min(gg)-.009)<=.0015:break
   delta=(.009-min(gg))/max(.45,n.z);delta=max(-.20,min(delta,.20));moved+=delta;surface={i for p in me.polygons if (reg.data[p.index].value==6 if gid==0 else reg.data[p.index].value==4 and ids.data[p.index].value==gid) for i in p.vertices};mount={i for p in me.polygons if reg.data[p.index].value==5 and ids.data[p.index].value==gid for i in p.vertices}
   projs=[me.vertices[i].co.dot(n) for i in mount];mid=(min(projs)+max(projs))/2 if projs else 0
   selected=surface|{i for i in mount if me.vertices[i].co.dot(n)>mid}
   for i in selected:me.vertices[i].co+=n*delta
   me.update();me.calc_loop_triangles()
  gg,n=gaps(gid);records.append({'object':o.name,'group':gid,'sample_count':len(gg),'initial_minimum_vertical_gap':min(initial) if initial else None,'final_minimum_vertical_gap':min(gg) if gg else None,'rigid_lift_units':moved,'sampled_penetration':bool(gg) and min(gg)<-.0001})
 # Static new mesh sanity. Ignore intentional hidden stem/underlay contact; no full self-intersection claim.
 me.calc_loop_triangles()
for row in records:
 if row['sampled_penetration']:raise RuntimeError('Remaining sampled device/braid penetration: '+str(row))
bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=bpy.data.filepath,compress=True)
report={'role':role,'unique_fitted_meshes_checked':len(seen),'device_groups':records,'all_sampled_surface_gaps_nonnegative':all(not r['sampled_penetration'] for r in records),'scope':'Barycentric samples on downward-facing visible insignia faces against actual fitted braid/loop top surface. Intentional mounting stems excluded. Not full self-collision or GMod acceptance.'}
(O/(role+'_v10_seating.json')).write_text(json.dumps(report,indent=2));print('V10_FITTED_SEATING_VERIFIED',role,len(records),flush=True)
