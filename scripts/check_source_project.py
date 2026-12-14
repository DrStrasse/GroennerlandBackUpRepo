"""Static Source candidate gate. Never treats parsing as compilation or runtime acceptance."""
from pathlib import Path
import re,json,math,struct,hashlib
R=Path(__file__).resolve().parents[1]
def read_smd(p):
 ls=p.read_text().splitlines();a=ls.index('nodes');b=ls.index('end',a);nodes=ls[a+1:b];a=ls.index('skeleton');b=ls.index('end',a);sk=ls[a+1:b];o={'triangles':0,'materials':set(),'bad_weights':0,'degenerate_uv':0,'split':set()}
 if 'triangles' in ls:
  i=ls.index('triangles')+1
  while ls[i]!='end':
   mat=ls[i];o['materials'].add(mat);uvs=[];o['triangles']+=1
   for j in [1,2,3]:
    v=ls[i+j].split();nums=list(map(float,v));weights=list(zip(map(int,v[10::2]),map(float,v[11::2])));o['bad_weights']+=not weights or len(weights)>3 or abs(sum(w for b,w in weights)-1)>1e-5 or not all(math.isfinite(x) for x in nums) or any(b<0 or b>=len(nodes) for b,w in weights);o['split'].add((mat,tuple(nums[1:9]),tuple(weights)));uvs.append(nums[7:9])
   area=(uvs[1][0]-uvs[0][0])*(uvs[2][1]-uvs[0][1])-(uvs[1][1]-uvs[0][1])*(uvs[2][0]-uvs[0][0]);o['degenerate_uv']+=abs(area)<1e-12;i+=4
 o['split_vertices_upper_bound']=len(o.pop('split'));o['materials']=sorted(o['materials']);o['bone_count']=len(nodes);o['skeleton_sha256']=hashlib.sha256(str((nodes,sk)).encode()).hexdigest();return o
policy=json.loads((R/'source/policy.json').read_text());project=json.loads((R/'source/project.json').read_text());results=[]
for v in project['variants']:
 qc=R/v['qc'];text=qc.read_text();errs=[];warn=[];rows=[];mats=set();hashes=set()
 for ref in sorted(set(re.findall(r'"([^"\n]+\.smd)"',text))):
  p=qc.parent/ref
  if not p.exists():errs.append('Missing SMD: '+ref);continue
  r=read_smd(p);r['file']=ref;rows.append(r);mats.update(r['materials']);hashes.add(r['skeleton_sha256'])
  if r['triangles']>65536 or r['split_vertices_upper_bound']>65536:errs.append('Per-source reference budget exceeded: '+ref)
  if r['bone_count']+1>128 or r['bad_weights']:errs.append('Bone/weight baseline exceeded: '+ref)
 if len(hashes)!=1:errs.append('SMD skeleton/bind mismatch')
 groups=re.findall(r'\$bodygroup\s+"([^"]+)"\s*\{([^}]+)\}',text,re.S|re.I);states=[len(re.findall(r'\bstudio\b|\bblank\b',body)) for name,body in groups];comb=math.prod(states)
 if [name for name,body in groups]!=[f'epaulette_{i:02d}' for i in range(17)]:errs.append('Rank groups do not match required 0..16')
 if comb>2147483647 or len(groups)+1>32:errs.append('Conservative group/state budget exceeded')
 if len(mats)>32:errs.append('Material baseline exceeded')
 root=R/'release/candidate_addon/materials';cd=re.search(r'\$cdmaterials\s+"([^"]+)"',text)[1];tex=[]
 for name in sorted(mats):
  p=root/cd/(name+'.vmt')
  if not p.exists():errs.append('Missing VMT: '+str(p.relative_to(R)));continue
  for ref in re.findall(r'"\$(?:basetexture|bumpmap|phongexponenttexture)"\s+"([^"]+)"',p.read_text(),re.I):
   vf=root/(ref+'.vtf')
   if not vf.exists():errs.append('Missing VTF: '+ref);continue
   data=vf.read_bytes();w,h=struct.unpack_from('<HH',data,16);mips=data[56]
   if data[:4]!=b'VTF\0' or not w or not h or w&(w-1) or h&(h-1):errs.append('Invalid/POT texture: '+ref)
   if mips==1:warn.append('Single-mip diagnostic texture: '+ref)
   tex.append({'path':str(vf.relative_to(R)),'width':w,'height':h,'mips':mips})
 tri=sum(x['triangles'] for x in rows);verts=sum(x['split_vertices_upper_bound'] for x in rows);body=next(x for x in rows if x['file']=='mesh/body.smd')['triangles'];rank=max(x['triangles'] for x in rows if '/rank_' in x['file']);uv=sum(x['degenerate_uv'] for x in rows)
 if verts>65536:errs.append('Project aggregate split-vertex budget exceeded')
 if tri>65536:warn.append('Project all-variant triangle review target exceeded; not claimed as universal per-MDL engine cap')
 if uv:warn.append(f'{uv} degenerate UV triangles require final unwrap/tangent review')
 status=json.loads((qc.parent/'status.json').read_text());result={'variant':v['variant'],'qc':v['qc'],'status':'STATIC_INPUTS_VALID_NOT_RELEASE_READY' if not errs else 'STATIC_INPUTS_NEED_REPAIR','errors':errs,'warnings':warn,'compiled':False,'runtime_accepted':False,'release_ready':False,'aggregate_triangles_all_states':tri,'active_triangles_one_rank_max':body+rank,'aggregate_split_vertices_upper_bound':verts,'bodyparts':len(groups)+1,'group_combinations':comb,'materials':len(mats),'bones_including_implicit_root_estimate':max(x['bone_count'] for x in rows)+1,'known_blockers':status['known_issues'],'meshes':rows,'textures':tex};results.append(result);print(v['variant'],result['status'],tri,'all-tri',body+rank,'active-tri',len(errs),'errors',flush=True)
(R/'reports/source_project.json').write_text(json.dumps(results,indent=2));assert len(results)==8 and all(not x['errors'] for x in results)
