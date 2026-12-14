from pathlib import Path
import subprocess
R=Path(__file__).resolve().parents[1];B=R/'.local/opt/blender-4.5.9-linux-x64/blender'
for v in ['woodland','urban','winter','parade']:
 log=R/'reports'/('V16_EXPORT_CYBORG_'+v+'.log')
 with log.open('w') as f:r=subprocess.run([str(B),'-b',str(R/'design/v16'/('cyborg_'+v+'.blend')),'-t','1','--python',str(R/'scripts/export_cyborg_v16.py'),'--','cyborg_core_'+v],stdout=f,stderr=subprocess.STDOUT)
 text=log.read_text();assert not r.returncode and 'Traceback' not in text and 'V16_LAYOUT_EXPORT_COMPLETE' in text,log
 print('V16_CYBORG_EXPORTED',v,flush=True)
print('V16_ALL_CYBORG_EXPORTS_COMPLETE',flush=True)
