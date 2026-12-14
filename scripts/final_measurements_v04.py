import bpy,json,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
O=Path('/home/user/design/v04');r=json.loads((O/'mounts_after.json').read_text());rig=bpy.data.objects['army_male_04_rig'];rig.animation_data.action=bpy.data.actions['V03_TEST_neutral'];bpy.context.scene.frame_set(1);bpy.context.view_layer.update();dg=bpy.context.evaluated_depsgraph_get()
def tree(n):
 o=bpy.data.objects[n];e=o.evaluated_get(dg);m=e.to_mesh();t=BVHTree.FromPolygons([o.matrix_world@v.co for v in m.vertices],[tuple(p.vertices) for p in m.polygons]);e.to_mesh_clear();return t
pairs=[]
for a,b in [('V02_id_patch','V02_front_multicurve_insert'),('V02_unit_mark','V02_id_patch'),('V02_terminal_label','V02_terminal_case'),('V02_knee_L_part_mark','V02_knee_L_anatomical_cup'),('V02_knee_R_part_mark','V02_knee_R_anatomical_cup'),('V02_pouch_backing_-1','V02_front_textile_envelope'),('V02_pouch_backing_1','V02_front_textile_envelope'),('V04_helmet_conformal_saddle','army_male_04_stahlhelm_04_male')]:
 o=bpy.data.objects[a];t=tree(b);ds=sorted(t.find_nearest(o.matrix_world@v.co)[3] for v in o.data.vertices);pairs.append({'object':a,'support':b,'min':ds[0],'median':ds[len(ds)//2],'p90':ds[int(.9*len(ds))]})
r['mounts']=pairs;top=[]
for o in bpy.data.objects:
 if o.type!='MESH' or o.hide_render or o.name=='Studio floor' or o.name.startswith('PHYS_'):continue
 o.data.calc_loop_triangles();zero=sum(t.area<1e-10 for t in o.data.loop_triangles);top.append({'object':o.name,'triangles':len(o.data.loop_triangles),'uv_layers':len(o.data.uv_layers),'zero_area_triangles_below_1e-10':zero})
r['topology_screen']=top;r['geometry_totals']={'triangles':sum(x['triangles'] for x in top),'zero_area_triangles_below_1e-10':sum(x['zero_area_triangles_below_1e-10'] for x in top),'objects_without_uv':sum(x['uv_layers']==0 for x in top)}
weights=[]
for o in bpy.data.objects:
 if o.type!='MESH' or o.hide_render or o.name=='Studio floor' or o.name.startswith('PHYS_'):continue
 sums=[sum(g.weight for g in v.groups) for v in o.data.vertices];weights.append({'object':o.name,'vertices':len(o.data.vertices),'unweighted':sum(v<1e-6 for v in sums),'bad_weight_sums':sum(abs(v-1)>1e-5 for v in sums),'max_influences':max((len([g for g in v.groups if g.weight>1e-7]) for v in o.data.vertices),default=0),'finite':all(all(math.isfinite(x) for x in v.co) for v in o.data.vertices),'rig':next((m.object.name for m in o.modifiers if m.type=='ARMATURE' and m.object),None)})
r['weights']=weights;r['weight_summary']={'objects':len(weights),'unweighted':sum(a['unweighted'] for a in weights),'bad_sums':sum(a['bad_weight_sums'] for a in weights),'max_influences':max(a['max_influences'] for a in weights)}
r['measurement_method']='BVH built from evaluated vertices transformed to world coordinates. Distances are surface screening values in model units; median on a thick body is NOT a support clearance.'
(O/'mounts_after.json').write_text(json.dumps(r,indent=2));print('FINAL_GEOMETRY_TOTALS',r['geometry_totals']);print('LABEL_DISTANCES',pairs[:5])
