"""Additive candidate from immutable V30. Fit actual upper leather to trouser
cross-sections, keeping footwear below transition, cloth, UVs and skinning exact.
Not a Source/game test. Does not mutate published files or design masters.
"""
from pathlib import Path
import sys,json,hashlib,os,math,copy
import numpy as np
from scipy.interpolate import RegularGridInterpolator
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smdkit_v16 import read_smd,write_smd,weights
S=R/'compile/v30_rc1';O=R/'staging/v31_cuffs';O.mkdir(parents=True,exist_ok=True);Q=R/'reports/v31'
def leather(v):return (int(float(v[7])*16),int(float(v[8])*16))==(7,3)
def section(tris,z,sign):
 edges=[]
 for m,vs in tris:
  if leather(vs[0]):continue
  p=np.array([list(map(float,v[1:4])) for v in vs])
  if p[:,0].mean()*sign<=0 or p[:,2].min()>z or p[:,2].max()<z:continue
  hits=[]
  for a,b in [(p[0],p[1]),(p[1],p[2]),(p[2],p[0])]:
   if (a[2]<=z<b[2]) or (b[2]<=z<a[2]):hits.append((a+(b-a)*((z-a[2])/(b[2]-a[2])))[:2])
  if len(hits)==2:edges.append(hits)
 assert len(edges)>3,(z,sign,len(edges));return np.array(edges)
def radial(edges,c,angles):
 out=[]
 for a in angles:
  d=np.array([math.cos(a),math.sin(a)]);hits=[]
  for e in edges:
   v=e[1]-e[0];mat=np.column_stack([d,-v]);det=np.linalg.det(mat)
   if abs(det)<1e-12:continue
   t,u=np.linalg.solve(mat,e[0]-c)
   if t>=0 and -.00001<=u<=1.00001:hits.append(t)
  assert hits,(c,a);out.append(max(hits))
 return np.array(out)
rows=[];cache={}
for path in sorted((S/'modelsrc/humans').glob('*/**/service/lower_*boots_*.smd')):
 sha=hashlib.sha256(path.read_bytes()).hexdigest();rel=path.relative_to(S)
 if sha in cache:
  prior=cache[sha];out=O/rel;out.parent.mkdir(parents=True,exist_ok=True)
  if not out.exists():os.link(O/prior['candidate'],out)
  rows.append(dict(prior,file=str(rel),candidate=str(rel)));continue
 d=read_smd(path);orig=copy.deepcopy(d);pts=np.array([list(map(float,v[1:4])) for m,vs in d['triangles'] for v in vs if leather(v)]);cloth=np.array([list(map(float,v[1:4])) for m,vs in d['triangles'] for v in vs if not leather(v)]);top=pts[:,2].max();wallz=top-.395;bottom=wallz-3.0;configs={}
 angles=np.linspace(-math.pi,math.pi,129);zs=np.linspace(bottom,top+.01,65)
 for sign in [-1,1]:
  ring=np.unique(pts[(pts[:,0]*sign>0)&(abs(pts[:,2]-wallz)<2e-5)],axis=0);assert len(ring) in [16,32],(path,len(ring),wallz);c=ring[:,:2].mean(axis=0);aa=np.arctan2(ring[:,1]-c[1],ring[:,0]-c[0]);ix=np.argsort(aa);rp=ring[ix,:2];edges=np.stack([rp,np.roll(rp,-1,axis=0)],axis=1);oldr=radial(edges,c,angles);clothmin=cloth[cloth[:,0]*sign>0,2].min();table=[]
  for z in zs:table.append(radial(section(d['triangles'],max(z,clothmin+.001),sign),c,angles)+.060-oldr)
  configs[sign]=(c,RegularGridInterpolator((zs,angles),np.array(table),bounds_error=True))
 def deform(p):
  if p[2]<=bottom:return p.copy()
  c,interp=configs[1 if p[0]>0 else -1];r=p[:2]-c;length=np.linalg.norm(r);a=math.atan2(r[1],r[0]);t=min(1,max(0,(p[2]-bottom)/(wallz-bottom)));f=t*t*(3-2*t);delta=float(interp([[min(top+.009,p[2]),a]])[0]);q=p.copy();q[:2]+=r/length*(f*delta);return q
 changes=0;mindet=1.;memo={}
 for m,vs in d['triangles']:
  for v in vs:
   if not leather(v) or float(v[3])<=bottom:continue
   p=np.array(list(map(float,v[1:4])));n=np.array(list(map(float,v[4:7])));key=tuple(v[1:7])
   if key not in memo:
    q=deform(p);eps=1e-4;J=np.column_stack([(deform(p+np.eye(3)[k]*eps)-deform(p-np.eye(3)[k]*eps))/(2*eps) for k in range(3)]);det=np.linalg.det(J);assert det>.25,(path,p,det);nn=np.linalg.solve(J.T,n);nn/=np.linalg.norm(nn);memo[key]=([f'{x:.9f}' for x in [*q,*nn]],det)
   vals,det=memo[key];v[1:7]=vals;mindet=min(mindet,det);changes+=1
 out=O/rel;out.parent.mkdir(parents=True,exist_ok=True);assert not out.exists();write_smd(out,d)
 rec={'file':str(rel),'candidate':str(rel),'base_sha256':sha,'candidate_sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'top_z':float(top),'full_fit_from_z':float(wallz),'transition_from_z':float(bottom),'target_main_wall_clearance_source_units':.060,'changed_vertex_records':changes,'minimum_sampled_jacobian_determinant':mindet,'cloth_uv_weights_bones_preserved':True,'pass':True};rows.append(rec);cache[sha]=rec;print('V31_CUFF_CANDIDATE',rel,'changed',changes,'jacobian',mindet,flush=True)
(Q/'cuff_candidates.json').write_text(json.dumps({'results':rows,'unique_payloads':len(cache),'total_variants':len(rows),'installed':False,'compiled':False,'runtime_accepted':False},indent=2));print('V31_CUFF_CANDIDATES_COMPLETE',len(rows),'unique',len(cache),flush=True)
