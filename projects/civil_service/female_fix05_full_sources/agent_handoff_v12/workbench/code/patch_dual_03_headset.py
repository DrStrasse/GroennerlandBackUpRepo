from pathlib import Path
import sys,json,numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
rows=[]
def warp(p):
 c=np.array([-2.35,-3.72,65.98]);r=np.array([.65,.75,.65]);w=np.maximum(0,1-np.sum(((p-c)/r)**2,axis=1))**3;q=p.copy();q[:,2]+=.26*w;return q
for dep in ['fg','party']:
 for suf in ['', '_hair']:
  path=R/'head_dual_v7/modelsrc/female_03'/dep/('hat_beret'+suf+'.smd');d=read_smd(path);vv=[v for _,tr in d['triangles'] for v in tr];p=np.array([list(map(float,v[1:4])) for v in vv]);n=np.array([list(map(float,v[4:7])) for v in vv]);q=warp(p);e=.0001;jac=np.stack([(warp(p+np.eye(3)[i]*e)-warp(p-np.eye(3)[i]*e))/(2*e) for i in range(3)],axis=2);assert np.linalg.det(jac).min()>.15;nn=np.linalg.solve(jac.transpose(0,2,1),n[...,None])[...,0];nn/=np.maximum(np.linalg.norm(nn,axis=1)[:,None],1e-12)
  for j,v in enumerate(vv):v[1:7]=[f'{x:.7f}' for x in (*q[j],*nn[j])]
  path.unlink();write_smd(path,d);rows.append({'department':dep,'filename':path.name,'max_local_rim_adjustment_su':float((q[:,2]-p[:,2]).max()),'whole_hat_lift_su':0.,'native_headset_unchanged':True})
(P/'HEADWEAR_DUAL_03_HEADSET_PATCH.json').write_text(json.dumps(rows,indent=2));print('HEADSET03_RIM_PATCH',rows,flush=True)
