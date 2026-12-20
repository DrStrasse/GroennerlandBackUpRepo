"""Restore latest LOCAL V10 working sources after runtime reset.
Intentionally refuses an existing candidate to avoid overwriting work.
Publication base remains 9db453f; this script does NOT publish anything.
"""
from pathlib import Path
import sys,os,json,hashlib,tarfile,subprocess
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');assert not (R/'candidate').exists(),'Refusing to overwrite an existing working candidate'
env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1');host='/usr/local/bin/python';blender='/home/user/.local/opt/blender-4.5.9-linux-x64/blender'
def run(args):subprocess.run(args,cwd=P,env=env,check=True)
run([host,str(P/'restore_current_for_short_base.py')])
for receipt,folder in [('SHORT_BASE_V9_PERSISTENT_INPUTS.json','short_base_v9'),('SHORT_BASE_V10_PERSISTENT_INPUTS.json','short_base_v10c')]:
 r=json.loads((P/receipt).read_text());a=P/r['file'];assert hashlib.sha256(a.read_bytes()).hexdigest()==r['sha256'];root=R/folder;root.mkdir(exist_ok=True)
 with tarfile.open(a) as tf:tf.extractall(root,filter='data')
run([host,str(P/'rebuild_short_base_v10_vtfs.py')]);run([blender,'-b','-t','1','--python-exit-code','1','--python',str(P/'reconstruct_short_base_v9_owner_hats.py')]);run([host,str(P/'install_short_base_v10.py')]);run([host,str(P/'preflight_dual_sources.py')]);print('LOCAL_V10_WORKING_SOURCES_RESTORED_NOT_PUBLISHED',flush=True)
