"""Continuous garment-surface parameterisation, not independent nearest-ray vertex snaps.
Diagnostic trial only; write into band_trial until actual posed renders are reviewed.
Canonical male shell supplies a continuous angle/layer chart; each woman's actual
sleeve supplies the surface and skinning. Keep existing government UV and axial height.
"""
from pathlib import Path
import sys,os,json,collections,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix02');B=Path('/var/tmp/gr_uniform_fix01/candidate');O=R/'band_trial';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
sys.path.insert(0,str(P));from skinning import world

def frame(d):
 w=world(d);a=w['ValveBiped.Bip01_R_UpperArm'][:3,3];ax=w['ValveBiped.Bip01_R_Forearm'][:3,3]-a;ax/=np.linalg.norm(ax);lat=np.array([-1.,0,0]);lat-=ax*np.dot(lat,ax);lat/=np.linalg.norm(lat);front=np.cross(ax,lat)
 if front[1]>0:front=-front
 return a,ax,lat,front

def bary(tr,hit):
 a,b,c=np.array([list(map(float,v[1:4])) for v in tr]);ab=b-a;ac=c-a;h=hit-a;den=np.dot(ab,ab)*np.dot(ac,ac)-np.dot(ab,ac)**2
 v1=(np.dot(ac,ac)*np.dot(h,ab)-np.dot(ab,ac)*np.dot(h,ac))/den if abs(den)>1e-12 else 0;v2=(np.dot(ab,ab)*np.dot(h,ac)-np.dot(ab,ac)*np.dot(h,ab))/den if abs(den)>1e-12 else 0;ww=np.maximum([1-v1-v2,v1,v2],0);ww/=sum(ww);skin=collections.defaultdict(float)
 for coeff,tv in zip(ww,tr):
  for i,w in weights(tv):skin[i]+=coeff*w
 skin=sorted(skin.items(),key=lambda t:-t[1])[:3];total=sum(w for i,w in skin);return [(i,w/total) for i,w in skin]

def midpoint(a,b):return {k:(a[k]+b[k])/2 for k in a}
def subdiv(tr,depth):
 if not depth:return [tr]
 a,b,c=tr;ab=midpoint(a,b);bc=midpoint(b,c);ca=midpoint(c,a);return sum((subdiv(t,depth-1) for t in [[a,ab,ca],[ab,b,bc],[ca,bc,c],[ab,bc,ca]]),[])

def chart(d):
 a,ax,lat,front=frame(d);pts=np.unique(np.array([list(map(float,v[1:4])) for mat,vs in d['triangles'] for v in vs]),axis=0);kd=KDTree(len(pts))
 for i,p in enumerate(pts):kd.insert(Vector(p),i)
 kd.balance();r=pts-a;r-=np.outer(r@ax,ax);rr=np.linalg.norm(r,axis=1);layer={}
 for i,p in enumerate(pts):
  nearest=kd.find_n(Vector(p),2);other=next(j for co,j,dist in nearest if j!=i);layer[tuple(p)]=float(rr[i]>=rr[other])
 return layer

def blur(a):return (np.roll(a,1,axis=1)+np.roll(a,-1,axis=1)+np.pad(a,((1,1),(0,0)),mode='edge')[:-2]+np.pad(a,((1,1),(0,0)),mode='edge')[2:])/4
reports=[]
for ident in os.environ.get('MODELS','female_01,female_rochelle').split(','):
 upper=read_smd(B/'modelsrc'/ident/'fg/upper_long.smd');a,ax,lat,front=frame(upper);tris=[vs for mat,vs in upper['triangles']];vv=[tuple(map(float,v[1:4])) for vs in tris for v in vs];bvh=BVHTree.FromPolygons(vv,[tuple(range(i,i+3)) for i in range(0,len(vv),3)],all_triangles=True)
 for dep in os.environ.get('DEPTS','fg,party').split(','):
  name='band2.smd' if dep=='party' else 'armband.smd'
  female=read_smd(B/'modelsrc'/ident/dep/name);source=read_smd(B/'modelsrc/male_04'/dep/name) if dep!='party' else female;sa,sax,slat,sfront=frame(source);layers=chart(source);rows=[]
  if dep!='party':
   canonical=[]
   for mat,vs in source['triangles']:
    tr=[{'canon':np.array(list(map(float,v[1:4]))),'uv':np.array(list(map(float,v[7:9]))),'layer':np.array(layers[tuple(map(float,v[1:4]))])} for v in vs];canonical+=subdiv(tr,2)
   assert len(canonical)==len(female['triangles'])
   for ctr,(mat,vs) in zip(canonical,female['triangles']):
    tr=[]
    for c,v in zip(ctr,vs):
     assert np.max(abs(c['uv']-np.array(list(map(float,v[7:9])))))<2e-6
     tr.append(dict(c,p=np.array(list(map(float,v[1:4])))))
    rows.append((mat,tr))
  else:
   assert len(source['triangles'])==len(female['triangles'])
   for (sm,svs),(mat,vs) in zip(source['triangles'],female['triangles']):
    tr=[]
    for sv,v in zip(svs,vs):tr.append({'canon':np.array(list(map(float,sv[1:4]))),'p':np.array(list(map(float,v[1:4]))),'uv':np.array(list(map(float,v[7:9]))),'layer':np.array(layers[tuple(map(float,sv[1:4]))])})
    rows += [(mat,t) for t in subdiv(tr,2)]
  ts=[float(np.dot(v['p']-a,ax)) for mat,tr in rows for v in tr];lo,hi=min(ts),max(ts);nt=52;nphi=128;tgrid=np.linspace(lo,hi,nt);phis=np.linspace(-math.pi,math.pi,nphi,endpoint=False);obs=np.full((nt,nphi),np.nan)
  for i,t in enumerate(tgrid):
   center=a+ax*t
   for j,phi in enumerate(phis):
    dr=lat*math.cos(phi)+front*math.sin(phi);hit,no,ix,dist=bvh.ray_cast(Vector(center),Vector(dr),4.1)
    if hit is not None and .45<float(dist)<3.7:obs[i,j]=dist
  valid=np.isfinite(obs);assert valid.mean()>.65,(ident,dep,valid.mean());values=np.where(valid,obs,2.)
  # Missing shoulder sectors are harmonically filled from neighbouring garment samples,
  # then the whole field is gently regularised. No per-vertex fallback discontinuities.
  for _ in range(220):values=np.where(valid,obs,blur(values))
  for _ in range(5):values=values*.65+blur(values)*.35
  normals=collections.defaultdict(lambda:np.zeros(3));newcache={};max_axial=0
  for mat,tr in rows:
   for v in tr:
    c=v['canon']-sa;c-=sax*np.dot(c,sax);c/=max(np.linalg.norm(c),1e-10);phi=math.atan2(np.dot(c,sfront),np.dot(c,slat));t=float(np.dot(v['p']-a,ax));ti=np.clip((t-lo)/(hi-lo)*(nt-1),0,nt-1-1e-7);pi=((phi+math.pi)/(2*math.pi)*nphi)%nphi;i=int(ti);j=int(pi);f=ti-i;g=pi-j;radius=(1-f)*((1-g)*values[i,j]+g*values[i,(j+1)%nphi])+f*((1-g)*values[i+1,j]+g*values[i+1,(j+1)%nphi]);dr=lat*math.cos(phi)+front*math.sin(phi);new=a+ax*t+dr*(radius+.09+.05*float(v['layer']));key=tuple(np.round(new,8));v['new']=new;v['key']=key
    if key not in newcache:
     hit,no,ix,dist=bvh.find_nearest(Vector(new));skin=bary(tris[ix],np.array(hit));newcache[key]=skin
    max_axial=max(max_axial,abs(float(np.dot(new-v['p'],ax))))
   pp=[v['new'] for v in tr];n=np.cross(pp[1]-pp[0],pp[2]-pp[0])
   for v in tr:normals[v['key']]+=n
  ls=header(female)+['triangles'];zero=0
  for mat,tr in rows:
   pp=[v['new'] for v in tr];zero+=np.linalg.norm(np.cross(pp[1]-pp[0],pp[2]-pp[0]))<1e-10;ls.append(mat)
   for v in tr:
    n=normals[v['key']];n=n/max(np.linalg.norm(n),1e-10);skin=newcache[v['key']];ls.append(str(skin[0][0])+' '+' '.join(f'{x:.6f}' for x in (*v['new'],*n,*v['uv']))+' '+str(len(skin))+' '+' '.join(f'{i} {w:.8f}' for i,w in skin))
  dest=O/'modelsrc'/ident/dep/name;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text('\n'.join(ls+['end'])+'\n');reports.append({'model':ident,'department':dep,'source_triangles':len(female['triangles']),'trial_triangles':len(rows),'surface_grid_valid_fraction':float(valid.mean()),'max_axial_vertex_drift_su':max_axial,'near_zero_triangles':int(zero),'status':'UNAPPROVED_TRIAL_PENDING_RENDER','government_original_UV_preserved':dep!='party','party_artwork_UV_interpolated_without_texture_change':dep=='party'});print('CONTINUOUS_BAND_TRIAL',reports[-1],flush=True)
(P/'CONTINUOUS_BAND_TRIAL.json').write_text(json.dumps(reports,indent=2))
