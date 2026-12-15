"""User-side native Source compiler runner. Standard-library Python 3 only."""
import argparse,hashlib,json,re,subprocess,sys,time
from pathlib import Path
ROOT=Path(__file__).resolve().parent
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--studiomdl',type=Path);p.add_argument('--game',type=Path);p.add_argument('--variant',action='append');p.add_argument('--include-known-blocked',action='store_true');p.add_argument('--acknowledge-diagnostic',action='store_true');p.add_argument('--dry-run',action='store_true');p.add_argument('--keep-going',action='store_true');a=p.parse_args()
rows=json.loads((ROOT/'index.json').read_text())['variants'];available={r['variant'] for r in rows}
if a.variant and set(a.variant)-available:p.error('Unknown variant(s): '+', '.join(sorted(set(a.variant)-available)))
selected=[r for r in rows if (not a.variant or r['variant'] in a.variant) and (a.include_known_blocked or not r['known_blocked'])]
if a.variant and not a.include_known_blocked and any(r['known_blocked'] and r['variant'] in a.variant for r in rows):p.error('Selected field/cyborg is explicitly unfinished. To test anyway pass --include-known-blocked.')
if not selected:p.error('No variants selected')
if not a.dry_run:
 if not a.acknowledge_diagnostic:p.error('Uncompiled diagnostic sources, not a finished release. Read KNOWN_ISSUES.md and pass --acknowledge-diagnostic.')
 if not a.studiomdl or not a.studiomdl.is_file():p.error('Supply a real matching --studiomdl executable')
 if not a.game or not (a.game/'gameinfo.txt').is_file():p.error('--game must be the installed game folder containing gameinfo.txt')
 compiler=str(a.studiomdl.resolve());game=str(a.game.resolve())
else:compiler=str(a.studiomdl.resolve()) if a.studiomdl else None;game=str(a.game.resolve()) if a.game else None
plan=[]
for r in selected:
 qc=ROOT/r['qc'];missing=[name for name in r['local_files'] if not (ROOT/r['folder']/name).is_file()]
 if missing:raise SystemExit('Missing local inputs: '+str(missing))
 plan.append({'variant':r['variant'],'qc':r['qc'],'modelname':r['modelname'],'command':[compiler,'-nop4','-game',game,str(qc.resolve())] if compiler and game else None,'external_animation_models':r['external_animation_models'],'known_blocked':r['known_blocked']})
if a.dry_run:
 print(json.dumps({'dry_run':True,'compiler_executed':False,'selected_count':len(plan),'plan':plan},ensure_ascii=False,indent=2));raise SystemExit(0)
if not (a.game/'materials/models/groennerland/v24_rc1').is_dir():p.error('Install the supplied version-specific materials first: python install_materials.py --game "..."')
logs=ROOT/'compile_logs';logs.mkdir(exist_ok=True);receipt=logs/'runs.json';previous=json.loads(receipt.read_text()) if receipt.exists() else [];runs={r['variant']:r for r in previous};compiler_hash=hashlib.sha256(a.studiomdl.read_bytes()).hexdigest();failed=False
for r in selected:
 qc=ROOT/r['qc'];log=logs/(r['variant']+'.log');start=time.time();input_hashes={n:hashlib.sha256((ROOT/r['folder']/n).read_bytes()).hexdigest() for n in r['local_files']}
 try:
  with log.open('wb') as f:proc=subprocess.run([compiler,'-nop4','-game',game,str(qc.resolve())],cwd=qc.parent,stdout=f,stderr=subprocess.STDOUT)
  code=proc.returncode
 except OSError as e:log.write_text(str(e));code=-1
 text=log.read_text(errors='replace');reported_error=bool(re.search(r'(?im)^\s*(?:ERROR|FATAL)\b|EXCEPTION_ACCESS_VIOLATION',text));stem=a.game/'models'/Path(r['modelname']).with_suffix('');exts=['.mdl','.vvd','.dx90.vtx']+(['.phy'] if '$collisionjoints' in qc.read_text().lower() or '$collisionmodel' in qc.read_text().lower() else []);outputs=[Path(str(stem)+ext) for ext in exts];fresh=all(f.is_file() and f.stat().st_mtime>=start-2 for f in outputs);consistent=False
 if code==0 and not reported_error and fresh:
  check=logs/(r['variant']+'_binary_check.json');res=subprocess.run([sys.executable,str(ROOT/'check_compiled_set.py'),str(outputs[0]),'--log',str(log),'--out',str(check)],stdout=subprocess.DEVNULL);consistent=res.returncode==0
 ok=code==0 and not reported_error and fresh and consistent;run={'variant':r['variant'],'returncode':code,'successful':ok,'started_unix':start,'finished_unix':time.time(),'qc_sha256':input_hashes['model.qc'],'input_sha256':input_hashes,'compiler_sha256':compiler_hash,'compiler':compiler,'game':game,'log':str(log.relative_to(ROOT)),'compiler_log_error':reported_error,'outputs_fresh':fresh,'binary_companions_consistent':consistent,'runtime_accepted':False};runs[r['variant']]=run;receipt.write_text(json.dumps(list(runs.values()),indent=2));print(('PASS native compile/binary checks: ' if ok else 'FAIL: ')+r['variant']+'; log: '+str(log));failed|=not ok
 if not ok and not a.keep_going:break
print('Native compilation finished. Game behavior is NOT verified by this script.');raise SystemExit(1 if failed else 0)
