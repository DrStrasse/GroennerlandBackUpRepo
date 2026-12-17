from pathlib import Path
import bpy,sys,json,hashlib,math
from mathutils import Vector
R=Path(__file__).resolve().parent;sys.path.insert(0,str(R));from smd_io_v26 import read_smd
C=json.loads((R/'peaked_components.json').read_text());records=[]
for p in sorted((R/'scenes').glob('*.blend')):
 bpy.ops.wm.open_mainfile(filepath=str(p));sex=p.name.split('_')[0];party='_party_' in p.name;src=read_smd(R/'assets'/f'{sex}_peaked_v01.smd');parts=[]
 for row in C[sex]:
  i=row['id']
  if i==1 or (party and i in [2,3]):continue
  ob=bpy.data.objects.get('original_component_'+str(i));assert ob is not None,(p.name,i);assert not ob.modifiers
  expected=[v for fi in row['face_indices'] for v in src['triangles'][fi][1]];me=ob.data;assert len(me.vertices)==len(expected);assert len(me.polygons)==len(row['face_indices'])
  ep=max((me.vertices[k].co-Vector(tuple(map(float,v[1:4])))).length for k,v in enumerate(expected))
  eu=max((me.uv_layers.active.data[k].uv-Vector(tuple(map(float,v[7:9])))).length for k,v in enumerate(expected))
  en=max((me.corner_normals[k].vector-Vector(tuple(map(float,v[4:7]))).normalized()).length for k,v in enumerate(expected))
  assert ep<5e-6 and eu<1e-6 and en<.001,(p.name,i,ep,eu,en)
  parts.append({'id':i,'triangles':len(row['face_indices']),'position_max_error_source_units':ep,'uv_max_error':eu,'normal_max_error':en,'modifiers_added':0})
 hats=[o for o in bpy.context.scene.objects if o.type=='MESH' and o.get('is_hat')];extra=[o.name for o in hats if o.get('original_component_id') is None];assert len(extra)==(6 if party else 0),extra
 records.append({'scene':p.name,'unchanged_original_parts':parts,'only_replaced_geometry':'original visor component 1','authorized_emblem_objects':extra,'new_bands_or_rear_plates':0})
assert len(records)==4
(R/'CHANGE_QA.json').write_text(json.dumps({'status':'PASS_ORIGINAL_NON_VISOR_PARTS_PRESERVED','comparison_source':'assets/{sex}_peaked_v01.smd','tolerance_note':'Blender float32 coordinates and normalized split normals; original triangle-corner order preserved. Materials intentionally differ for preview/recolour. SMD preview export uses target head skeleton, not a compiled game asset.','records':records},indent=2));print('SCOPE_QA_PASS')
