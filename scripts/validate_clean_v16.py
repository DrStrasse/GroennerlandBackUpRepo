from pathlib import Path
import json,re,hashlib,csv,numpy as np
from scipy.spatial import cKDTree
from smdkit_v16 import read_smd,write_smd,weights
R=Path(__file__).resolve().parents[1];C=R/'compile/v16';Q=R/'reports/v16';ns={};exec((R/'scripts/validate_source_v11.py').read_text().split('allreports=[]')[0],ns);parse=ns['parse'];rows=[]
for qc in sorted((C/'modelsrc').rglob('*.qc')):
 D=qc.parent;t=qc.read_text();errors=[];warnings=[];refs=re.findall(r'"([^"\n]+\.(?:smd|vta|qci))"',t,re.I);locals_={p.name for p in D.iterdir() if p.is_file()};expected=set(refs)|{qc.name};garbage=sorted(locals_-expected);assert not garbage,(qc,garbage)
 for r in refs:
  if '/' in r or '\\' in r:errors.append('Non-flat local reference '+r)
  if not (D/r).is_file():errors.append('Missing local file '+r)
 nodes=None;meshes=[];mats=set();removed={};bones=0
 for p in sorted(D.glob('*.smd')):
  d=read_smd(p);normalized=0
  for m,vs in d['triangles']:
   for v in vs:
    ws=sorted(weights(v),key=lambda x:-x[1])[:3];tot=sum(w for i,w in ws)
    if len(weights(v))>3 or abs(tot-1)>5e-7:
     assert tot>0;micro=[round(w/tot*1000000) for i,w in ws];micro[0]+=1000000-sum(micro);v[9:]=[str(len(ws))]+[s for (i,w),u in zip(ws,micro) for s in (str(i),f'{u/1000000:.6f}')];normalized+=1
  before=len(d['triangles']);clean=[]
  for m,vs in d['triangles']:
   ps=np.array([list(map(float,v[1:4])) for v in vs]);cross=np.cross(ps[1]-ps[0],ps[2]-ps[0])
   if np.dot(cross,cross)>=1e-16:clean.append((m,vs))
  if len(clean)!=before or normalized:d['triangles']=clean;write_smd(p,d)
  removed[p.name]=before-len(clean);rr,n,sk=parse(p);bones=len(n)
  if nodes is None:nodes=n
  if n!=nodes:errors.append('Bone hierarchy mismatch '+p.name)
  for k in ['bad_weights','bad_bone_indices','degenerate_triangles','nonfinite']:
   if rr.get(k):errors.append(p.name+': '+k+' '+str(rr[k]))
  if p.name not in ['physics.smd','idle.smd','ragdoll.smd']:
   mats.update(rr['materials'])
   if rr['triangles']>65536 or rr.get('split_vertices_upper_bound',0)>65536:errors.append('Per-SMD review budget '+p.name)
  if rr.get('degenerate_uv_triangles') and p.name!='physics.smd':warnings.append(p.name+': UV-degenerate '+str(rr['degenerate_uv_triangles']))
  meshes.append(rr)
 if bones>128:errors.append('Skeleton exceeds reference bone review budget')
 if len(mats)>32:errors.append('Material count exceeds 32')
 vta_report=None
 if (D/'face.vta').exists():
  s=[l.strip() for l in (D/'face.vta').read_text().splitlines()];s=s[s.index('vertexanimation')+1:];frames={};f=None
  for l in s:
   if l=='end':break
   if l.startswith('time '):f=int(l.split()[1]);frames[f]={}
   else:x=l.split();frames[f][int(x[0])]=np.array(list(map(float,x[1:7])))
  hd=read_smd(D/'head.smd');ps=np.array([list(map(float,v[1:4])) for _,vs in hd['triangles'] for v in vs]);neutral=np.array([v[:3] for v in frames[0].values()]);dist=float(max(cKDTree(ps).query(neutral)[0]));maxdelta=0
  for f,values in frames.items():
   for i,v in values.items():
    if i not in frames[0] or not np.isfinite(v).all():errors.append('Invalid VTA vertex/frame')
    maxdelta=max(maxdelta,float(np.linalg.norm(v[:3]-frames[0][i][:3])))
  needed=set(map(int,re.findall(r'\bframe\s+(\d+)',t)))
  if needed-set(frames):errors.append('QC references missing VTA frames')
  if dist>.001:errors.append('VTA neutral does not match head')
  if not maxdelta:errors.append('Empty/no-op VTA')
  vta_report={'frames':len(frames),'neutral_vertices':len(neutral),'head_match_max':dist,'max_animation_displacement':maxdelta,'qc_frames_present':sorted(needed)}
 runtime=re.search(r'\$cdmaterials\s+"([^"]+)"',t)[1].rstrip('/');modelname=re.search(r'\$modelname\s+"([^"]+)"',t)[1];external_textures=[]
 for name in mats:
  p=C/'addon/materials'/runtime/(name+'.vmt')
  if not p.exists():errors.append('Missing VMT '+name);continue
  txt=re.sub(r'//[^\n]*','',p.read_text())
  for key,val in re.findall(r'"(\$[^"\n]+)"\s+"([^"\n]+)"',txt):
   if key.lower() not in ['$basetexture','$bumpmap','$iris','$ambientoccltexture','$envmap','$corneatexture','$lightwarptexture','$detail','$phongexponenttexture']:continue
   val=val.replace('\\','/')
   if val.lower().startswith('engine/') or val.lower()=='env_cubemap':external_textures.append(val);continue
   if not (C/'addon/materials'/(val+'.vtf')).is_file():errors.append('Missing VTF '+val)
 tris=sum(m['triangles'] for m in meshes if m['file'] not in ['physics.smd','ragdoll.smd','idle.smd']);split=sum(m.get('split_vertices_upper_bound',0) for m in meshes if m['file']!='physics.smd')
 if tris>65536:warnings.append('All-state triangles exceed conservative 65536 review target, not a universal per-model hard limit')
 if split>65536:warnings.append('All-state split upper bound exceeds conservative review target; per-state/compiler review needed')
 row={'qc':qc.relative_to(C).as_posix(),'folder':D.relative_to(C).as_posix(),'variant':D.relative_to(C/'modelsrc').as_posix().replace('/','_'),'modelname':modelname,'cdmaterials':runtime+'/','local_inputs_complete':not errors,'errors':errors,'warnings':warnings,'local_files':sorted(locals_),'vta':vta_report,'bones':bones,'physics_triangles':next(m['triangles'] for m in meshes if m['file']=='physics.smd'),'mesh_reports':meshes,'export_zero_area_removed':removed,'external_animation_models':re.findall(r'\$includemodel\s+"([^"]+)"',t),'external_engine_textures':sorted(set(external_textures)),'compiled':False,'production_ready':False,'limits':'Local completeness and static checks only; external game assets resolved by the real installed compiler/game, runtime and articulation remain untested.'};rows.append(row);print('V16_LOCAL_CHECK',row['variant'],not errors,errors,flush=True)
assert len(rows)==15,('Expected 11 human + 4 cyborg sets',len(rows));assert all(r['local_inputs_complete'] for r in rows),[(r['variant'],r['errors']) for r in rows if r['errors']]
(C/'index.json').write_text(json.dumps({'stage':'COMPLETE_LOCAL_COMPILER_INPUTS_UNCOMPILED','variants':rows,'compiled_models':[],'production_ready_models':[]},ensure_ascii=False,indent=2));(Q/'local_validation.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
with (C/'paths.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=['variant','qc','modelname','cdmaterials'],extrasaction='ignore');w.writeheader();w.writerows(rows)
print('V16_ALL_LOCAL_INPUTS_VALIDATED',len(rows),flush=True)
