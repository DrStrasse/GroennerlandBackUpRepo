"""Wraith ONLY: lower rounded cranial closure + new close-cropped hair surface.
Original head/face/Hair0-6, Hawke, hats, belts and holsters are read-only.
"""
from pathlib import Path
import sys,copy,json
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'published_V10';O=R/'wraith_short_crop_v11';O.mkdir(exist_ok=True);sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
src=read_smd(B/'modelsrc/female_wraith/common/fix05_bare_scalp.smd');native=read_smd(B/'modelsrc/female_wraith/common/head.smd');mat='female_wraith_v11_short_crop';bone=next(i for i,(n,p) in native['nodes'].items() if n=='ValveBiped.Bip01_Head1');cap=copy.deepcopy(src);cap['triangles']=[];boundary={}
def smooth(x):x=np.clip(x,0,1);return x*x*(3-2*x)
for ma,tr in src['triangles']:
 if max(float(v[8]) for v in tr)>=.12:continue
 tr=copy.deepcopy(tr)
 for v in tr:
  old=tuple(v[1:4]);z=float(v[3]);v[3]=f'{z-.38*float(smooth((z-67.0)/1.8)):.7f}'
  if abs(float(v[8])-.015625)<1e-7:boundary[tuple(v[1:4])]=v[4:7].copy();assert tuple(v[1:4])==old
 cap['triangles'].append((mat,tr))
# Recompute only the copied closure's normals; keep exact native boundary normal values.
acc={}
for ma,tr in cap['triangles']:
 p=np.array([list(map(float,v[1:4])) for v in tr]);n=np.cross(p[1]-p[0],p[2]-p[0])
 for v in tr:acc.setdefault(tuple(v[1:4]),np.zeros(3));acc[tuple(v[1:4])]+=n
for ma,tr in cap['triangles']:
 for v in tr:
  key=tuple(v[1:4]);n=acc[key];n/=max(np.linalg.norm(n),1e-12);v[4:7]=boundary[key] if key in boundary else [f'{x:.7f}' for x in n]
write_smd(O/'cranial_closure_v11.smd',cap)
tri=[tr for ma,tr in native['triangles'] if ma=='kit_facemap_diff']+[tr for ma,tr in cap['triangles']];pp=np.array([[list(map(float,v[1:4])) for v in tr] for tr in tri]);bt=BVHTree.FromPolygons(pp.reshape(-1,3).tolist(),np.arange(pp.size//3).reshape(-1,3).tolist(),all_triangles=True);center=np.array([-.06,-.15,64.7]);N=80;M=32;PHIMIN=-1.30;positions=[];missing=[]
def rad(dr):
 origin=center.copy();travel=0.;outer=0.
 for step in range(18):
  h,n,ti,dist=bt.ray_cast(Vector(origin),Vector(dr),15-travel)
  if h is None:break
  travel+=dist;outer=travel;origin=np.array(h)+dr*.002;travel+=.002
 return outer
for j in range(M):
 phi=PHIMIN+(np.pi/2-PHIMIN)*j/M
 for k in range(N):
  theta=(k/N-.5)*2*np.pi;dr=np.array([np.cos(phi)*np.sin(theta),np.cos(phi)*np.cos(theta),np.sin(phi)]);r=rad(dr)
  if r==0:r=3.1;missing.append(j*N+k)
  q=center+dr*r;top=float(smooth((q[2]-65.1)/2.6));thick=.045+.095*top;thick+=.022*np.exp(-((abs(theta)-2.55)/.65)**2)*top;thick+=.012*np.sin(theta*5+.4)*top*np.cos(phi)**2;positions.append(center+dr*(r+thick))
pos=np.array(positions);rf=np.linalg.norm(pos-center,axis=1).reshape(M,N);blur=np.zeros_like(rf);wt=0.
for dj in [-1,0,1]:
 for dk in [-1,0,1]:
  w=2. if dj==0 and dk==0 else 1.;blur+=np.roll(rf[np.clip(np.arange(M)+dj,0,M-1)],dk,axis=1)*w;wt+=w
blur/=wt;delta=np.maximum(0,np.minimum(.025,blur-rf));dirs=(pos-center)/np.maximum(np.linalg.norm(pos-center,axis=1)[:,None],1e-12);pos+=dirs*delta.reshape(-1,1)
top=rad(np.array([0.,0.,1.]));apex=len(pos);pos=np.vstack([pos,center+[0,0,top+.15]]);uv=[(k/N,1-(1-j/M)*.875) for j in range(M) for k in range(N)]+[(.5,1.)];faces=[]
for j in range(M-1):
 for k in range(N):
  a=j*N+k;b=j*N+(k+1)%N;c=(j+1)*N+k;d=(j+1)*N+(k+1)%N;faces.extend([(a,b,d),(a,d,c)])
for k in range(N):faces.append(((M-1)*N+k,(M-1)*N+(k+1)%N,apex))
faces=np.array(faces);cr=np.cross(pos[faces[:,1]]-pos[faces[:,0]],pos[faces[:,2]]-pos[faces[:,0]]);bad=np.sum(cr*(pos[faces].mean(1)-center),axis=1)<0;faces[bad]=faces[bad][:,[0,2,1]];cr=np.cross(pos[faces[:,1]]-pos[faces[:,0]],pos[faces[:,2]]-pos[faces[:,0]]);norm=np.zeros_like(pos)
for k in range(3):np.add.at(norm,faces[:,k],cr)
norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-12);np.savez_compressed(O/'crop_surface_v11.npz',positions=pos,normals=norm,uv=np.array(uv),faces=faces,N=N,M=M,center=center,missing=np.array(missing),bone=bone)
report={'model':'female_wraith','only_short_base_changed':True,'native_boundary_positions_unchanged':len(boundary),'copied_closure_triangles':len(cap['triangles']),'new_cranial_closure_top_z':max(float(v[3]) for ma,tr in cap['triangles'] for v in tr),'hair_main_surface_top_z':float(pos[:,2].max()),'long_parted_V10_hair_surface_not_reused':True,'status':'TRIAL_NOT_VISUALLY_REVIEWED'};(P/'WRAITH_V11_SURFACE_BUILD.json').write_text(json.dumps(report,indent=2));print('WRAITH_V11_NEW_CROP_SURFACE',report,flush=True)
