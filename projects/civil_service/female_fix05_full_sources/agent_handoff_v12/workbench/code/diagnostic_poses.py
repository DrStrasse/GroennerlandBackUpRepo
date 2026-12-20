"""Source-skeleton diagnostic poses; NOT recorded GMod animation acceptance."""
import math
import numpy as np
from skinning import world

def matrices(d,pose):
 w=world(d);ids={n:i for i,(n,p) in d['nodes'].items()};out={i:np.eye(4) for i in d['nodes']}
 def apply(name,axis,angle):
  if name not in ids:return
  bid=ids[name];axis=np.array(axis,dtype=float);axis/=max(np.linalg.norm(axis),1e-12);x,y,z=axis;c=math.cos(angle);s=math.sin(angle);C=1-c;r=np.array([[x*x*C+c,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,y*y*C+c,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,z*z*C+c]]);pivot=(out[bid]@np.r_[w[name][:3,3],1])[:3];T=np.eye(4);T[:3,:3]=r;T[:3,3]=pivot-r@pivot
  for i in d['nodes']:
   j=i
   while j>=0 and j!=bid:j=d['nodes'][j][1]
   if j==bid:out[i]=T@out[i]
 if pose in ['arms_forward','arms_up']:
  for side in ['L','R']:
   upper=f'ValveBiped.Bip01_{side}_UpperArm';fore=f'ValveBiped.Bip01_{side}_Forearm';v=w[fore][:3,3]-w[upper][:3,3];v/=np.linalg.norm(v);target=np.array([0.,-1.,.1]) if pose=='arms_forward' else np.array([0.,-.1,1.]);target/=np.linalg.norm(target);ax=np.cross(v,target);apply(upper,ax,math.acos(np.clip(np.dot(v,target),-1,1)))
 if pose=='crouch':
  for i in out:out[i][2,3]=-8.
  for side in ['L','R']:
   apply(f'ValveBiped.Bip01_{side}_Thigh',[1,0,0],math.radians(-45));apply(f'ValveBiped.Bip01_{side}_Calf',[1,0,0],math.radians(85))
  apply('ValveBiped.Bip01_Spine',[1,0,0],math.radians(25))
 if pose=='head_turn':apply('ValveBiped.Bip01_Head1',[0,0,1],math.radians(35))
 if pose=='head_tilt':apply('ValveBiped.Bip01_Head1',[0,1,0],math.radians(20))
 return out

def deform(d,pose,weights):
 vv=[v for _,tr in d['triangles'] for v in tr];p=np.array([list(map(float,v[1:4])) for v in vv]);n=np.array([list(map(float,v[4:7])) for v in vv]);mm=matrices(d,pose);pp=np.zeros_like(p);nn=np.zeros_like(n);ws={}
 for j,v in enumerate(vv):
  for i,w in weights(v):ws.setdefault(i,[]).append((j,w))
 for i,rows in ws.items():
  idx=np.array([a for a,b in rows]);ww=np.array([b for a,b in rows])[:,None];pp[idx]+=((p[idx]@mm[i][:3,:3].T)+mm[i][:3,3])*ww;nn[idx]+=(n[idx]@mm[i][:3,:3].T)*ww
 nn/=np.maximum(np.linalg.norm(nn,axis=1)[:,None],1e-12);return pp,nn
