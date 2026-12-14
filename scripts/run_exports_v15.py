import subprocess,sys
from pathlib import Path
R=Path(__file__).resolve().parents[1];B=R/'.local/opt/blender-4.5.9-linux-x64/blender';O=R/'compile/v15';(O/'export_logs').mkdir(parents=True,exist_ok=True)
tags=sys.argv[1:] or ['male04_'+f+'_'+role for f in ['fg','orpo','army','sec'] for role in ['office','parade']]+['male07_fg_parade','male09_fg_parade','male04_army_field','cyborg_core_field','cyborg_core_parade']
extra={'male04_army_field':'design/v04/human_mounts_v04.blend','cyborg_core_field':'design/v15/cyborg_core_field.blend','cyborg_core_parade':'design/v05/cyborg_parade.blend'}
for tag in tags:
 p=R/extra.get(tag,'design/v15/'+tag+'.blend');assert p.exists(),p
 log=O/'export_logs'/(tag+'.log')
 with log.open('w') as f:r=subprocess.run([str(B),'-b',str(p),'-t','1','--python',str(R/'scripts/export_uniform_v15.py'),'--',tag],stdout=f,stderr=subprocess.STDOUT)
 text=log.read_text()
 if r.returncode or 'Traceback' in text or 'V15_LAYOUT_EXPORT_COMPLETE '+tag not in text:raise RuntimeError('Source export failed; inspect '+str(log.relative_to(R)))
 print('V15_EXPORTED',tag,flush=True)
print('V15_ALL_EXPORTS_COMPLETE',flush=True)
