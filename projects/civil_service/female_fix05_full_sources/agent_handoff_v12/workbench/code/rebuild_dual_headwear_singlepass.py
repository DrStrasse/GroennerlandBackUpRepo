"""Reproduce compact dual-role hats in memory, avoiding huge intermediate directories.
Uses the same owner profiles, local corrections and two original/copy roles. Includes
user-approved removable scalp geometry in fit constraints for Hawke/Wraith.
"""
from pathlib import Path
import sys,os,json,copy
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'head_dual_v8';S=R/'scalp_sources'
src=(P/'fit_headwear_dual.py').read_text().split('mods=')[0];src=src.replace('(1-rear)*back*smooth(back/1.0)','(1-rear)*back*smooth(back/1.0)*smooth((q[:,2]-67.4)/1.2)');ns={'__file__':str(P/'fit_headwear_dual.py')};exec(compile(src,'compact_hat_functions','exec'),ns);read_smd=ns['read_smd'];write_smd=ns['write_smd'];map_base=ns['map_base'];normals=ns['remake_normals'];profiles=ns['PROFILES'];smooth=ns['smooth'];rows=[]
CAP_SHIFT={'female_01':.35,'female_02':0.,'female_03':0.,'female_04':.14,'female_06':.25,'female_07':.25,'female_fang':.4,'female_hawke':.3,'female_rochelle':0.,'female_wraith':.3,'female_zoey':0.}
PATCHES={'female_06':[([-0.65,1.65,69.15],[1.6,1.55,1.0],[0.,.08,.48])],'female_07':[([-2.55,.4,68.65],[.95,1.,.9],[-.24,0.,.22])],'female_rochelle':[([0.,3.5,67.8],[1.5,1.,1.],[0.,.26,.26])],'female_zoey':[([0.,2.7,66.8],[2.6,.9,.75],[0.,.16,.08])]}
step=.14;xs=np.arange(-5.3,5.3+step,step);ys=np.arange(-5.7,5.5+step,step);XX,YY=np.meshgrid(xs,ys);grid=np.column_stack([XX.ravel(),YY.ravel()]);shape=XX.shape

def tree(p):return BVHTree.FromPolygons(p.tolist(),np.arange(len(p)).reshape(-1,3).tolist(),all_triangles=True)
def sample(a,p):
 x=np.clip((p[:,0]-xs[0])/step,0,len(xs)-1.000001);y=np.clip((p[:,1]-ys[0])/step,0,len(ys)-1.000001);ix=x.astype(int);iy=y.astype(int);tx=x-ix;ty=y-iy;return (1-ty)*((1-tx)*a[iy,ix]+tx*a[iy,ix+1])+ty*((1-tx)*a[iy+1,ix]+tx*a[iy+1,ix+1])
def height(bt):
 out=[]
 for x,y in grid:
  h,_,_,_=bt.ray_cast(Vector((x,y,80)),Vector((0,0,-1)),20);out.append(h.z if h is not None else 0.)
 return np.array(out).reshape(shape)
def roof_fit(p,hz,radius):
 roof=height(tree(p));valid=(hz>68.05)&(roof>67.7);field=np.where(valid,np.maximum(0.,hz+.13-roof),0.);peak=float(field.max());assert peak<1.85,('excess local roof correction',ident,hat,peak)
 pad=np.pad(field,radius);dil=np.maximum.reduce([pad[y:y+shape[0],x:x+shape[1]] for y in range(2*radius+1) for x in range(2*radius+1)]);pad=np.pad(dil,2);avg=sum(pad[y:y+shape[0],x:x+shape[1]] for y in range(5) for x in range(5))/25;field=np.maximum(field,avg);hh=sample(roof,p);dd=sample(field,p);q=p.copy();q[:,2]+=dd*smooth((p[:,2]-(hh-1.15))/1.0);return q

def gaussian(p,c,r,delta):
 w=np.maximum(0,1-np.sum(((p-np.array(c))/np.array(r))**2,axis=1))**3;return p+w[:,None]*np.array(delta)
def residual(p,samples):
 orig=p.copy();history=[]
 for iteration in range(3):
  bt=tree(p);unique,iv=np.unique(np.round(p,7),axis=0,return_inverse=True);seeds=np.zeros(len(unique));hits=0;worst=0.
  for s in samples:
   h,_,ix,_=bt.ray_cast(Vector((s[0],s[1],80)),Vector((0,0,-1)),20)
   if h is None or h.z<67.65:continue
   deficit=s[2]+.12-h.z
   if deficit>.008:
    hits+=1;worst=max(worst,deficit)
    for v in iv[ix*3:ix*3+3]:seeds[v]=max(seeds[v],deficit+.015)
  history.append({'iteration':iteration,'samples_needing_clearance':hits,'max_deficit_su':float(worst)})
  if not hits:break
  kd=KDTree(len(unique))
  for j,q in enumerate(unique):kd.insert(Vector(q),j)
  kd.balance();delta=seeds.copy()
  for j in np.where(seeds>0)[0]:
   for q,k,dist in kd.find_range(Vector(unique[j]),1.0):delta[k]=max(delta[k],seeds[j]*(1. if dist<.25 else max(0,1-((dist-.25)/.75)**2)**2))
  unique[:,2]+=delta;p=unique[iv];assert (p[:,2]-orig[:,2]).max()<.9,(ident,hat,'large residual local displacement')
 return p,history
headcache={}
for m in json.loads((B/'MODELS.json').read_text()):
 if m['department'] not in ['fg','party']:continue
 ident=m['model'];dep=m['department']
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 ns['ident']=ident;folder=(B/m['qc']).parent;hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None);has_external=bool(hg and hg['states'][0]['file']);head=read_smd(folder/'../common/head.smd');headbone=next(i for i,(n,p) in head['nodes'].items() if n=='ValveBiped.Bip01_Head1')
 if ident not in headcache:
  scalp=S/'modelsrc'/ident/'common/fix05_bare_scalp.smd'
  if scalp.exists():head['triangles']+=read_smd(scalp)['triangles']
  hp=np.array([[list(map(float,v[1:4])) for v in t] for _,t in head['triangles']]);samples=np.concatenate([hp.reshape(-1,3),hp.mean(1),(hp[:,0]+hp[:,1])/2,(hp[:,1]+hp[:,2])/2,(hp[:,2]+hp[:,0])/2]);samples=np.unique(np.round(samples[samples[:,2]>67.85],6),axis=0);headcache[ident]=(height(tree(hp.reshape(-1,3))),samples,scalp.exists())
 hz,samples,has_scalp=headcache[ident];dest=O/'modelsrc'/ident/dep;dest.mkdir(parents=True,exist_ok=True)
 for hat in ['hat_peaked','hat_cap','hat_beret']:
  source=read_smd(folder/(hat+'.smd'));vsource=[v for _,tr in source['triangles'] for v in tr];pos=np.array([list(map(float,v[1:4])) for v in vsource])
  for role in ['base','hair']:
   q=map_base(pos,profiles[ident],hat,role=='hair' and has_external)
   if hat=='hat_peaked':q=roof_fit(q,hz,1)
   if hat=='hat_cap':q=roof_fit(q,hz,1);q[:,1]+=CAP_SHIFT[ident];q=roof_fit(q,hz,1)
   if hat=='hat_beret':
    for c,r,delta in PATCHES.get(ident,[]):q=gaussian(q,c,r,delta)
    q=roof_fit(q,hz,1);q=roof_fit(q,hz,4)
    if ident=='female_03':q=gaussian(q,[-2.35,-3.72,65.98],[.65,.75,.65],[0.,0.,.26])
   q,history=residual(q,samples);out=copy.deepcopy(source)
   for j,v in enumerate(v for _,tr in out['triangles'] for v in tr):v[0]=str(headbone);v[1:4]=[f'{x:.7f}' for x in q[j]];v[9:]=['1',str(headbone),'1.00000000']
   normals(out,source);name=hat+('_hair' if role=='hair' else '')+'.smd';path=dest/name
   if path.exists():path.unlink()
   write_smd(path,out);rows.append({'model':ident,'department':dep,'role':role,'file':name,'owner_profile':list(profiles[ident]),'scalp_included_in_anatomical_fit':has_scalp,'original_head_hair_unchanged':True,'UV_and_materials_unchanged':True,'weights_native_Head1_1':True,'residual_sampling':history,'acceptance':'WORKING_REQUIRES_VISUAL_REVIEW'});print('DUAL_SINGLEPASS_FIT',ident,dep,name,history[-1],flush=True)
 (P/'HEADWEAR_DUAL_SINGLEPASS_FIT.json').write_text(json.dumps(rows,indent=2))
print('DUAL_SINGLEPASS_COMPLETE',len(rows),flush=True)
