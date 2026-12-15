"""Build this standalone GMod prop addon with YOUR native StudioMDL.
Standard-library Python 3 only. --dry-run checks source hashes; executes no compiler.
"""
from pathlib import Path
import argparse,json,hashlib,subprocess,sys,time,re,shutil,struct,math
ROOT=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def validate():
 manifest=json.loads((ROOT/'source_manifest.json').read_text());bad=[]
 for row in manifest['files']:
  p=ROOT/row['path']
  if not p.is_file() or p.stat().st_size!=row['bytes'] or sha(p)!=row['sha256']:bad.append(row['path'])
 if bad:raise SystemExit('Source missing/changed vs delivered manifest: '+', '.join(bad))
 for p in (ROOT/'materials').rglob('*.vtf'):
  h=p.read_bytes()[:80];assert h[:4]==b'VTF\0';w,ht=struct.unpack_from('<HH',h,16);n=h[56];flags=struct.unpack_from('<I',h,20)[0];assert n==int(math.log2(max(w,ht)))+1 and not flags&0x300;size=80
  for i in range(n):size+=max(1,w>>i)*max(1,ht>>i)*4
  assert p.stat().st_size==size,p
 index=json.loads((ROOT/'build_index.json').read_text());assert len(index['variants'])==2
 for r in index['variants']:
  q=ROOT/r['qc'];text=q.read_text();assert '$staticprop' in text and '$collisionmodel' in text
  for name in re.findall(r'"([^"\n]+\.smd)"',text):assert (q.parent/name).is_file(),name
  assert '$modelname "'+r['model'].removeprefix('models/')+'"' in text
 return index
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--studiomdl',type=Path);p.add_argument('--game',type=Path);p.add_argument('--size',choices=['100','200','all'],default='all');p.add_argument('--dry-run',action='store_true');p.add_argument('--install-materials',action='store_true');a=p.parse_args();index=validate();rows=[r for r in index['variants'] if a.size=='all' or str(r['height_cm'])==a.size]
if a.dry_run:
 print(json.dumps({'source_validation':'PASS','native_compiler_executed':False,'selected_QC':[r['qc'] for r in rows],'expected_models':[r['model'] for r in rows]},indent=2));raise SystemExit(0)
if not a.studiomdl or not a.studiomdl.is_file():p.error('Supply --studiomdl pointing at real GMod bin/studiomdl.exe')
if not a.game or not (a.game/'gameinfo.txt').is_file():p.error('--game must be GarrysMod/garrysmod with gameinfo.txt')
game=a.game.resolve();compiler=a.studiomdl.resolve()
for src in (ROOT/'materials').rglob('*'):
 if not src.is_file():continue
 dst=game/'materials'/src.relative_to(ROOT/'materials')
 if a.install_materials:dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 if not dst.is_file() or sha(dst)!=sha(src):p.error('Missing/stale game material: '+str(dst)+'; rerun with --install-materials')
logs=ROOT/'compile_logs';logs.mkdir(exist_ok=True);receipts=[]
for r in rows:
 qc=(ROOT/r['qc']).resolve();log=logs/(qc.stem+'.log');start=time.time()
 with log.open('wb') as f:proc=subprocess.run([str(compiler),'-nop4','-game',str(game),str(qc)],cwd=qc.parent,stdout=f,stderr=subprocess.STDOUT)
 text=log.read_text(errors='replace');errors=bool(re.search(r'(?im)^\s*(ERROR|FATAL)\b|EXCEPTION_ACCESS_VIOLATION',text));base=game/Path(r['model']).with_suffix('');exts=['.mdl','.vvd','.dx90.vtx','.phy'];files=[Path(str(base)+ext) for ext in exts];fresh=all(f.is_file() and f.stat().st_mtime>=start-2 for f in files);header_ok=False
 if fresh:
  b=files[0].read_bytes();v=files[1].read_bytes();x=files[2].read_bytes();header_ok=b[:4]==b'IDST' and v[:4]==b'IDSV' and len(b)>80 and len(v)>16 and len(x)>24 and b[8:12]==v[8:12]==x[16:20]
 ok=proc.returncode==0 and not errors and fresh and header_ok;rec={'QC':r['qc'],'QC_sha256':sha(qc),'model':r['model'],'native_compiler_executed':True,'compiler_sha256':sha(compiler),'compiler_returncode':proc.returncode,'log_has_errors':errors,'outputs_fresh':fresh,'mdl_vvd_vtx_checksum_match':header_ok,'successful':ok,'game_executed':False,'runtime_accepted':False,'log':str(log.relative_to(ROOT))};receipts.append(rec);(logs/'runs.json').write_text(json.dumps(receipts,indent=2)+'\n')
 if not ok:raise SystemExit('FAIL compile/output checks; read '+str(log))
 for src in files:
  dst=ROOT/src.relative_to(game);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 for ext in ['.dx80.vtx','.sw.vtx','.vtx','.ani']:
  src=Path(str(base)+ext)
  if src.is_file() and src.stat().st_mtime>=start-2:
   dst=ROOT/src.relative_to(game);dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst)
 print('PASS native compile/output checks: '+r['model'])
print('Models copied into this addon. Copy the addon folder to garrysmod/addons. Runtime/physics behavior must still be tested in game.')
