"""Fit <=3 nonnegative skin influences to the SAME garment triangle over diagnostic poses.
No garment, rest positions, UV, image or band height changes. Not a native-game claim.
"""
from pathlib import Path
import sys,os,json,itertools,collections
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix04');B=Path('/var/tmp/gr_uniform_fix03/kit');O=R/'kit';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));from skinning import pose_matrices

def bary(tr,hit):
 a,b,c=tr;ab=b-a;ac=c-a;h=hit-a;den=np.dot(ab,ab)*np.dot(ac,ac)-np.dot(ab,ac)**2
 x=(np.dot(ac,ac)*np.dot(h,ab)-np.dot(ab,ac)*np.dot(h,ac))/den if abs(den)>1e-12 else 0;y=(np.dot(ab,ab)*np.dot(h,ac)-np.dot(ab,ac)*np.dot(h,ab))/den if abs(den)>1e-12 else 0;v=np.maximum([1-x-y,x,y],0);return v/sum(v)
def basis(tr):
 x=tr[1]-tr[0];x/=max(np.linalg.norm(x),1e-10);n=np.cross(tr[1]-tr[0],tr[2]-tr[0]);n/=max(np.linalg.norm(n),1e-10);y=np.cross(n,x);return np.stack([x,y,n],axis=1)
def fit(A,b,bones):
 best=(1e99,None)
 for n in [1,2,3]:
  for ids in itertools.combinations(range(len(bones)),n):
   sub=A[:,ids]
   if n==1:w=np.ones(1)
   else:
    x=np.linalg.lstsq(sub[:,:-1]-sub[:,-1,None],b-sub[:,-1],rcond=None)[0];w=np.r_[x,1-x.sum()]
    if np.min(w)<-1e-7:continue
    w=np.maximum(w,0);w/=sum(w)
   error=float(np.sum((sub@w-b)**2))
   if error<best[0]:best=(error,[(bones[i],float(ww)) for i,ww in zip(ids,w) if ww>1e-8])
 return best
reports=[]
for ident in os.environ.get('MODELS','female_01,female_rochelle').split(','):
 upper=read_smd(B/'modelsrc'/ident/'fg/upper_long.smd');ts=[vs for mat,vs in upper['triangles']];rest=np.array([[list(map(float,v[1:4])) for v in vs] for vs in ts]);bvh=BVHTree.FromPolygons(rest.reshape(-1,3).tolist(),[tuple(range(i,i+3)) for i in range(0,len(ts)*3,3)],all_triangles=True);poses=[pose_matrices(upper,p) for p in ['elbow','raised']];deformed=[]
 for T in poses:
  out=[]
  for tr in ts:
   pp=[]
   for v in tr:
    point=np.array([*map(float,v[1:4]),1]);pp.append(sum(T[i]@point*w for i,w in weights(v))[:3])
   out.append(pp)
  deformed.append(np.array(out))
 for dep in os.environ.get('DEPTS','fg,party').split(','):
  name='band2.smd' if dep=='party' else 'armband.smd'
  file=O/'modelsrc'/ident/dep/name;d=read_smd(file);cache={};before=[];after=[]
  for mat,vs in d['triangles']:
   for v in vs:
    key=tuple(v[1:4])
    if key not in cache:
     p=np.array(list(map(float,v[1:4])));hit,no,ix,dist=bvh.find_nearest(Vector(p));hit=np.array(hit);coeff=bary(rest[ix],hit);offset=basis(rest[ix]).T@(p-coeff@rest[ix]);candidates=collections.defaultdict(float)
     for c,tv in zip(coeff,ts[ix]):
      for i,w in weights(tv):candidates[i]+=c*w
     for i,w in weights(v):candidates[i]+=w*.1
     bones=[i for i,w in sorted(candidates.items(),key=lambda x:-x[1])[:5]];ph=np.r_[p,1];target=np.concatenate([coeff@q[ix]+basis(q[ix])@offset for q in deformed]);A=np.stack([np.concatenate([(T[i]@ph)[:3] for T in poses]) for i in bones],axis=1);err,ws=fit(A,target,bones);total=sum(w for i,w in ws);ws=[(i,w/total) for i,w in ws];cache[key]=ws
     old=np.concatenate([sum((T[i]@ph)[:3]*w for i,w in weights(v)) for T in poses]);before.append(float(np.sqrt(np.mean((old-target)**2))));after.append(float(np.sqrt(err/len(target))))
    ws=cache[key];v[0]=str(ws[0][0]);v[9:]=[str(len(ws))]+[t for i,w in ws for t in [str(i),f'{w:.8f}']]
  lines=header(d)+['triangles']
  for mat,vs in d['triangles']:lines+=[mat]+[' '.join(v) for v in vs]
  file.write_text('\n'.join(lines+['end'])+'\n');reports.append({'model':ident,'department':dep,'vertices':len(cache),'old_attachment_RMSE_mean_max_su':[float(np.mean(before)),max(before)],'new_attachment_RMSE_mean_max_su':[float(np.mean(after)),max(after)],'rest_positions_UV_and_materials_unchanged':True,'max_influences':3,'status':'DIAGNOSTIC_POSE_FIT_PENDING_RENDER_NOT_ENGINE_TEST'});print('BAND_POSE_WEIGHT_FIT',reports[-1],flush=True)
(P/'RIM_POSE_WEIGHT_FIT.json').write_text(json.dumps(reports,indent=2))
