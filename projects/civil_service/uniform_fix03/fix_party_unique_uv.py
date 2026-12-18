"""PARTY print uses its own female chart: the old atlas has overlapping islands
that can create a second narrow glyph on the side. Flat red PARTY cloth has no
woven UV detail to preserve. Keep every position/normal/weight/topology token exact.
"""
from pathlib import Path
import sys,json,struct
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_uniform_fix02/kit');K=Path('/var/tmp/gr_uniform_fix03/kit');sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));from skinning import world,pose_matrices
rows=[r for r in json.loads((P/'FEMALE_UPRIGHT_TRIAL.json').read_text())['meshes'] if r['department']=='party'];D=K/'addon/materials/models/gr/uniform_fix03/female_bands'
def put(p,data):
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def vtf(im):
 levels=[im.convert('RGBA')]
 while levels[-1].width>1 or levels[-1].height>1:levels.append(levels[-1].resize((max(1,levels[-1].width//2),max(1,levels[-1].height//2)),Image.Resampling.BOX))
 hd=bytearray(80);hd[:4]=b'VTF\0';struct.pack_into('<III',hd,4,7,2,80);struct.pack_into('<HHIHH',hd,16,im.width,im.height,0,1,0);struct.pack_into('<fI',hd,48,1.,0);hd[56]=len(levels);struct.pack_into('<I',hd,57,0xffffffff);struct.pack_into('<H',hd,63,1);return bytes(hd)+b''.join(i.tobytes() for i in reversed(levels))
image=Image.open(P/'artwork/party_female_upright.png');binary=vtf(image);reports=[]
for r in rows:
 ident=r['model'];src=B/'modelsrc'/ident/'party/band2.smd';d=read_smd(src);w=world(d);origin=w['ValveBiped.Bip01_R_UpperArm'][:3,3];ax=-np.array(r['vertical_in_native_bind']);lat=np.array([-1.,0,0]);lat-=ax*np.dot(lat,ax);lat/=np.linalg.norm(lat);H=np.array(r['horizontal_in_native_bind']);us,vs=r['UV_scale_per_su'];k,q=r['three_pose_residual_UV_shear_correction'];center=origin+ax*r['centre_along_upperarm_su'];mat=ident+'_party_upright';out=[]
 for m,tr in d['triangles']:
  if m=='u_26a0d5b390e83407':
   positions=np.array([list(map(float,v[1:4])) for v in tr]);rad=positions-origin;angles=np.arctan2(rad@H,rad@lat)
   if np.ptp(angles)>np.pi:angles=np.where(angles<0,angles+2*np.pi,angles)
   for v,p,angle in zip(tr,positions,angles):
    t=(p-origin)@ax;u=float(.5+1.12*angle*us);vv=float(.5-(t-r['centre_along_upperarm_su'])*vs)
    # Continuous cylinder chart; unwrap each rear seam triangle BEFORE clamping.
    # No per-vertex front/back cut, which would interpolate a second print at its edge.
    u,vv=float(np.clip(u+k*(vv-.5),.015,.985)),float(np.clip(vv+q*(u-.5),.015,.985))
    v[7:9]=[f'{u:.8f}',f'{vv:.8f}']
   m=mat
  out.append((m,tr))
 selected=[v for m,tr in out if m==mat for v in tr if abs(float(v[7])-.5)<.16 and abs(float(v[8])-.5)<.21]
 deltas=[]
 if len(selected)>15:
  uu=np.array([list(map(float,v[7:9])) for v in selected]);design=np.c_[uu-.5,np.ones(len(uu))]
  for pose in ['rest','elbow','raised']:
   transforms=pose_matrices(d,pose);screen=[]
   for v in selected:
    point=np.r_[list(map(float,v[1:4])),1.];zz=sum((transforms[i]@point)[:3]*ww for i,ww in weights(v));screen.append([-zz[1],zz[2]+.08*zz[0]])
   jac=np.linalg.lstsq(design,np.array(screen),rcond=None)[0];deltas.append([float(jac[1,0]/jac[0,0]),float(jac[0,1]/jac[1,1])])
  delta=np.clip(np.mean(deltas,axis=0),-.3,.3)
  for m,tr in out:
   if m!=mat:continue
   for v in tr:
    u,vv=map(float,v[7:9]);v[7:9]=[f'{np.clip(u+delta[0]*(vv-.5),.015,.985):.8f}',f'{np.clip(vv+delta[1]*(u-.5),.015,.985):.8f}']
 else:delta=np.zeros(2)
 ls=header(d)+['triangles']
 for m,tr in out:ls+=[m]+[' '.join(v) for v in tr]
 put(K/'modelsrc'/ident/'party/band2.smd','\n'.join(ls+['end'])+'\n');put(D/(mat+'.vtf'),binary);reports.append({'model':ident,'department':'party','dedicated_female_UV':True,'flat_source_party_red_preserved':True,'geometry_normals_weights_topology_unchanged':True,'overlapping_legacy_atlas_no_longer_used':True,'continuous_angular_seam_unwrap':True,'secondary_three_pose_UV_shear_fit':delta.tolist()})
(P/'PARTY_UNIQUE_UV.json').write_text(json.dumps(reports,indent=2));print('PARTY_UNIQUE_FEMALE_CHARTS',len(reports),flush=True)
