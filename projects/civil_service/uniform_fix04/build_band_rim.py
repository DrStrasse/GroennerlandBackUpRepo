"""Rebuild female band upper rim as a continuous smooth textile strip.
External rim has a broad level plateau instead of a narrow shoulder spike; inward
rim transitions smoothly down to clear the armpit. Clothing/head sources untouched.
Run with Blender. Output is a separate FIX04 candidate, never writes FIX03.
"""
from pathlib import Path
import sys,os,json,math,shutil,collections,struct
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix04');B=Path('/var/tmp/gr_uniform_fix03/kit');K=R/'kit';R.mkdir(exist_ok=True)
if not K.exists():shutil.copytree(B,K,copy_function=os.link,ignore=shutil.ignore_patterns('__pycache__'))
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));from skinning import world
D=K/'addon/materials/models/gr/uniform_fix04/female_bands';D.mkdir(parents=True,exist_ok=True);(P/'artwork').mkdir(exist_ok=True)
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def frame(d):
 w=world(d);a=w['ValveBiped.Bip01_R_UpperArm'][:3,3];ax=w['ValveBiped.Bip01_R_Forearm'][:3,3]-a;ax/=np.linalg.norm(ax);lat=np.array([-1.,0,0]);lat-=ax*(lat@ax);lat/=np.linalg.norm(lat);front=np.cross(ax,lat)
 if front[1]>0:front=-front
 return a,ax,lat,front
def bary(tr,hit):
 a,b,c=tr;ab=b-a;ac=c-a;den=(ab@ab)*(ac@ac)-(ab@ac)**2;h=hit-a;v=((ac@ac)*(h@ab)-(ab@ac)*(h@ac))/den if abs(den)>1e-12 else 0;w=((ab@ab)*(h@ac)-(ab@ac)*(h@ab))/den if abs(den)>1e-12 else 0;co=np.maximum([1-v-w,v,w],0);return co/co.sum()
def blur(a):return (np.roll(a,1,1)+np.roll(a,-1,1)+np.pad(a,((1,1),(0,0)),mode='edge')[:-2]+np.pad(a,((1,1),(0,0)),mode='edge')[2:])/4
reports=[]
for ident in os.environ.get('MODELS','female_01').split(','):
 upper=read_smd(B/'modelsrc'/ident/'fg/upper_long.smd');a,ax,lat,front=frame(upper);trs=[vs for m,vs in upper['triangles']];tp=np.array([[list(map(float,v[1:4])) for v in tr] for tr in trs]);bvh=BVHTree.FromPolygons(tp.reshape(-1,3).tolist(),[tuple(range(i,i+3)) for i in range(0,len(tp)*3,3)],all_triangles=True)
 nphi=128;nt=40;phis=np.linspace(-math.pi,math.pi,nphi,endpoint=False);gridt=np.linspace(1.8,9.8,60);obs=np.full((len(gridt),nphi),np.nan)
 for i,t in enumerate(gridt):
  for j,phi in enumerate(phis):
   dr=lat*math.cos(phi)+front*math.sin(phi);hit,no,ix,dist=bvh.ray_cast(Vector(a+ax*t),Vector(dr),4.)
   if hit is not None and .4<dist<3.7:obs[i,j]=dist
 valid=np.isfinite(obs);field=np.where(valid,obs,1.5)
 for _ in range(160):field=np.where(valid,obs,blur(field))
 for _ in range(3):field=.8*field+.2*blur(field)
 def radius(t,j):
  q=np.clip((t-gridt[0])/(gridt[-1]-gridt[0])*(len(gridt)-1),0,len(gridt)-1-1e-8);i=int(q);f=q-i;return (1-f)*field[i,j]+f*field[i+1,j]
 for dep in os.environ.get('DEPTS','fg,party').split(','):
  filename='band2.smd' if dep=='party' else 'armband.smd';old=read_smd(B/'modelsrc'/ident/dep/filename);name='band_f_'+dep;tlo,thi=(5.,9.677) if dep=='party' else (2.,8.70)
  # Constant-height outer sector; C1-smooth transition at the two sides. The
  # former isolated axial peak is removed, NOT converted into another sharp cusp.
  turn=np.clip((np.abs(phis)-math.radians(65))/math.radians(75),0,1);smooth=turn*turn*(3-2*turn);top=5.+.8*smooth if dep=='party' else 2.+3.8*smooth;bottom=np.full(nphi,thi)
  vertices=[];uvs=[];skins=[]
  for layer in range(2):
   for i in range(nt+1):
    s=i/nt
    for j,phi in enumerate(phis):
     t=(1-s)*top[j]+s*bottom[j];dr=lat*math.cos(phi)+front*math.sin(phi);rr=radius(t,j);surface,_,_,direct=bvh.ray_cast(Vector(a+ax*t),Vector(dr),4.)
     if surface is not None and .4<direct<3.7:rr=direct
     p=a+ax*t+dr*(rr+(.075 if layer==0 else .04));hit,no,ix,dist=bvh.find_nearest(Vector(p));co=bary(tp[ix],np.array(hit));skin=collections.defaultdict(float)
     for c,tv in zip(co,trs[ix]):
      for bid,w in weights(tv):skin[bid]+=c*w
     skin=sorted(skin.items(),key=lambda x:-x[1])[:3];total=sum(w for bid,w in skin);skins.append([(bid,w/total) for bid,w in skin]);vertices.append(p);uvs.append([j/nphi,(thi-t)/(thi-tlo) if layer==0 else .015])
  verts=np.array(vertices);UV=np.array(uvs);faces=[];kinds=[];N=(nt+1)*nphi
  def idx(l,i,j):return l*N+i*nphi+j%nphi
  for l in range(2):
   for i in range(nt):
    for j in range(nphi):
     v0,v1,v2,v3=idx(l,i,j),idx(l,i,j+1),idx(l,i+1,j+1),idx(l,i+1,j)
     faces += [(v0,v1,v2),(v0,v2,v3)] if l==0 else [(v0,v2,v1),(v0,v3,v2)];kinds += ['outer' if l==0 else 'inner']*2
  for end in [0,nt]:
   for j in range(nphi):
    v0,v1,v2,v3=idx(0,end,j),idx(0,end,j+1),idx(1,end,j+1),idx(1,end,j)
    faces += [(v0,v2,v1),(v0,v3,v2)] if end==0 else [(v0,v1,v2),(v0,v2,v3)];kinds += ['hem']*2
  # Orient outer faces away from the arm axis; keep closed-manifold consistency.
  tri=verts[np.array(faces)];norm=np.cross(tri[:,1]-tri[:,0],tri[:,2]-tri[:,0]);cent=tri.mean(1)-a;radial=cent-np.outer(cent@ax,ax)
  if np.mean(np.sum(norm[:nt*nphi*2]*radial[:nt*nphi*2],axis=1))<0:faces=[(x,z,y) for x,y,z in faces];norm=-norm
  normals=np.zeros_like(verts)
  for f,n in zip(faces,norm):
   for q in f:normals[q]+=n
  normals/=np.maximum(np.linalg.norm(normals,axis=1)[:,None],1e-15);lines=header(old)+['triangles']
  for f,kind in zip(faces,kinds):
   lines.append(name);uv=UV[list(f)].copy()
   if np.ptp(uv[:,0])>.5:uv[:,0]=np.where(uv[:,0]<.5,uv[:,0]+1,uv[:,0])
   if kind!='outer':uv[:,1]=.015
   for q,vuv in zip(f,uv):
    skin=skins[q];lines.append(str(skin[0][0])+' '+' '.join(f'{x:.7f}' for x in (*verts[q],*normals[q],*vuv))+' '+str(len(skin))+' '+' '.join(f'{bid} {w:.8f}' for bid,w in skin))
  put(K/'modelsrc'/ident/dep/filename,'\n'.join(lines+['end'])+'\n');qc=next((K/'modelsrc'/ident/dep).glob('*.qc'));text=qc.read_text();cd='$cdmaterials "models/gr/uniform_fix04/female_bands/"'
  if cd not in text:put(qc,text+'\n'+cd+'\n')
  edges=collections.Counter(tuple(sorted(e)) for f in faces for e in [(f[0],f[1]),(f[1],f[2]),(f[2],f[0])]);areas=np.linalg.norm(norm,axis=1);assert all(v==2 for v in edges.values()) and areas.min()>1e-10
  report={'model':ident,'department':dep,'vertices':len(verts),'triangles':len(faces),'boundary_edges':sum(v==1 for v in edges.values()),'nonmanifold_edges':sum(v>2 for v in edges.values()),'near_zero_triangles':int(sum(areas<1e-10)),'external_upper_rim_axial_height_su':float(top[nphi//2]),'armpit_upper_rim_axial_height_su':float(top[0]),'external_plateau_half_angle_degrees':65,'shell_thickness_su':.035,'texture_axial_range_su':[tlo,thi],'upper_edge_is_shape_correction_requested_by_user':True,'ray_grid_valid_fraction':float(valid.mean()),'status':'RIM_GEOMETRY_TRIAL_PENDING_POSE_RENDER'};reports.append(report);print('FEMALE_RIM_BUILD',report,flush=True)
(P/'RIM_BUILD.json').write_text(json.dumps(reports,indent=2))
