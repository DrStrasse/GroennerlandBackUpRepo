from pathlib import Path
import sys,json,copy,numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';H=R/'head_dual_v8';ns={'__file__':str(P/'fit_headwear_dual.py')};exec((P/'fit_headwear_dual.py').read_text().split('mods=')[0],ns);read_smd=ns['read_smd'];write_smd=ns['write_smd'];normal=ns['remake_normals'];smooth=ns['smooth'];rows=[]
for ident,hat in [('female_01','hat_cap'),('female_01','hat_beret'),('female_03','hat_beret')]:
 for dep in ['fg','party']:
  for suffix in ['','_hair']:
   path=H/'modelsrc'/ident/dep/(hat+suffix+'.smd');d=read_smd(path);original=copy.deepcopy(d);vv=[v for _,t in d['triangles'] for v in t];p=np.array([list(map(float,v[1:4])) for v in vv]);q=p.copy()
   if hat=='hat_cap':q[:,1]+=.60*smooth(p[:,1]/1.6)
   else:
    c,r,delta=([0.,3.,67.4],[3.2,1.6,1.6],[0.,.35,.08]) if ident=='female_01' else ([-3.,-.75,67.6],[1.05,1.9,1.5],[-.17,0.,.05]);w=np.maximum(0,1-np.sum(((p-np.array(c))/np.array(r))**2,axis=1))**2;q+=w[:,None]*np.array(delta)
   for j,v in enumerate(vv):v[1:4]=[f'{x:.7f}' for x in q[j]]
   normal(d,original);path.unlink();write_smd(path,d);rows.append({'model':ident,'department':dep,'file':path.name,'max_local_delta_su':float(np.linalg.norm(q-p,axis=1).max()),'no_global_beret_lift':True,'original_head_hair_belt_accessories_untouched':True})
(P/'HEADWEAR_DUAL_V8C_REAR_SEATING.json').write_text(json.dumps(rows,indent=2));print('LOCAL_REAR_SEATING_PATCHED',len(rows),flush=True)
