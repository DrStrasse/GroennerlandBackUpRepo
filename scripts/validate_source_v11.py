"""Parse exported SMDs/QCs, encode actual RGBA VTF 7.2 and check workbench dependencies."""
from pathlib import Path
import json,math,hashlib,struct,re
from PIL import Image
R=Path('/home/user');O=R/'design/v11/source'
def vtf(p):
 im=Image.open(p).convert('RGBA');w,h=im.size;header=bytearray(80);struct.pack_into('<4sIIIHHIHH',header,0,b'VTF\0',7,2,80,w,h,0x00000100,1,0);struct.pack_into('<3f',header,32,.2,.2,.2);struct.pack_into('<fIBI',header,48,1.,0,1,0xffffffff);struct.pack_into('<BBH',header,61,0,0,1);out=p.with_suffix('.vtf');out.write_bytes(header+im.tobytes());return {'file':out.name,'width':w,'height':h,'sha256':hashlib.sha256(out.read_bytes()).hexdigest()}
def parse(p):
 lines=p.read_text().splitlines();a=lines.index('nodes');b=lines.index('end',a);nodes=lines[a+1:b];sk=lines.index('skeleton');se=lines.index('end',sk);skeleton=lines[sk+1:se];out={'file':p.name,'bones':len(nodes),'triangles':0,'materials':set(),'bad_weights':0,'bad_bone_indices':0,'degenerate_triangles':0,'degenerate_uv_triangles':0,'nonfinite':0,'render_vertex_keys':set(),'position_keys':set()}
 if 'triangles' not in lines:
  out['materials']=[];out.pop('render_vertex_keys');out.pop('position_keys');return out,nodes,skeleton
 i=lines.index('triangles')+1
 while i<len(lines) and lines[i]!='end':
  mat=lines[i];out['materials'].add(mat);rows=[];uvs=[];out['triangles']+=1
  for j in range(3):
   vals=lines[i+1+j].split();nums=list(map(float,vals));out['nonfinite']+=not all(math.isfinite(v) for v in nums);pos=tuple(nums[1:4]);normal=tuple(nums[4:7]);uv=tuple(nums[7:9]);rows.append(pos);uvs.append(uv);weights=list(zip(map(int,vals[10::2]),map(float,vals[11::2]))) if len(vals)>9 else [(int(vals[0]),1.)]
   out['bad_weights']+=len(weights)>3 or abs(sum(w for b,w in weights)-1)>1e-5 or any(w<0 for b,w in weights);out['bad_bone_indices']+=any(b<0 or b>=len(nodes) for b,w in weights);out['position_keys'].add(pos);out['render_vertex_keys'].add((pos,normal,uv,tuple(weights),mat))
  ab=[rows[1][k]-rows[0][k] for k in range(3)];ac=[rows[2][k]-rows[0][k] for k in range(3)];cross=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]];out['degenerate_triangles']+=sum(x*x for x in cross)<1e-16
  area=(uvs[1][0]-uvs[0][0])*(uvs[2][1]-uvs[0][1])-(uvs[1][1]-uvs[0][1])*(uvs[2][0]-uvs[0][0]);out['degenerate_uv_triangles']+=abs(area)<1e-12
  i+=4
 out['unique_positions']=len(out.pop('position_keys'));out['split_vertices_upper_bound']=len(out.pop('render_vertex_keys'));out['materials']=sorted(out['materials']);return out,nodes,skeleton
allreports=[]
for D in sorted(p for p in O.iterdir() if p.is_dir()):
 if not (D/'export_report.json').exists():continue
 textures=[vtf(p) for p in D.rglob('*.png')];reports=[];nodes0=None;sk0=None;names=set();err=[]
 for p in sorted(D.glob('*.smd')):
  r,nodes,sk=parse(p)
  if nodes0 is None:nodes0,sk0=nodes,sk
  if nodes!=nodes0 or sk!=sk0:err.append('Skeleton mismatch: '+p.name)
  for k in ['bad_weights','bad_bone_indices','degenerate_triangles','nonfinite']:
   if r.get(k):err.append(f'{p.name}: {k}={r[k]}')
  names.update(r.get('materials',[]));reports.append(r)
 for name in names:
  paths=list(D.rglob(name+'.vmt'))
  if len(paths)!=1:err.append('Missing/ambiguous material: '+name)
  elif not paths[0].with_suffix('.vtf').exists():err.append('Missing VTF: '+name)
 qc=(D/'uniform_diagnostic.qc').read_text();refs=re.findall(r'"([^"\n]+\.smd)"',qc)
 for ref in refs:
  if not (D/ref).exists():err.append('Missing QC reference: '+ref)
 rankgroups=re.findall(r'\$bodygroup "epaulette_(\d+)"',qc)
 if rankgroups!=[f'{i:02d}' for i in range(17)]:err.append('Not exactly 17 ordered bodygroups')
 split=sum(r.get('split_vertices_upper_bound',0) for r in reports);positions=sum(r.get('unique_positions',0) for r in reports)
 if split>65536:err.append('Diagnostic aggregate split vertex upper bound exceeds 65536; optimization required')
 report={'variant':D.name,'status':'STATIC_DEPENDENCIES_CHECKED_NOT_COMPILED' if not err else 'EXPORT_NEEDS_CORRECTION','errors':err,'source_material_count':len(names),'all_smd_skeletons_identical':not any('Skeleton' in e for e in err),'requested_independent_rank_bodygroups':len(rankgroups),'aggregate_unique_positions':positions,'aggregate_split_vertices_upper_bound':split,'textures':textures,'meshes':reports,'not_tested':['studiomdl compilation','Crowbar execution','Source engine material appearance','VTA/eyeball controls','animation/ragdoll runtime']}
 (D/'static_verification.json').write_text(json.dumps(report,indent=2));allreports.append({k:v for k,v in report.items() if k not in ['meshes','textures']});print(D.name,report['status'],split,'vertices',len(names),'materials',err,flush=True)
(O/'VERIFICATION.json').write_text(json.dumps(allreports,indent=2))
