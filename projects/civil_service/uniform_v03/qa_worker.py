from pathlib import Path
import json,subprocess,time,os
R=Path(__file__).resolve().parent;env=os.environ.copy();env['OMP_NUM_THREADS']='2';done=set();(R/'qa_records').mkdir(exist_ok=True)
for p in (R/'qa_records').glob('*.json'):
 try:
  d=json.loads(p.read_text())
  if d['status']=='PASS_SOURCE_CHECKS_NOT_GAME_ACCEPTANCE':done.add(p.stem)
 except (OSError,ValueError,KeyError):pass
while len(done)<14:
 try:packs=json.loads((R/'PACKS.json').read_text())
 except (OSError,ValueError):time.sleep(2);continue
 ready=[p for p in packs if p['model'] not in done]
 if not ready:time.sleep(3);continue
 for p in ready:
  ident=p['model'];env['QA_ONE_MODEL']=ident;log=R/'qa_records'/(ident+'.log')
  with log.open('w') as f:proc=subprocess.run(['/home/user/.local/opt/blender-4.5.9-linux-x64/blender','-b','-t','2','--python-exit-code','1','--python',str(R/'final_qa.py')],env=env,stdout=f,stderr=subprocess.STDOUT)
  assert proc.returncode==0,(ident,log.read_text()[-2500:])
  record=json.loads((R/'qa_records'/(ident+'.json')).read_text());assert record['status']=='PASS_SOURCE_CHECKS_NOT_GAME_ACCEPTANCE';done.add(ident);print('CHECKED',ident,len(done),flush=True)
rows=[];views=[]
for p in json.loads((R/'PACKS.json').read_text()):
 d=json.loads((R/'qa_records'/(p['model']+'.json')).read_text());rows.extend(d['models_checked']);views.extend(d['delivered_bundle_renders'])
assert len(rows)==14 and sum(r['configurations'] for r in rows)==200
(R/'FINAL_QA.json').write_text(json.dumps({'status':'PASS_SOURCE_CHECKS_NOT_GAME_ACCEPTANCE','models':14,'configurations':200,'models_checked':rows,'delivered_bundle_renders':views},indent=2));print('FINAL_QA_PASS_14_200',flush=True)
