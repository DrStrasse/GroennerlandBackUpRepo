"""Small owner-specific beret contact patches after first profile inspection.
No translation/lift of the whole beret; original base heads/integrated hair untouched.
"""
from pathlib import Path
import sys,os,shutil,json,copy
import numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/'head_dual_v2';O=R/'head_dual_v3';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
assert not O.exists();shutil.copytree(I,O,copy_function=os.link)
PATCHES={
 'female_06':[{'center':[-.65,1.65,69.15],'radius':[1.6,1.55,1.0],'delta':[0.,.08,.48]}],
 'female_07':[{'center':[-2.55,.4,68.65],'radius':[.95,1.0,.9],'delta':[-.24,0.,.22]}],
 'female_rochelle':[{'center':[0.,3.5,67.8],'radius':[1.5,1.,1.0],'delta':[0.,.26,.26]}],
 'female_zoey':[{'center':[0.,2.7,66.8],'radius':[2.6,.9,.75],'delta':[0.,.16,.08]}]
};rows=[]
def warp(p,patches):
 q=p.copy()
 for patch in patches:
  radius=np.array(patch['radius']);distance=np.sum(((p-np.array(patch['center']))/radius)**2,axis=1);weight=np.maximum(0,1-distance)**3;q+=weight[:,None]*np.array(patch['delta'])
 return q
for ident,patches in PATCHES.items():
 for dep in ['fg','party']:
  for suffix in ['', '_hair']:
   path=O/'modelsrc'/ident/dep/('hat_beret'+suffix+'.smd');d=read_smd(path);vv=[v for _,tr in d['triangles'] for v in tr];p=np.array([list(map(float,v[1:4])) for v in vv]);n=np.array([list(map(float,v[4:7])) for v in vv]);q=warp(p,patches);eps=.0001;jac=np.stack([(warp(p+np.eye(3)[i]*eps,patches)-warp(p-np.eye(3)[i]*eps,patches))/(2*eps) for i in range(3)],axis=2);newn=np.linalg.solve(jac.transpose(0,2,1),n[...,None])[...,0];newn/=np.maximum(np.linalg.norm(newn,axis=1)[:,None],1e-12);assert np.linalg.det(jac).min()>.15
   for i,v in enumerate(vv):v[1:7]=[f'{x:.7f}' for x in (*q[i],*newn[i])]
   path.unlink();write_smd(path,d);rows.append({'model':ident,'department':dep,'filename':path.name,'patches':patches,'maximum_local_shift_su':float(np.linalg.norm(q-p,axis=1).max()),'whole_hat_shift_su':0.,'minimum_Jacobian_determinant':float(np.linalg.det(jac).min()),'native_head_hair_unchanged':True,'UV_materials_weights_unchanged':True})
(P/'HEADWEAR_DUAL_LOCAL_PATCHES.json').write_text(json.dumps(rows,indent=2));print('DUAL_LOCAL_PATCHES',len(rows),flush=True)
