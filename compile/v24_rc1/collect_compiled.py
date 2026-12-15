"""Copy real native compiler companions only; reject missing, mixed or stale builds."""
import argparse,json,struct,hashlib,shutil,time
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--game',required=True,type=Path);p.add_argument('--variant',action='append');p.add_argument('--allow-manual',action='store_true',help='Allow manually run Crowbar compiler without compile_all.py receipt; provenance is explicitly unverified.');a=p.parse_args();root=Path(__file__).resolve().parent;index=json.loads((root/'index.json').read_text());runsfile=root/'compile_logs/runs.json';runs={r['variant']:r for r in json.loads(runsfile.read_text())} if runsfile.exists() else {};out=[]
for r in index['variants']:
 if a.variant and r['variant'] not in a.variant:continue
 if not r['local_inputs_complete']:continue
 run=runs.get(r['variant']);qc=root/r['qc']
 if not a.allow_manual and (not run or not run.get('successful',False) or run['returncode']!=0 or run['qc_sha256']!=hashlib.sha256(qc.read_bytes()).hexdigest()):print('SKIP no matching successful compiler receipt:',r['variant']);continue
 if not a.allow_manual and any(not (root/r['folder']/n).is_file() or hashlib.sha256((root/r['folder']/n).read_bytes()).hexdigest()!=h for n,h in run['input_sha256'].items()):print('SKIP input files changed since compile:',r['variant']);continue
 stem=Path('models')/Path(r['modelname']).with_suffix('');paths=[a.game/(str(stem)+ext) for ext in ['.mdl','.vvd','.dx90.vtx']]
 try:
  if not all(x.is_file() for x in paths):raise ValueError('Required MDL/VVD/DX90.VTX set missing')
  mdl,vvd,vtx=[x.read_bytes() for x in paths]
  if len(mdl)<80 or mdl[:4]!=b'IDST' or struct.unpack_from('<I',mdl,76)[0]!=len(mdl):raise ValueError('Invalid/truncated MDL header or file length')
  if len(vvd)<64 or vvd[:4]!=b'IDSV' or len(vtx)<36:raise ValueError('Invalid/truncated VVD/VTX')
  checksum=struct.unpack_from('<I',mdl,8)[0]
  if struct.unpack_from('<I',vvd,8)[0]!=checksum or struct.unpack_from('<I',vtx,16)[0]!=checksum:raise ValueError('Mixed companion build checksums')
  if not a.allow_manual and any(x.stat().st_mtime<run['started_unix']-2 for x in paths):raise ValueError('Model outputs predate recorded compiler run')
  for ext in ['.dx80.vtx','.sw.vtx']:
   opt=a.game/(str(stem)+ext)
   if opt.exists():
    b=opt.read_bytes()
    if len(b)<36 or struct.unpack_from('<I',b,16)[0]!=checksum:raise ValueError('Unrelated/stale optional VTX present: '+ext)
    paths.append(opt)
  phy=a.game/(str(stem)+'.phy')
  if not phy.exists() and ('$collisionjoints' in qc.read_text().lower() or '$collisionmodel' in qc.read_text().lower()):raise ValueError('QC requires physics but PHY is missing')
  if phy.exists():
   b=phy.read_bytes()
   if len(b)<16 or struct.unpack_from('<I',b,12)[0]!=checksum:raise ValueError('Unrelated/stale PHY present; remove or fix it before collection')
   paths.append(phy)
  files=[]
  for src in paths:
   rel=src.relative_to(a.game);dst=root/'addon'/rel;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(src,dst);files.append({'path':str(rel).replace('\\','/'),'bytes':dst.stat().st_size,'sha256':hashlib.sha256(dst.read_bytes()).hexdigest()})
  out.append({'variant':r['variant'],'build_checksum':checksum,'files':files,'compiler_receipt_verified':not a.allow_manual,'runtime_tested':False,'production_ready':False,'physics_present':phy.exists()});print('COLLECTED',r['variant'])
 except (ValueError,OSError,struct.error) as e:print('REJECTED',r['variant'],str(e))
(root/'COLLECTED.json').write_text(json.dumps({'collected_at_unix':time.time(),'models':out,'note':'Binary companion consistency only, not proof of animations, face, physics, visual or game readiness.'},indent=2));print('Copied',len(out),'real companion sets. Materials already live in addon/materials. Preserve both trees when installing.')

if not out:raise SystemExit(1)
