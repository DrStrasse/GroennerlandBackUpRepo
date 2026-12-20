"""New isolated dual-role fitting. Published/candidate assets and accepted belts untouched.
Start with unexpanded FIX04 source; compact excessive REAR crown, preserve front brim
construction, and fit ONLY the lower opening to native head. No whole-hat skull hull warp.
"""
from pathlib import Path
import sys,os,json,copy,math,hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
import bmesh
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'head_dual_v2'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
# Explicit owner choices. Each is reviewed separately, not one parameter set for all women.
PROFILES={
'female_01':(.93,-.35,.15,.62,0),
'female_02':(.95,-.45,.18,.64,0),
'female_03':(.92,-.45,-.05,.62,0),
'female_04':(.95,-.30,.25,.62,0),
'female_06':(.94,-.35,.20,.60,3),
'female_07':(.99,-.40,.20,.60,1),
'female_fang':(.84,-.35,-.20,.65,0),
'female_hawke':(.90,-.35,-.25,.63,0),
'female_rochelle':(.94,0.,.25,.60,10),
'female_wraith':(.87,-.40,-.35,.65,0),
'female_zoey':(.95,.20,.25,.65,5)}
OPENING={'female_01':(1.055,1.01),'female_02':(1.04,1.01),'female_03':(1.055,1.01),'female_04':(1.065,1.01),'female_06':(1.10,1.025),'female_07':(1.17,1.04),'female_fang':(1.04,1.015),'female_hawke':(1.015,1.00),'female_rochelle':(1.075,1.01),'female_wraith':(1.01,1.00),'female_zoey':(1.085,1.015)}
HATS=['hat_peaked','hat_cap','hat_beret'];rows=[]
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def hull(d):
 pts={tuple(map(float,v[1:4])) for mat,tr in d['triangles'] for v in tr if not any(s in mat for s in ['eyeball','mouth','eyelash']) and float(v[3])>65.4 and float(v[2])<4.8}
 bm=bmesh.new()
 for p in pts:bm.verts.new(p)
 bmesh.ops.convex_hull(bm,input=list(bm.verts));bm.verts.ensure_lookup_table();bm.verts.index_update();vs=[tuple(v.co) for v in bm.verts];fs=[tuple(v.index for v in f.verts) for f in bm.faces];tree=BVHTree.FromPolygons(vs,fs);bm.free();return tree

def map_base(p,profile,hat,external):
 scale,dy,dz,rear,tilt=profile;q=p.copy();center=np.array([0.,-.45,66.9]);q=center+(q-center)*scale
 if hat=='hat_peaked':
  # Shorten the obsolete long rear projection, NOT the forward visor or insignia.
  back=np.maximum(q[:,1]+.1,0);q[:,1]-=(1-rear)*back*smooth(back/1.0)
 if hat=='hat_cap':
  # Keep native crown proportions; shorten only the excessive bill extension beyond its attachment.
  f=np.maximum(-4.8-q[:,1],0);q[:,1]+=.35*f*smooth(f/.8)
 # Coherent band-only affine taper: preserves radial ordering/layer thickness.
 # No per-vertex radial clamping to a hull (that would collapse inner/outer layers).
 bx,by=OPENING[ident];band=1-smooth((q[:,2]-67.45)/1.1)
 q[:,0]*=1+(bx-1)*band;q[:,1]=-.45+(q[:,1]+.45)*(1+(by-1)*band)
 q[:,1]+=dy;q[:,2]+=dz
 a=math.radians(tilt if hat!='hat_beret' else max(0,tilt-1));c=math.cos(a);s=math.sin(a);yy=q[:,1]+4.4;zz=q[:,2]-66.8;q[:,1]=-4.4+c*yy-s*zz;q[:,2]=66.8+s*yy+c*zz
 if external:
  # Only the seating band gets modest hair allowance, never the upper crown/visor.
  band=(1-smooth((q[:,2]-68.0)/.65))*smooth((q[:,2]-65.5)/.7)
  v=q[:,:2]-np.array([0.,-.45+dy]);rad=np.linalg.norm(v,axis=1);q[:,:2]+=v/np.maximum(rad[:,None],1e-9)*(.14*band)[:,None]
 return q

def normal_map(p,n,profile,hat,external):
 e=.0001;jac=np.stack([(map_base(p+np.eye(3)[i]*e,profile,hat,external)-map_base(p-np.eye(3)[i]*e,profile,hat,external))/(2*e) for i in range(3)],axis=2)
 out=np.linalg.solve(jac.transpose(0,2,1),n[...,None])[...,0];out/=np.maximum(np.linalg.norm(out,axis=1)[:,None],1e-12);return out

def remake_normals(d,orig):
 # Preserve native hard/smooth groups after local seating correction.
 vv=[v for _,tr in d['triangles'] for v in tr];ov=[v for _,tr in orig['triangles'] for v in tr];p=np.array([list(map(float,v[1:4])) for v in vv]);op=np.array([list(map(float,v[1:4])) for v in ov]);on=np.array([list(map(float,v[4:7])) for v in ov]);t=p.reshape(-1,3,3);ot=op.reshape(-1,3,3);nf=np.repeat(np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0]),3,axis=0);of=np.repeat(np.cross(ot[:,1]-ot[:,0],ot[:,2]-ot[:,0]),3,axis=0);sign=np.sign(np.einsum('ij,ij->i',of,on));sign[sign==0]=1;nf*=sign[:,None];_,inv=np.unique(np.round(np.column_stack([op,on]),5),axis=0,return_inverse=True);acc=np.zeros((inv.max()+1,3));np.add.at(acc,inv,nf);ns=acc[inv];bad=np.linalg.norm(ns,axis=1)<1e-10;ns[bad]=np.array([list(map(float,v[4:7])) for v in vv])[bad];ns/=np.maximum(np.linalg.norm(ns,axis=1)[:,None],1e-12)
 for i,v in enumerate(vv):v[4:7]=[f'{x:.7f}' for x in ns[i]]

mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department'] in ['fg','party']]
for m in mods:
 ident=m['model'];dep=m['department']
 if os.environ.get('MODELS') and ident not in os.environ['MODELS'].split(','):continue
 folder=(B/m['qc']).parent;dst=O/'modelsrc'/ident/dep;dst.mkdir(parents=True,exist_ok=True);head=read_smd(folder/'../common/head.smd');tree=hull(head);profile=PROFILES[ident];hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None);external_source=hg['states'][0]['file'] if hg else None;integrated=external_source is None
 for hi,hat in enumerate(HATS,1):
  source=read_smd(folder/(hat+'.smd'));vv=[v for _,tr in source['triangles'] for v in tr];pos=np.array([list(map(float,v[1:4])) for v in vv]);no=np.array([list(map(float,v[4:7])) for v in vv]);headbone=next(i for i,(n,par) in head['nodes'].items() if n=='ValveBiped.Bip01_Head1')
  for mode in ['base','hair']:
   ext=mode=='hair' and not integrated;q=map_base(pos,profile,hat,ext);norm=normal_map(pos,no,profile,hat,ext);u,inv=np.unique(np.round(q,7),axis=0,return_inverse=True);adjust=u.copy();extra=[];unresolved=[]
   # Only opening/band points: localized monotonic lift in radial direction; no crown hull expansion.
   center=np.array([0.,-.65+profile[1],66.9+profile[2]])
   for j,p in enumerate(u):
    band=float(1-smooth((p[2]-(68.0+profile[2]))/.55))
    if band<1e-5:continue
    ray=p-center;length=np.linalg.norm(ray)
    if length<1e-8:continue
    h,n,ix,dist=tree.ray_cast(Vector(center),Vector(ray/length),15)
    if h is None:continue
    need=max(0.,dist+.09-length);amount=0. # Diagnostics only: never reintroduce the rejected hull-envelope warp.
    if need>.40:unresolved.append({'point':p.tolist(),'required_su':need,'diagnostic_only_not_clamped':True})
   q=adjust[inv];d=copy.deepcopy(source)
   for j,v in enumerate(v for _,tr in d['triangles'] for v in tr):v[0]=str(headbone);v[1:7]=[f'{x:.7f}' for x in (*q[j],*norm[j])];v[9:]=['1',str(headbone),'1.00000000']
   remake_normals(d,source);filename=hat+('_hair' if mode=='hair' else '')+'.smd';write_smd(dst/filename,d)
   rr={'model':ident,'department':dep,'hat':hat,'role':mode,'filename':filename,'source':'baseline_FIX04/'+str((folder/(hat+'.smd')).relative_to(B)),'profile':list(profile),'opening_affine_xy':list(OPENING[ident]),'native_integrated_hair':integrated,'external_hair_source':external_source,'distinct_hair_allowance_applied':ext,'local_opening_max_shift_su':max(extra,default=0.),'large_opening_conflicts_for_individual_review':len(unresolved),'conflict_examples':unresolved[:6],'source_bounds_su':[pos.min(0).tolist(),pos.max(0).tolist()],'new_bounds_su':[q.min(0).tolist(),q.max(0).tolist()],'UV_materials_triangle_order_preserved':True,'all_weights_native_Head1_1':True,'acceptance':'ISOLATED_REVIEW_NOT_INSTALLED'};rows.append(rr);print('DUAL_HAT',ident,dep,filename,'opening conflicts',len(unresolved),flush=True)
  # Fit a separate NON-destructive external hairstyle against the hair-copy seating envelope.
  if external_source:
   hair=read_smd(folder/external_source);original_hair=copy.deepcopy(hair);target=read_smd(dst/(hat+'_hair.smd'));tv=[tuple(map(float,v[1:4])) for mat,tr in target['triangles'] for v in tr];bt=BVHTree.FromPolygons(tv,[tuple(range(i,i+3)) for i in range(0,len(tv),3)],all_triangles=True);hc=np.array([0.,-.65+profile[1],68.+profile[2]]);cache={}
   for _,tr in hair['triangles']:
    for v in tr:
     key=tuple(v[1:4]);p=np.array(list(map(float,key)))
     if key not in cache:
      q=p.copy();start=66.3+profile[2];blend=float(smooth((p[2]-start)/.65));ray=p-hc;le=np.linalg.norm(ray)
      if blend>0 and le>1e-6:
       hit,nn,ix,dist=bt.ray_cast(Vector(hc),Vector(ray/le),20)
       if hit is not None and le>dist-.16:q=p+(hc+ray/le*max(.1,dist-.16)-p)*blend
       roof,_,_,_=bt.ray_cast(Vector((q[0],q[1],80)),Vector((0,0,-1)),20)
       if roof is not None and q[2]>roof.z-.16:q[2]+=(roof.z-.16-q[2])*blend
      cache[key]=q
     v[1:4]=[f'{x:.7f}' for x in cache[key]]
   remake_normals(hair,original_hair);write_smd(dst/f'fix05_hair_hat{hi}.smd',hair)
 (P/'HEADWEAR_DUAL_FIT_V2.json').write_text(json.dumps(rows,indent=2))
print('DUAL_HATS_BUILT',len(rows),'NO_CANDIDATE_OR_BELT_WRITES',flush=True)
