from pathlib import Path
import sys,json,copy,shutil,os,math
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';S=R/'head_trial_v3';H=R/'head_trial_v4';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
if not H.exists():shutil.copytree(S,H,copy_function=os.link)
def save(path,d):
 if path.exists():path.unlink()
 write_smd(path,d)
def smooth_normals(d,orig):
 acc={};keys=[];vlist=[];normals=[]
 for (_,tr),(_,ot) in zip(d['triangles'],orig['triangles']):
  pts=np.array([list(map(float,v[1:4])) for v in tr]);oldp=np.array([list(map(float,v[1:4])) for v in ot]);n=np.cross(pts[1]-pts[0],pts[2]-pts[0]);on=np.cross(oldp[1]-oldp[0],oldp[2]-oldp[0])
  for v,ov in zip(tr,ot):
   key=tuple(round(float(x),4) for x in ov[1:7]);sgn=1 if np.dot(on,np.array(list(map(float,ov[4:7]))))>=0 else -1;nn=n*sgn;acc[key]=acc.get(key,np.zeros(3))+nn;keys.append(key);vlist.append(v);normals.append(nn)
 for key,v,nn in zip(keys,vlist,normals):
  norm=acc[key].copy()
  if np.linalg.norm(norm)<1e-12:norm=np.array(list(map(float,v[4:7])))
  norm/=max(np.linalg.norm(norm),1e-12)
  if np.dot(norm,nn)<0 and np.linalg.norm(nn)>1e-12:norm=nn/np.linalg.norm(nn)
  v[4:7]=[f'{x:.8f}' for x in norm]
rows=[]
for ident in ['female_04','female_fang','female_hawke']:
 for dep in ['fg','party']:
  folder=H/'modelsrc'/ident/dep;hat=read_smd(folder/'hat_cap.smd');pts=[];fs=[]
  for mat,tr in hat['triangles']:fs.append(tuple(range(len(pts),len(pts)+3)));pts += [tuple(map(float,v[1:4])) for v in tr]
  tree=BVHTree.FromPolygons(pts,fs,all_triangles=True);hair=read_smd(S/folder.relative_to(H)/'fix05_hair_hat2.smd');original=copy.deepcopy(hair);center=np.array([0.,-.6,68.]);cache={};count=0;largest=0
  for mat,tr in hair['triangles']:
   for v in tr:
    key=tuple(v[1:4]);p=np.array(list(map(float,key)))
    if key not in cache:
     q=p.copy()
     if p[2]>65.8:
      ray=p-center;length=np.linalg.norm(ray);hit,_,_,dist=tree.ray_cast(Vector(center),Vector(ray/max(length,1e-9)),25)
      if hit is not None and length>dist-.30:
       amount=min(1,max(0,(p[2]-65.8)/.65));amount=amount*amount*(3-2*amount);q=p+(center+ray/max(length,1e-9)*(dist-.30)-p)*amount
      top,_,_,_=tree.ray_cast(Vector((q[0],q[1],80)),Vector((0,0,-1)),20)
      if top is not None and q[2]>top.z-.30:q[2]=top.z-.30
     cache[key]=q
    q=cache[key];delta=float(np.linalg.norm(q-p));largest=max(largest,delta);count+=int(delta>1e-5);v[1:4]=[f'{x:.7f}' for x in q]
  smooth_normals(hair,original);save(folder/'fix05_hair_hat2.smd',hair);rows.append({'model':ident,'department':dep,'file':'fix05_hair_hat2.smd','patch':'tuck against actual cap band as well as cloth shell','changed_corners':count,'maximum_additional_tuck_su':largest})
# Rochelle's native integrated ponytail is immutable. A local rear opening/arch
# in the LOWER rim accommodates the tail; no overall hat lift or hair cutting.
for dep in ['fg','party']:
 for fn in ['hat_peaked.smd','hat_cap.smd','hat_beret.smd']:
  path=H/'modelsrc/female_rochelle'/dep/fn;d=read_smd(S/path.relative_to(H));original=copy.deepcopy(d);count=0;largest=0
  for mat,tr in d['triangles']:
   for v in tr:
    x,y,z=map(float,v[1:4]);wx=max(0,1-((x+.25)/1.55)**2);wy=min(1,max(0,(y-3.4)/1.2));opening=66.0+1.55*wx*wy;delta=max(0,opening-z) if y>3.4 else 0
    if delta:count+=1;largest=max(largest,delta);v[3]=f'{z+delta:.7f}'
  smooth_normals(d,original);save(path,d);rows.append({'model':'female_rochelle','department':dep,'file':fn,'patch':'local rear lower-rim ponytail arch, native integrated hair unchanged','changed_corners':count,'max_rim_rise_su':largest,'whole_hat_raised':False})
(P/'HEAD_FIT_FOCUSED_CORRECTIONS.json').write_text(json.dumps(rows,indent=2));print('FOCUSED_HEAD_CORRECTIONS',len(rows),flush=True)
