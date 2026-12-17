from pathlib import Path
import bpy,math,json,numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path(__file__).resolve().parent

def gettree(obj):
 dg=bpy.context.evaluated_depsgraph_get();ev=obj.evaluated_get(dg);me=ev.to_mesh(preserve_all_data_layers=True,depsgraph=dg);me.calc_loop_triangles();vs=[v.co.copy() for v in me.vertices];tris=[tuple(t.vertices) for t in me.loop_triangles];tree=BVHTree.FromPolygons(vs,tris,all_triangles=True);ev.to_mesh_clear();return tree,vs,tris

def profile(tree,sex):
 sy=1 if sex=='male' else 1.12;pts=[]
 for d in [4.9,5.0,5.1,5.2,5.3]:
  y=-d*sy;hit=tree.ray_cast(Vector((0,y,100)),Vector((0,0,-1)),100);assert hit[0] is not None,(sex,y);pts.append([y,hit[0].z])
 m,b=np.polyfit([p[0] for p in pts],[p[1] for p in pts],1);return {'centerline_points_yz':pts,'fitted_slope_dz_dy':float(m),'fitted_inclination_degrees':math.degrees(math.atan(abs(float(m))))}
records=[]
for sex in ['male','female']:
 current=R/'scenes'/f'{sex}_gov_peaked_v11.blend'
 if not current.exists():continue
 sy=1 if sex=='male' else 1.12
 bpy.ops.wm.open_mainfile(filepath=str(R/'baseline'/f'{sex}_gov_peaked_v09.blend'))
 oldtree,oldvs,oldtris=gettree(bpy.data.objects['v09_corrected_original_visor']);oldprofile=profile(oldtree,sex)
 samples=[]
 for tri in oldtris:
  p=sum((oldvs[i] for i in tri),Vector())/3
  if p.y<-4.85*sy and abs(p.x)<2.0:
   samples.append(p)
 bpy.ops.wm.open_mainfile(filepath=str(R/'comparison'/f'{sex}_gov_peaked_v10.blend'))
 tenprofile=profile(gettree(bpy.data.objects['v10_original_cap_with_welded_visor'])[0],sex)
 bpy.ops.wm.open_mainfile(filepath=str(current));tree,vs,tris=gettree(bpy.data.objects['v11_original_cap_with_welded_visor']);newprofile=profile(tree,sex)
 errors=[tree.find_nearest(p+Vector((0,0,-.08)))[3] for p in samples]
 zerrors=[b[1]-a[1]+.08 for a,b in zip(oldprofile['centerline_points_yz'],newprofile['centerline_points_yz'])]
 angle_error=abs(oldprofile['fitted_inclination_degrees']-newprofile['fitted_inclination_degrees'])
 assert max(errors)<.001,(sex,'visible surface changed',max(errors))
 assert max(abs(x) for x in zerrors)<.0001 and angle_error<.01,(sex,angle_error,zerrors)
 rec={'sex':sex,'V09':oldprofile,'V10':tenprofile,'V11':newprofile,'V11_rotation_relative_to_V09_centerline_degrees':angle_error,'V11_vertical_translation_source_units':-.08,'V11_vertical_translation_mm':2.032,'independent_V09_visible_surface_samples':len(samples),'max_translated_surface_distance_source_units':max(errors),'max_centerline_translation_error_source_units':max(abs(x) for x in zerrors),'sampling_region':'Front working surface, outside the two hidden attachment rows; original surface including thickness is tested, not just a declared transform.'};records.append(rec);print('INCLINATION_PASS',sex,'V09',oldprofile['fitted_inclination_degrees'],'V10',tenprofile['fitted_inclination_degrees'],'V11',newprofile['fitted_inclination_degrees'],'max_surface_error',max(errors),flush=True)
assert len(records)==2
(R/'INCLINATION_QA.json').write_text(json.dumps({'status':'PASS_V09_INCLINATION_WITH_VERTICAL_TRANSLATION_ONLY','method':'Independent ray-sampled centerline profiles and triangle-center surface distances against packed V09 source; V10 measured for comparison. Angle is a regression on the curved centerline, not an absolute design specification.','records':records},indent=2))
