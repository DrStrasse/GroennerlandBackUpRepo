import subprocess,sys
from pathlib import Path
R=Path('/home/user');B=R/'.local/opt/blender-4.5.9-linux-x64/blender'
tags=sys.argv[1:] or ['fg_office','fg_parade','orpo_office','orpo_parade','army_office','army_parade','sec_office','sec_parade']
for tag in tags:
 p=R/f'design/v11/{tag}.blend'
 if not p.exists():raise RuntimeError('Model not built: '+tag)
 log=R/f'design/v11/source_{tag}.log'
 with log.open('w') as f:r=subprocess.run([str(B),'-b',str(p),'-t','1','--python',str(R/'scripts/prepare_source_v11.py'),'--',tag],stdout=f,stderr=subprocess.STDOUT)
 text=log.read_text()
 if r.returncode or 'Traceback' in text or 'V11_SOURCE_EXPORT_COMPLETE '+tag not in text:raise RuntimeError('Source export failed: '+tag)
 print('SOURCE_VARIANT_EXPORTED',tag,flush=True)
print('V11_SOURCE_PIPELINE_COMPLETE',flush=True)
