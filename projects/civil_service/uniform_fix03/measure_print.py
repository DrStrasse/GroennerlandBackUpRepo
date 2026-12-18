from pathlib import Path
import sys,numpy as np
K=Path('/var/tmp/gr_uniform_fix02/kit');sys.path.insert(0,str(K/'tools'));sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'uniform_fix02'));from smd_io_v26 import read_smd,weights;from skinning import pose_matrices
for kit in [K,Path('/var/tmp/gr_uniform_fix03/kit')]:
 d=read_smd(kit/'modelsrc/female_01/fg/armband.smd');vs=[v for m,t in d['triangles'] for v in t];pos=np.array([list(map(float,v[1:4])) for v in vs]);uv=np.array([list(map(float,v[7:9])) for v in vs]);center=np.array([.785,.6] if kit==K else [.5,.5]);sel=(abs(uv[:,0]-center[0])<.06)&(abs(uv[:,1]-center[1])<.08)&(pos[:,0]<-6)
 for pose in ['rest','raised']:
  T=pose_matrices(d,pose);ps=[]
  for v in np.array(vs,dtype=object)[sel]:
   p=np.array([*map(float,v[1:4]),1]);q=sum((T[i]@p)[:3]*w for i,w in weights(v));ps.append([-q[1],q[2]])
  A=np.c_[uv[sel]-center,np.ones(sum(sel))];C=np.linalg.lstsq(A,np.array(ps),rcond=None)[0];print(kit.name,str(kit.parent),pose,'points',sum(sel),'J_uv2screen',C[:2].tolist())
