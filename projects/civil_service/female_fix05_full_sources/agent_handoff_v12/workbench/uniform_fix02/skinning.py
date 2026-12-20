import numpy as np,math

def world(d):
 out={}
 def get(i):
  if i in out:return out[i]
  x,y,z,rx,ry,rz=d['frames'][0][i];cx,sx=math.cos(rx),math.sin(rx);cy,sy=math.cos(ry),math.sin(ry);cz,sz=math.cos(rz),math.sin(rz);m=np.eye(4);m[:3,:3]=np.array([[cz,-sz,0],[sz,cz,0],[0,0,1]])@np.array([[cy,0,sy],[0,1,0],[-sy,0,cy]])@np.array([[1,0,0],[0,cx,-sx],[0,sx,cx]]);m[:3,3]=[x,y,z];p=d['nodes'][i][1];out[i]=get(p)@m if p>=0 else m;return out[i]
 return {n:get(i) for i,(n,p) in d['nodes'].items()}

def pose_matrices(d,pose):
 w=world(d);ids={n:i for i,(n,p) in d['nodes'].items()};out={i:np.eye(4) for i in d['nodes']}
 if pose=='rest':return out
 def apply(name,axis,angle):
  bid=ids[name];axis=np.array(axis,dtype=float);axis/=np.linalg.norm(axis);x,y,z=axis;c=math.cos(angle);s=math.sin(angle);C=1-c;r=np.array([[x*x*C+c,x*y*C-z*s,x*z*C+y*s],[y*x*C+z*s,y*y*C+c,y*z*C-x*s],[z*x*C-y*s,z*y*C+x*s,z*z*C+c]]);pivot=w[name][:3,3];T=np.eye(4);T[:3,:3]=r;T[:3,3]=pivot-r@pivot
  for i in d['nodes']:
   j=i
   while j>=0 and j!=bid:j=d['nodes'][j][1]
   if j==bid:out[i]=T@out[i]
 fore='ValveBiped.Bip01_R_Forearm';upper='ValveBiped.Bip01_R_UpperArm';hand='ValveBiped.Bip01_R_Hand';direction=w[hand][:3,3]-w[fore][:3,3];axis=np.cross(direction,[0,-1,0]);apply(fore,axis,math.radians(95))
 if pose=='raised':apply(upper,[0,1,0],math.radians(35))
 return out
