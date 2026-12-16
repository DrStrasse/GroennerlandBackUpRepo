"""Validate complete railway sources; optionally run the user's native GMod StudioMDL.
Python 3.8+ standard library. Validation is not a native compile or game test.
"""
from pathlib import Path
import argparse,json,hashlib,re,math,struct,subprocess,shutil,time,datetime,sys
ROOT=Path(__file__).resolve().parent

def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()

def smd_check(p,collision=False):
 tris=0;materials=set();inside=False;vertex=0;unique=set();norm_min=1;norm_max=1;lo=[math.inf]*3;hi=[-math.inf]*3
 raw=p.read_text();nodes_part=raw.split('nodes\n',1)[1].split('end',1)[0];node_ids={int(x.split()[0]) for x in nodes_part.splitlines() if x.strip()}
 assert 0 in node_ids,p
 with p.open() as f:
  assert f.readline().strip()=='version 1',p
  for line in f:
   line=line.strip()
   if line=='triangles':inside=True;continue
   if not inside:continue
   if line=='end':break
   if vertex==0:materials.add(line);current_material=line;vertex=3;tris+=1;continue
   words=line.split();assert len(words)==12,(p,words)
   bone=int(words[0]);assert bone in node_ids and words[9]=='1' and int(words[10])==bone and abs(float(words[11])-1)<1e-6,(p,words)
   v=[float(x) for x in words[1:9]];assert all(math.isfinite(x) for x in v),p
   normal=math.sqrt(sum(x*x for x in v[3:6]));assert .98<normal<1.02,(p,normal)
   norm_min=min(norm_min,normal);norm_max=max(norm_max,normal)
   for i in range(3):lo[i]=min(lo[i],v[i]);hi[i]=max(hi[i],v[i])
   unique.add((current_material,*v));vertex-=1
 assert vertex==0,p
 assert tris>0 or p.name=='idle.smd',p
 return {'triangles':tris,'materials':sorted(materials),'unique_vertex_records_upper_bound':len(unique),'bounds_su':[lo,hi] if tris else None}

def validate(deep=True):
 manifest=json.loads((ROOT/'source_manifest.json').read_text(encoding='utf-8'));bad=[]
 for row in manifest['files']:
  p=ROOT/row['path']
  if not p.is_file() or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:bad.append(row['path'])
 if bad:raise RuntimeError('Files missing/changed: '+', '.join(bad))
 models=json.loads((ROOT/'metadata/models.json').read_text());stats={};vtfs=0
 for p in (ROOT/'materials').rglob('*.vtf'):
  h=p.read_bytes()[:80];assert h[:4]==b'VTF\0' and struct.unpack_from('<II',h,4)==(7,2),p
  w,ht=struct.unpack_from('<HH',h,16);n=h[56];assert n==int(math.log2(max(w,ht)))+1,p
  assert struct.unpack_from('<I',h,52)[0]==0,p
  expected=80+sum(max(1,w>>i)*max(1,ht>>i)*4 for i in range(n));assert p.stat().st_size==expected,p;vtfs+=1
 for row in models:
  used_materials=set();qc=ROOT/row['qc'];text=qc.read_text();assert '$modelname "'+row['model'][7:]+'"' in text
  assert '$collisionmodel' in text and len(row['mesh_parts'])<=32
  for filename in set(re.findall(r'"([^"\n]+\.smd)"',text)):
   p=qc.parent/filename;assert p.is_file(),p
   if deep:
    st=smd_check(p,filename=='collision.smd');stats[str(p.relative_to(ROOT))]=st
    if filename not in ('idle.smd','collision.smd'):
     used_materials.update(st['materials'])
     assert st['unique_vertex_records_upper_bound']<=22000,(p,st['unique_vertex_records_upper_bound'])
     for mat in st['materials']:assert (ROOT/'materials/models/groennerland/railway_v07'/(mat+'.vmt')).is_file(),mat
  assert len(used_materials)<=32,(row['name'],'material limit',len(used_materials))
 for p in (ROOT/'materials').rglob('*.vmt'):
  for ref in re.findall(r'"\$basetexture"\s+"([^"]+)"',p.read_text()):assert (ROOT/'materials'/(ref+'.vtf')).is_file(),ref
 return models,{'status':'PASS','models':len(models),'vtf':vtfs,'smd_files_checked':len(stats),'compiler_executed':False,'game_executed':False,'smd':stats}

def main():
 a=argparse.ArgumentParser(description=__doc__);a.add_argument('--dry-run',action='store_true');a.add_argument('--quick',action='store_true');a.add_argument('--studiomdl',type=Path);a.add_argument('--game',type=Path);a.add_argument('--model',action='append',help='Exact model name; repeat to compile a subset');a.add_argument('--install-materials',action='store_true');a.add_argument('--fastbuild',action='store_true',help='Optional DX90-only build: skip legacy VTX outputs; not default');x=a.parse_args()
 models,qa=validate(not x.quick)
 if x.model:
  names=set(x.model);known={r['name'] for r in models}
  if names-known:a.error('Unknown model: '+str(names-known))
  models=[r for r in models if r['name'] in names]
 if x.dry_run:
  print(json.dumps({k:v for k,v in qa.items() if k!='smd'},indent=2));return
 if not x.studiomdl or not x.studiomdl.is_file():a.error('Supply --studiomdl path to GMod bin/studiomdl.exe')
 if not x.game or not (x.game/'gameinfo.txt').is_file():a.error('--game must be GarrysMod/garrysmod containing gameinfo.txt')
 compiler=x.studiomdl.resolve();game=x.game.resolve();logs=ROOT/'compile_logs'/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f');logs.mkdir(parents=True)
 for src in (ROOT/'materials').rglob('*'):
  if not src.is_file():continue
  dst=game/'materials'/src.relative_to(ROOT/'materials')
  if x.install_materials:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
  if not dst.is_file() or sha(src)!=sha(dst):a.error('Material absent/different: '+str(dst)+'; use --install-materials')
 receipts=[]
 for row in models:
  qc=(ROOT/row['qc']).resolve();base=game/Path(row['model']).with_suffix('');exts=['.mdl','.vvd','.dx90.vtx','.phy'];required=[Path(str(base)+e) for e in exts]
  # Quarantine older output so a failed run can never pass on stale files.
  old=logs/'previous_outputs'/row['name']
  for ext in exts+['.dx80.vtx','.sw.vtx','.vtx','.ani']:
   f=Path(str(base)+ext)
   if f.exists():old.mkdir(parents=True,exist_ok=True);shutil.move(str(f),str(old/f.name))
  log=logs/(row['name']+'.log');start=time.time()
  with log.open('wb') as f:r=subprocess.run([str(compiler),'-nop4']+(['-fastbuild'] if x.fastbuild else [])+['-game',str(game),str(qc)],cwd=qc.parent,stdout=f,stderr=subprocess.STDOUT)
  txt=log.read_text(errors='replace');errors=bool(re.search(r'(?im)^\s*(ERROR|FATAL)\b|EXCEPTION_ACCESS_VIOLATION|Aborted Processing',txt));fresh=all(p.is_file() and p.stat().st_mtime>=start-3 for p in required);match=False
  if fresh:
   mdl,vvd,vtx=[p.read_bytes() for p in required[:3]];match=len(mdl)>80 and len(vvd)>16 and len(vtx)>24 and mdl[:4]==b'IDST' and vvd[:4]==b'IDSV' and mdl[8:12]==vvd[8:12]==vtx[16:20]
  ok=r.returncode==0 and not errors and fresh and match
  receipt={'fastbuild':x.fastbuild,'model':row['model'],'qc_sha256':sha(qc),'compiler_sha256':sha(compiler),'returncode':r.returncode,'log_errors':errors,'fresh_outputs':fresh,'mdl_vvd_vtx_checksums_match':match,'successful':ok,'game_executed':False,'warnings':[ln for ln in txt.splitlines() if 'warning' in ln.lower()],'files':[]}
  if ok:
   for src in required:
    dst=ROOT/'addon'/src.relative_to(game);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);receipt['files'].append({'path':str(dst.relative_to(ROOT)),'bytes':dst.stat().st_size,'sha256':sha(dst)})
  receipts.append(receipt);(logs/'runs.json').write_text(json.dumps(receipts,indent=2))
  if not ok:raise SystemExit('FAILED: '+row['name']+'; read '+str(log)+'. Old outputs retained in previous_outputs.')
  print('PASS native compiler/output checks:',row['name'])
 shutil.copytree(ROOT/'materials',ROOT/'addon/materials',dirs_exist_ok=True)
 print('Compiled files collected in addon/. Native compile success is NOT in-game physics acceptance. Test the game checklist.')
if __name__=='__main__':main()
