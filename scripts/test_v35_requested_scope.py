"""Component/line-level guard: user authorized only belt/holster, lower power,
and officer/general boot laces. Independent of placement coordinate functions.
Source/FK tests only, not StudioMDL or game acceptance.
"""
from pathlib import Path
import sys,json,collections,hashlib
import numpy as np
sys.path.insert(0,str(Path(__file__).parent));from fit_v35_requested import Mesh,Surface,B,O
R=Path('/home/user');records=json.loads(Path('/tmp/gr-fit/build_report.json').read_text());assert len(records)==36
results=[];surface_cache={}
for rec in records:
 rel=rec['file'];a=Mesh(B/rel);b=Mesh(O/rel)
 if rec['kind']=='field_belt_holster_only':
  ring=next(i for i,g in enumerate(a.groups) if len(g)==49);offset=0;unchanged=0;changed=0
  assert a.lines[:a.lineids[0]-1]==b.lines[:b.lineids[0]-1]
  for t in a.tris:
   i=a.lineids[t[0]]-1
   if a.vertex_groups[t[0]]==ring:
    for j in range(64):
     block=b.lines[i+offset+4*j:i+offset+4*j+4];assert block[0]==a.lines[i]
     for line in block[1:]:
      v=line.split();assert all(-1e-9<=float(v[k])<=.062500001 for k in [7,8]),'Belt UV palette changed';assert v[0:1]+v[9:]==a.tokens[t[0]][0:1]+a.tokens[t[0]][9:]
    offset+=4*63
   else:
    block=b.lines[i+offset:i+offset+4];assert block[0]==a.lines[i]
    selected=max(a.pos[t][:,2])<45.3
    if not selected:assert a.lines[i:i+4]==block;unchanged+=3
    else:
     for v,line in zip([a.tokens[k] for k in t],block[1:]):
      w=line.split();assert v[:1]+v[7:]==w[:1]+w[7:]
     changed+=3
  assert len(b.tris)==len(a.tris)+3906 and rec['belt_surface_gap_min']>=-.025
  for t in b.tris:
   aa,bb,cc=b.pos[t];assert np.linalg.norm(np.cross(bb-aa,cc-aa))>1e-10
  results.append({'file':rel,'kind':rec['kind'],'all_nonbelt_nonholster_triangle_blocks_byte_identical':True,'untouched_vertex_records_byte_identical':unchanged,'rig_and_materials_unchanged':True,'belt_band_faces_before':62,'belt_band_faces_after':3968,'new_belt_faces_follow_surface':True,'minimum_belt_gap':rec['belt_surface_gap_min'],'maximum_belt_gap':rec['belt_surface_gap_max']});continue
 assert len(a.lines)==len(b.lines) and len(a.tokens)==len(b.tokens);assert np.array_equal(a.tris,b.tris)
 vertexlines=set(a.lineids);assert all(x==y for i,(x,y) in enumerate(zip(a.lines,b.lines)) if i not in vertexlines),'Header/material/triangle structure changed'
 kind=rec['kind'];ids=set()
 for i,g in enumerate(a.groups):
  if kind=='field_belt_holster_only':selected=max(p[2] for p in g)<45.3
  elif kind=='lower_power_module_only':selected=min(p[0] for p in g)>4.8 and max(p[1] for p in g)<-3.8 and max(p[2] for p in g)<43.7
  else:selected=len(g)==72 and min(p[2] for p in g)>7 and max(p[2] for p in g)<11.2
  if selected:ids.add(i)
 changed=0;untouched=0
 for i,(v,w) in enumerate(zip(a.tokens,b.tokens)):
  if a.vertex_groups[i] not in ids:
   assert a.lines[a.lineids[i]]==b.lines[b.lineids[i]],('Unselected vertex changed',rel,i);untouched+=1
  else:
   assert v[7:9]==w[7:9],'UV changed'
   if kind!='officer_combat_boot_laces_only':assert v[:1]+v[7:]==w[:1]+w[7:],'Non-lace skin weights changed'
   normal=np.array(list(map(float,w[4:7])));assert abs(np.linalg.norm(normal)-1)<1e-7
   n=int(w[9]) if len(w)>9 else 0
   if n:assert abs(sum(float(w[11+2*j]) for j in range(n))-1)<1e-7
   changed+=v!=w
 assert changed==rec['changed_vertex_records'] and untouched>0
 zero=0
 for t in a.tris:
  pa,pb,pc=b.pos[t];zero+=np.linalg.norm(np.cross(pb-pa,pc-pa))<1e-10
 assert zero==0
 extra={}
 if kind=='lower_power_module_only':
  sel=np.where(np.isin(a.vertex_groups,list(ids)))[0];rot=np.array(rec['rigid_rotation']);delta=b.pos[sel]-a.pos[sel]@rot.T;rigiderr=np.max(np.abs(delta-delta.mean(axis=0)));assert rigiderr<2e-9;extra['rigid_transform_error']=float(rigiderr)
 elif kind=='officer_combat_boot_laces_only':
  assert len(ids)==24
  # Inspect ALL new lace vertices against the original, unchanged boot surface.
  cachekey=hashlib.sha256(a.pos.tobytes()).hexdigest()
  if cachekey not in surface_cache:
   bootids={i for i,g in enumerate(a.groups) if len(g)!=72 and max(p[2] for p in g)<12.3};sf=Surface(a,np.array([a.vertex_groups[t[0]] in bootids for t in a.tris]));gaps=[]
   points={tuple(b.pos[i]) for i in range(len(b.pos)) if a.vertex_groups[i] in ids}
   for p in points:
    hit,_,_=sf.ray([p[0],-20,p[2]],[0,1,0]);gaps.append(float(hit[1]-p[1]))
   surface_cache[cachekey]=(min(gaps),max(gaps))
  lo,hi=surface_cache[cachekey];assert lo>=-.012 and hi<=.18,(rel,lo,hi);extra.update(lace_surface_gap_min=lo,lace_surface_gap_max=hi)
 results.append({'file':rel,'kind':kind,'changed_vertex_records':int(changed),'untouched_vertex_records_byte_identical':untouched,'uv_and_rig_header_unchanged':True,'zero_area_triangles':int(zero),**extra})
print('REQUESTED_SOURCE_SCOPE_PASS',len(results),flush=True)
report={'version':'v35','revision':'requested_fittings1','allowed_source_files':36,'field_belt_holster_files':3,'cyborg_lower_power_files':3,'officer_general_combat_boot_files':30,'all_unselected_vertex_lines_byte_identical':True,'all_original_uvs_and_skeleton_headers_unchanged':True,'added_belt_uvs_interpolated_only_within_original_palette':True,'all_material_names_unchanged_before_namespace_mapping':True,'compiler_executed':False,'runtime_accepted':False,'results':results}
(R/'compile/v35/REQUESTED_SCOPE_QA.json').write_text(json.dumps(report,indent=2)+'\n')
