"""A single non-overlapping radial hair sheet, actual owner-surface guided.
The native weighted closure seam remains exactly the approved scope's immutable boundary.
"""
from pathlib import Path
import bpy,sys,json,copy,struct
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';I=R/'short_base_v9';T=R/'short_base_v10b_checkpoint';O=R/'short_base_v10c';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
N=96;RINGS=36;PHIMIN=-1.30;rows=[]
def rgba_vtf(p):
 raw=p.read_bytes();w,h=struct.unpack_from('<HH',raw,16);return np.frombuffer(raw[-w*h*4:],np.uint8).reshape(h,w,4)
for ident,facemat in [('female_hawke','hawke_face'),('female_wraith','kit_facemap_diff')]:
 source=read_smd(I/'modelsrc'/ident/'common/fix05_short_hair_base.smd');native=read_smd(B/'modelsrc'/ident/'common/head.smd');oldskin=[tr for ma,tr in source['triangles'] if ma.endswith('skull_skin')];oldhair=[tr for ma,tr in source['triangles'] if ma.endswith('short_hair')];body=[tr for ma,tr in native['triangles'] if ma==facemat]+oldskin;alltr=body+oldhair;pp=np.array([[list(map(float,v[1:4])) for v in tr] for tr in alltr]);bt=BVHTree.FromPolygons(pp.reshape(-1,3).tolist(),np.arange(pp.size//3).reshape(-1,3).tolist(),all_triangles=True);center=np.array([0 if ident=='female_hawke' else -.06,-.15,64.7]);bone=next(i for i,(name,pa) in source['nodes'].items() if name=='ValveBiped.Bip01_Head1');srca=rgba_vtf(I/'addon/materials/models/gr/female_fix05/short_base_v9'/(ident+'_v9_short_hair.vtf'))[:,:,3];alpha=np.load(O/(ident+'_baked_hair_support.npz'))['alpha'];pos=[];uv=[];missing=0;missing_ids=set()
 def radius(dr):
  origin=center.copy();travel=0.;outer=0.
  for step in range(24):
   hit,no,ti,dist=bt.ray_cast(Vector(origin),Vector(dr),15-travel)
   if hit is None:break
   travel+=dist;visible=True
   if ti>=len(body):
    tr=alltr[ti];q=barycentric_transform(hit,*[Vector(p) for p in pp[ti]],*[Vector((float(v[7]),float(v[8]),0)) for v in tr]);y=int(((1-q.y)%1)*srca.shape[0])%srca.shape[0];x=int((q.x%1)*srca.shape[1])%srca.shape[1];visible=srca[y,x]>10
   if visible:outer=travel
   origin=np.array(hit)+dr*.002;travel+=.002
  return outer
 for j in range(RINGS):
  phi=PHIMIN+(np.pi/2-PHIMIN)*j/RINGS
  for k in range(N):
   u=k/N;theta=(u-.5)*2*np.pi;dr=np.array([np.cos(phi)*np.sin(theta),np.cos(phi)*np.cos(theta),np.sin(phi)]);rad=radius(dr)
   if not rad:rad=3.1;missing+=1;missing_ids.add(len(pos))
   pos.append(center+dr*(rad+.012));uv.append((u,1-(1-j/RINGS)*.875))
 # Round the inherited max-surface junction at the lower occiput.
 # This is the NEW hair sheet only. At most .06 SU; native head is not edited.
 pos=np.array(pos);rf=np.linalg.norm(pos-center,axis=1).reshape(RINGS,N);blur=np.zeros_like(rf);weight=0.
 for dj in range(-3,4):
  for dk in range(-2,3):
   w=np.exp(-.5*((dj/1.2)**2+(dk/1.0)**2));indices=np.clip(np.arange(RINGS)+dj,0,RINGS-1);blur+=np.roll(rf[indices],dk,axis=1)*w;weight+=w
 blur/=weight;maximum_transition_move=0.
 for j in range(RINGS):
  phi=PHIMIN+(np.pi/2-PHIMIN)*j/RINGS
  for k in range(N):
   theta=(k/N-.5)*2*np.pi;fade=np.exp(-.5*((phi+.50)/.28)**4)*np.exp(-.5*(theta/1.05)**6);delta=np.clip((blur[j,k]-rf[j,k])*.85,-.045,.06)*fade;idx=j*N+k;pos[idx]=center+(pos[idx]-center)*(1+delta/max(rf[j,k],1e-9));maximum_transition_move=max(maximum_transition_move,abs(float(delta)))
 top=radius(np.array([0.,0.,1.]));apex=len(pos);pos=np.vstack([pos,center+[0,0,top+.012]]);uv.append((.5,1.));faces=[]
 for j in range(RINGS-1):
  for k in range(N):
   a=j*N+k;b=j*N+(k+1)%N;c=(j+1)*N+k;d=(j+1)*N+(k+1)%N;faces.extend([(a,b,d),(a,d,c)])
 for k in range(N):faces.append(((RINGS-1)*N+k,(RINGS-1)*N+(k+1)%N,apex))
 faces=np.array(faces);cross=np.cross(pos[faces[:,1]]-pos[faces[:,0]],pos[faces[:,2]]-pos[faces[:,0]]);inward=np.sum(cross*(pos[faces].mean(1)-center),axis=1)<0;faces[inward]=faces[inward][:,[0,2,1]];cross=np.cross(pos[faces[:,1]]-pos[faces[:,0]],pos[faces[:,2]]-pos[faces[:,0]]);norm=np.zeros_like(pos)
 for k in range(3):np.add.at(norm,faces[:,k],cross)
 norm/=np.maximum(np.linalg.norm(norm,axis=1)[:,None],1e-9)
 out=read_smd(T/'modelsrc'/ident/'common/fix05_short_hair_base.smd');out['triangles']=[(ma,tr) for ma,tr in out['triangles'] if max(float(v[8]) for v in tr)<.12];skin=len(out['triangles']);haircount=0;retained_fallback_faces=0;opaque_fallback_vertices=set()
 for face in faces:
  tuv=np.array([uv[i] for i in face]);pole=np.where(face==apex)[0]
  if len(pole):
   other=[k for k in range(3) if face[k]!=apex]
   if abs(tuv[other[0],0]-tuv[other[1],0])>.5:tuv[tuv[:,0]<.5,0]+=1
   tuv[pole[0],0]=(tuv[other[0],0]+tuv[other[1],0])/2
  elif np.ptp(tuv[:,0])>.5:tuv[tuv[:,0]<.5,0]+=1
  probes=np.concatenate([tuv,(tuv+np.roll(tuv,-1,axis=0))/2,tuv.mean(0)[None,:]],axis=0);yy=np.clip(((1-probes[:,1])/.875*alpha.shape[0]).astype(int),0,alpha.shape[0]-1);xx=((probes[:,0]%1)*alpha.shape[1]).astype(int)%alpha.shape[1]
  if alpha[yy,xx].max()<6:continue
  if any(i in missing_ids for i in face):retained_fallback_faces+=1
  for k,i in enumerate(face):
   if i in missing_ids and alpha[yy[k],xx[k]]>107:opaque_fallback_vertices.add(int(i))
  tr=[]
  for k,i in enumerate(face):tr.append([str(bone)]+[f'{x:.7f}' for x in (*pos[i],*norm[i],*tuv[k])]+['1',str(bone),'1.00000000'])
  out['triangles'].append((ident+'_v10_short_base',tr));haircount+=1
 dst=O/'modelsrc'/ident/'common/fix05_short_hair_base.smd';dst.parent.mkdir(parents=True,exist_ok=True);write_smd(dst,out);rows.append({'model':ident,'v9_total_triangles':len(source['triangles']),'v10_continuous_total_triangles':len(out['triangles']),'v10_skin_triangles':skin,'v10_continuous_hair_triangles':haircount,'polygon_reduction_percent':100*(1-len(out['triangles'])/len(source['triangles'])),'regular_longitudes':N,'latitude_rings':RINGS,'missing_surface_rays':missing,'retained_hair_faces_touching_fallback':retained_fallback_faces,'opaque_fallback_vertex_count':len(opaque_fallback_vertices),'new_hair_surface':'one radial sheet, no overlapping native atlas islands','native_cap_seam_and_weights':'unchanged from numerically checked V10b cap','material_slots':1,'new_lower_occipital_transition_max_move_su':maximum_transition_move,'status':'REQUIRES_CLOSE_VIEW_AND_HAT_FIT_REVIEW'});print('V10_CONTINUOUS_MESH',rows[-1],flush=True)
(P/'SHORT_BASE_V10_CONTINUOUS_MESH.json').write_text(json.dumps(rows,indent=2))
