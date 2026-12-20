"""Owner-specific second-pass opening placement after all-view scalp inspection.
Peaked rear shortening applies to UPPER CROWN ONLY, not the native seating band.
Cap placement changes are rigid translations along y, not longitudinal scaling.
"""
from pathlib import Path
import sys,os,json,copy,shutil
import numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/'head_dual_v4';O=R/'head_dual_v5_raw'
assert not O.exists();shutil.copytree(I,O,copy_function=os.link)
src=(P/'fit_headwear_dual.py').read_text().split('mods=')[0]
src=src.replace("(1-rear)*back*smooth(back/1.0)","(1-rear)*back*smooth(back/1.0)*smooth((q[:,2]-67.4)/1.2)")
ns={'__file__':str(P/'fit_headwear_dual.py')};exec(compile(src,'dual_opening_functions','exec'),ns)
read_smd=ns['read_smd'];write_smd=ns['write_smd'];map_base=ns['map_base'];normal_map=ns['normal_map'];remake_normals=ns['remake_normals'];profiles=ns['PROFILES'];rows=[]
CAP_SHIFT={'female_01':.35,'female_02':0.,'female_03':0.,'female_04':.14,'female_06':.25,'female_07':.25,'female_fang':.4,'female_hawke':.3,'female_rochelle':0.,'female_wraith':.3,'female_zoey':0.}
for m in json.loads((B/'MODELS.json').read_text()):
 if m['department'] not in ['fg','party']:continue
 ident=m['model'];dep=m['department'];ns['ident']=ident;folder=(B/m['qc']).parent;hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None);external=bool(hg and hg['states'][0]['file']);source=read_smd(folder/'hat_peaked.smd');vv=[v for _,t in source['triangles'] for v in t];p=np.array([list(map(float,v[1:4])) for v in vv]);n=np.array([list(map(float,v[4:7])) for v in vv]);headbone=next(i for i,(nm,pr) in source['nodes'].items() if nm=='ValveBiped.Bip01_Head1')
 for role in ['base','hair']:
  ext=role=='hair' and external;profile=profiles[ident];q=map_base(p,profile,'hat_peaked',ext);nn=normal_map(p,n,profile,'hat_peaked',ext);d=copy.deepcopy(source)
  for j,v in enumerate(v for _,t in d['triangles'] for v in t):v[0]=str(headbone);v[1:7]=[f'{x:.7f}' for x in (*q[j],*nn[j])];v[9:]=['1',str(headbone),'1.00000000']
  remake_normals(d,source);name='hat_peaked'+('_hair' if role=='hair' else '')+'.smd';out=O/'modelsrc'/ident/dep/name;out.unlink();write_smd(out,d)
  name='hat_cap'+('_hair' if role=='hair' else '')+'.smd';out=O/'modelsrc'/ident/dep/name;d=read_smd(out)
  for _,t in d['triangles']:
   for v in t:v[2]=f'{float(v[2])+CAP_SHIFT[ident]:.7f}'
  out.unlink();write_smd(out,d)
 rows.append({'model':ident,'department':dep,'peaked_rear_compaction':'upper crown only, no shortening of seating band','cap_rigid_y_placement_adjustment_su':CAP_SHIFT[ident],'head_and_belts_unchanged':True});print('DUAL_OPENINGS_REFIT',ident,dep,flush=True)
(P/'HEADWEAR_DUAL_OPENING_REFINEMENT.json').write_text(json.dumps(rows,indent=2));print('DUAL_OPENINGS_REFIT_COMPLETE',len(rows),flush=True)
