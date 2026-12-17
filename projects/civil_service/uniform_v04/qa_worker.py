from pathlib import Path
import subprocess,json,os,time
R=Path(__file__).resolve().parent;done={p.stem for p in (R/'checks').glob('*.json')};env=os.environ.copy();env['OMP_NUM_THREADS']='2'
while len(done)<14:
 try:packs=json.loads((R/'PACKS.json').read_text())
 except (OSError,ValueError):time.sleep(2);continue
 ready=[p for p in packs if p['model'] not in done]
 if not ready:time.sleep(3);continue
 for p in ready:
  ident=p['model'];env['QA_MODEL']=ident;log=R/'checks'/(ident+'.log')
  with log.open('w') as f:q=subprocess.run(['/home/user/.local/opt/blender-4.5.9-linux-x64/blender','-b','-t','2','--python-exit-code','1','--python',str(R/'verify_one.py')],env=env,stdout=f,stderr=subprocess.STDOUT)
  assert q.returncode==0,(ident,log.read_text()[-2200:]);done.add(ident);print('QA_PASS',ident,len(done),flush=True)
rows=[json.loads((R/'checks'/(p['model']+'.json')).read_text()) for p in json.loads((R/'PACKS.json').read_text())];assert len(rows)==14 and sum(r['configurations'] for r in rows)==200
(R/'FINAL_QA.json').write_text(json.dumps({'status':'PASS_SOURCE_CHECKS_NOT_GAME_ACCEPTANCE','models':14,'configurations':200,'native_smd_headers_verified':sum(r['native_smd_headers'] for r in rows),'records':rows},indent=2));print('FINAL_QA_PASS',flush=True)
