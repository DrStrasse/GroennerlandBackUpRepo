from pathlib import Path
import sys,json,numpy as np
R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';P=Path(__file__).resolve().parent;sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd
m=next(m for m in json.loads((B/'MODELS.json').read_text()) if m['model']=='female_04' and m['department']=='fg');folder=(B/m['qc']).parent;g=next(g for g in m['bodygroups'] if g['name']=='Headset');acc=read_smd(folder/g['states'][3]['file']);hat=read_smd(R/'head_final/modelsrc/female_04/fg/hat_beret.smd');a=np.array([[list(map(float,v[1:4])) for v in t] for _,t in hat['triangles']]);b=np.array([[list(map(float,v[1:4])) for v in t] for _,t in acc['triangles']]);lo=b.min(1);hi=b.max(1)
def segment_tri(p,q,t):
 e1=t[1]-t[0];e2=t[2]-t[0];dd=q-p;h=np.cross(dd,e2);det=np.dot(e1,h)
 if abs(det)<1e-12:return False
 inv=1/det;s=p-t[0];u=inv*np.dot(s,h)
 if u<-1e-8 or u>1+1e-8:return False
 r=np.cross(s,e1);v=inv*np.dot(dd,r)
 if v<-1e-8 or u+v>1+1e-8:return False
 along=inv*np.dot(e2,r);return -1e-8<=along<=1+1e-8
rows=[];broad=0
for i,t in enumerate(a):
 js=np.where(np.all(t.max(0)>=lo-1e-7,axis=1)&np.all(t.min(0)<=hi+1e-7,axis=1))[0]
 for j in js:
  broad+=1;u=b[j];exact=any(segment_tri(t[k],t[(k+1)%3],u) or segment_tri(u[k],u[(k+1)%3],t) for k in range(3))
  if exact:rows.append({'hat_triangle':i,'hat_center':t.mean(0).tolist(),'hat_min':t.min(0).tolist(),'hat_max':t.max(0).tolist(),'accessory_triangle':int(j),'accessory_center':u.mean(0).tolist(),'accessory_min':u.min(0).tolist(),'accessory_max':u.max(0).tolist()})
(P/'ACCESSORY_04_CONTACT_EXACT_CPU.json').write_text(json.dumps({'broad':broad,'exact':rows},indent=2));print('ACCESSORY_04_EXACT',broad,len(rows),rows[:3],flush=True)
