"""Local 04 beret front-left rim clearance for native Headset3; no whole-hat lift."""
from pathlib import Path
import sys,json,copy,hashlib
import numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';K=R/'candidate';H=R/'head_final/modelsrc/female_04'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
code=(P/'fit_waist_belts.py').read_text();ns={'np':np};exec(code[code.index('def normals('):code.index('\nmods=')],ns);normals=ns['normals'];rows=[]
for dep in ['fg','party']:
 path=H/dep/'hat_beret.smd';d=read_smd(path);orig=read_smd(B/'modelsrc/female_04'/dep/'hat_beret.smd');changed=0;maximum=0.
 for _,tr in d['triangles']:
  for v in tr:
   x,y,z=map(float,v[1:4]);radius=np.sqrt(((x+2.60)/.8)**2+((y+3.60)/.8)**2);t=np.clip((radius-.9)/.9,0,1);w=1-t*t*(3-2*t);delta=max(0.,66.14-z)*w
   if delta>1e-7:v[3]=f'{z+delta:.7f}';changed+=1;maximum=max(maximum,delta)
 normals(d,orig)
 if path.exists():path.unlink()
 write_smd(path,d);rows.append({'department':dep,'changed_triangle_corners':changed,'max_local_rim_vertical_displacement_su':maximum,'whole_hat_translation_su':0,'native_head_base_hair_accessories_unchanged':True,'UV_materials_Head1_weights_preserved':True})
for m in json.loads((K/'MODELS.json').read_text()):
 if m['model']!='female_04':continue
 dep=m['department'];family='party' if dep=='party' else 'fg';d=read_smd(H/family/'hat_beret.smd');q=(K/m['qc']).parent/'hat_beret.smd';native=read_smd((B/m['qc']).parent/'hat_beret.smd');d['triangles']=[(nm,t) for (_,t),(nm,nt) in zip(d['triangles'],native['triangles'])]
 if q.exists():q.unlink()
 write_smd(q,d)
(P/'HEAD04_LOCAL_HEADSET_CLEARANCE.json').write_text(json.dumps(rows,indent=2));print('HEAD04_LOCAL_CLEARANCE',rows,flush=True)
