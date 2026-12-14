"""Native user-side helper; never run a fictional compiler in the sandbox."""
import argparse,json,subprocess,time,hashlib
from pathlib import Path
p=argparse.ArgumentParser();p.add_argument('--studiomdl',required=True,type=Path);p.add_argument('--game',required=True,type=Path);p.add_argument('--variant',action='append');p.add_argument('--acknowledge-diagnostic',action='store_true');a=p.parse_args()
if not a.acknowledge_diagnostic:p.error('These are complete local input sets, not compiler/game-tested releases. Cyborg locomotion is still incomplete. Pass --acknowledge-diagnostic to test them.')
if not a.studiomdl.is_file() or not a.game.is_dir():p.error('Supply the actual installed matching studiomdl and game directory.')
root=Path(__file__).resolve().parent;rows=json.loads((root/'index.json').read_text())['variants'];logs=root/'compile_logs';logs.mkdir(exist_ok=True);results=[]
for r in rows:
 if a.variant and r['variant'] not in a.variant:continue
 if not r['local_inputs_complete']:print('SKIP: input checks failed',r['variant']);continue
 qc=(root/r['qc']).resolve();start=time.time();log=logs/(r['variant']+'.log')
 with log.open('wb') as f:proc=subprocess.run([str(a.studiomdl.resolve()),'-nop4','-game',str(a.game.resolve()),str(qc)],cwd=qc.parent,stdout=f,stderr=subprocess.STDOUT)
 results.append({'variant':r['variant'],'returncode':proc.returncode,'started_unix':start,'finished_unix':time.time(),'qc_sha256':hashlib.sha256(qc.read_bytes()).hexdigest(),'compiler_sha256':hashlib.sha256(a.studiomdl.read_bytes()).hexdigest(),'compiler':str(a.studiomdl.resolve()),'game':str(a.game.resolve()),'log':str(log.relative_to(root)),'not_runtime_acceptance':True});(logs/'runs.json').write_text(json.dumps(results,indent=2));print(r['variant'],'compiler return code',proc.returncode,'see',log)
print('Compilation attempts complete. Check logs and run collect_compiled.py. A zero exit code alone is not proof of valid output.')
