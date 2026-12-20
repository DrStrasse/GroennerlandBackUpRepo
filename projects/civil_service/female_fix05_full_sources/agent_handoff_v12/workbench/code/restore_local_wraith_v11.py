"""Restore LOCAL Wraith V11 after a runtime reset, never overwrite current work.
No publication. Immutable published V10 is the starting point, then exact V11 inputs.
"""
from pathlib import Path
import os,sys,json,tarfile,hashlib,subprocess
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');assert not (R/'candidate').exists() and not (R/'published_V10').exists(),'Refusing to overwrite existing work';env=os.environ.copy();env.update(OPENBLAS_NUM_THREADS='1',OMP_NUM_THREADS='1')
def run(script):subprocess.run(['/usr/local/bin/python',str(P/script)],cwd=P,env=env,check=True)
run('restore_published_v10_for_wraith_v11.py');r=json.loads((P/'WRAITH_V11_EDITABLE_INPUTS.json').read_text());a=P/r['file'];assert hashlib.sha256(a.read_bytes()).hexdigest()==r['sha256'];dest=R/'wraith_short_crop_v11';dest.mkdir(exist_ok=True)
with tarfile.open(a) as tf:tf.extractall(dest,filter='data')
run('rebuild_wraith_v11_vtfs.py');run('install_wraith_v11_local.py');run('check_wraith_v11_structure.py');print('LOCAL_WRAITH_V11_RESTORED_NOT_PUBLISHED',flush=True)
