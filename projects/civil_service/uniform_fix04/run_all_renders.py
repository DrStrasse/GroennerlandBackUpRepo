from pathlib import Path
import subprocess,os,json,time
P=Path(__file__).resolve().parent;exe='/home/user/.local/opt/blender-4.5.9-linux-x64/blender';reports=[]
models=['female_01','female_02','female_03','female_04','female_06','female_07','female_fang','female_hawke','female_rochelle','female_wraith','female_zoey']
(P/'render_logs').mkdir(exist_ok=True)
for ident in models:
 for dep in ['fg','orpo','gestapo','komitet','party']:
  env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1',MODEL=ident,DEP=dep)
  dest=P/'render_logs'/(ident+'_'+dep+'.log');t=time.time()
  with dest.open('w') as f:run=subprocess.run([exe,'-b','-t','1','--python-exit-code','1','--python',str(P/'render_all_rims.py')],cwd=P,env=env,stdout=f,stderr=subprocess.STDOUT)
  assert run.returncode==0,(ident,dep,run.returncode)
  reports.append({'model':ident,'department':dep,'exit_code':run.returncode,'seconds':round(time.time()-t,2)})
  (P/'RENDER_RUN.json').write_text(json.dumps(reports,indent=2));print('RIM_POSES_RENDERED',ident,dep,len(reports),'of 55',flush=True)
