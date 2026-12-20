"""Trim the new short-crop surface to its natural hairline and add tiny tapered tufts.
Only Wraith's additive Hair7 mesh is produced. No owner/source head edit.
"""
from pathlib import Path
import sys,json,copy
import numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'published_V10';O=R/'wraith_short_crop_v11';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
s=np.load(O/'crop_surface_v11.npz');pos=s['positions'];norm=s['normals'];uv=s['uv'];faces=s['faces'];N=int(s['N']);M=int(s['M']);bone=int(s['bone']);missing=set(s['missing'].tolist());alpha=np.load(O/'crop_alpha_support_v11.npz')['alpha'];apex=len(pos)-1;mat='female_wraith_v11_short_crop';out=read_smd(O/'cranial_closure_v11.smd');closure=len(out['triangles']);retained=0;fallbackfaces=0

def vert(p,n,t):return [str(bone)]+[f'{v:.7f}' for v in (*p,*n,*t)]+['1',str(bone),'1.00000000']
def samplealpha(t):
 t=np.asarray(t);x=((t[:,0]%1)*alpha.shape[1]).astype(int)%alpha.shape[1];y=np.clip(((1-t[:,1])/.875*alpha.shape[0]).astype(int),0,alpha.shape[0]-1);return alpha[y,x]
for face in faces:
 t=uv[face].copy();pole=np.where(face==apex)[0]
 if np.ptp(t[:,0])>.5:t[t[:,0]<.5,0]+=1
 if len(pole):t[pole[0],0]=np.mean(t[np.arange(3)!=pole[0],0])
 probes=np.concatenate([t,(t+np.roll(t,-1,axis=0))/2,t.mean(0)[None,:]])
 if samplealpha(probes).max()<6:continue
 if any(int(i) in missing for i in face):fallbackfaces+=1
 out['triangles'].append((mat,[vert(pos[i],norm[i],t[k]) for k,i in enumerate(face)]));retained+=1
# Physical short groom: slim, curved, tapered strand bundles rather than alpha chips.
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
surface_tree=BVHTree.FromPolygons(pos.tolist(),faces.tolist(),all_triangles=True);center=s['center'];rng=np.random.default_rng(7729);tufts=0;tufttriangles=0;attempt=0;maxlift=0.;native_fine=[]
def ground(q):
 dr=q-center;dr/=max(np.linalg.norm(dr),1e-9);hit,no,ti,dd=surface_tree.ray_cast(Vector(center),Vector(dr),15.)
 if hit is None:return None,None
 f=faces[ti];n=barycentric_transform(hit,*[Vector(pos[i]) for i in f],*[Vector(norm[i]) for i in f]);n=np.array(n);n/=max(np.linalg.norm(n),1e-9);return np.array(hit),n
while tufts<1320 and attempt<10000:
 attempt+=1;theta=rng.uniform(-np.pi,np.pi);phi=np.arcsin(rng.uniform(-.65,.99))
 if tufts>=1200:phi=np.arcsin(rng.uniform(.95,.99995))
 u=(theta/(2*np.pi)+.5)%1;v=(phi+1.30)/(np.pi/2+1.30);x=u*N;y=v*M;j=min(M-2,max(0,int(y)));k=int(x)%N;fx=x-int(x);fy=np.clip(y-j,0,1);idx=[j*N+k,j*N+(k+1)%N,(j+1)*N+k,(j+1)*N+(k+1)%N];ww=np.array([(1-fx)*(1-fy),fx*(1-fy),(1-fx)*fy,fx*fy]);root=ww@pos[idx];n=ww@norm[idx];n/=max(np.linalg.norm(n),1e-9)
 if tufts>=1200:
  root,n=ground(center+np.array([np.cos(phi)*np.sin(theta),np.cos(phi)*np.cos(theta),np.sin(phi)])*5)
  if root is None:continue
 if samplealpha(np.array([[u,1-(1-v)*.875]]))[0]<210:continue
 if root[2]<62.7:continue
 forward=np.array([.10,-1.,-.12]);down=np.array([.02,-.1,-1.]);backmix=np.clip(n[1]*1.6,0,1);sidemix=np.clip((abs(n[0])-.45)*1.2,0,.65);mix=max(backmix,sidemix);direction=forward*(1-mix)+down*mix;direction-=n*np.dot(direction,n);direction/=max(np.linalg.norm(direction),1e-9);cross=np.cross(n,direction);direction+=cross*rng.uniform(-.19,.19);direction/=max(np.linalg.norm(direction),1e-9);length=rng.uniform(.45,.82);width=rng.uniform(.017,.032);lift=rng.uniform(.032,.078);colouru=rng.uniform(.16,.94);vertices=[];last_side=None
 for t in [0.,1/3,2/3]:
  g,gn=ground(root+direction*length*t)
  if g is None:break
  tangent=direction-gn*np.dot(direction,gn);tangent/=max(np.linalg.norm(tangent),1e-9);side=np.cross(gn,tangent);side/=max(np.linalg.norm(side),1e-9);last_side=side;p=g+gn*(.009+lift*np.sin(np.pi*t)**.8);w=width*(1-t)**.75
  for sign in [-1,1]:
   vn=gn+side*sign*.4;vn/=max(np.linalg.norm(vn),1e-9);vertices.append(vert(p+side*w*sign,vn,[colouru+sign*.006,1-(1008-t*80)/1024]))
 if len(vertices)!=6:continue
 tip,tn=ground(root+direction*length)
 if tip is None:continue
 tip+=tn*.018;vertices.append(vert(tip,tn,[colouru,1-928/1024]))
 for ids in [[0,1,3],[0,3,2],[2,3,5],[2,5,4],[4,5,6]]:
  tr=[vertices[i] for i in ids];pp=np.array([list(map(float,z[1:4])) for z in tr]);avg=np.mean([list(map(float,z[4:7])) for z in tr],axis=0)
  if np.dot(np.cross(pp[1]-pp[0],pp[2]-pp[0]),avg)<0:tr[1],tr[2]=tr[2],tr[1]
  out['triangles'].append((mat,tr));tufttriangles+=1
 maxlift=max(maxlift,lift);tufts+=1
assert fallbackfaces==0,('Hair face used a missing native surface ray',fallbackfaces)
dest=O/'modelsrc/female_wraith/common/fix05_short_hair_base.smd';dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,out);report={'model':'female_wraith','style':'short forward textured crop with actual curved tapered strand bundles; no long side-part sweep','closure_triangles':closure,'main_crop_triangles':retained,'short_strand_bundles':tufts,'extra_crown_coverage_bundles':max(0,tufts-1200),'short_strand_triangles':tufttriangles,'shortened_native_fine_fringe_triangles':len(native_fine),'total_triangles':len(out['triangles']),'previous_V10_triangles':6114,'maximum_tuft_lift_su':maxlift,'fallback_faces':fallbackfaces,'materials':1,'native_face_original_hair_Hawke_belts_holsters_changed':False,'status':'TRIAL_REQUIRES_VISUAL_REVIEW'};(P/'WRAITH_V11_MESH_BUILD.json').write_text(json.dumps(report,indent=2));print('WRAITH_V11_CROP_READY',report,flush=True)
