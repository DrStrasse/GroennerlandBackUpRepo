"""Optimize new cuff influences against deforming garment material points over
37 authored poses. Fixed bind positions/UV/topology. Enumerate convex weight
simplex faces (<=3 bones), never negative weights or arbitrary new bone names.
Original V32 first candidate retained; published inputs untouched.
"""
import bpy,sys,json,ast,textwrap,collections,hashlib,os,math,itertools
import numpy as np
from pathlib import Path
from mathutils import Vector,Matrix,Euler,Quaternion
from mathutils.bvhtree import BVHTree
from mathutils.geometry import barycentric_transform
R=Path('/home/user');S=R/'compile/v30_rc1';Q=R/'reports/v32';I=R/'staging/v32_cuffs';O=R/'staging/v32_cuffs_weightfit';O.mkdir(parents=True,exist_ok=True);sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd,weights
source=(R/'scripts/test_render_v31.py').read_text();tree=ast.parse(source)
for name in ['mats','posed']:
 node=next(n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name==name);exec(compile(ast.Module(body=[node],type_ignores=[]),'motion_helpers','exec'))
pose_code=textwrap.dedent(source[source.index(' rest,ls=mats(b)'):source.index(' for label,frame,ts in poses:')])
def leather(v):return int(float(v[7])*16)==7
records=json.loads((Q/'cuff_rebuild.json').read_text());rows=[];cache={};fits=[]
for rec in records['results']:
 rel=rec['file'];dest=O/rel;dest.parent.mkdir(parents=True,exist_ok=True)
 if rec['sha256'] in cache:
  prior=cache[rec['sha256']];os.link(O/prior['file'],dest);rows.append(dict(prior,file=rel));continue
 b=read_smd(I/rel);exec(pose_code);Ts=[ts for lab,fr,ts in poses];trees={};cloth={}
 for sign in [-1,1]:
  cc=[vs for m,vs in b['triangles'] if not leather(vs[0]) and sum(float(v[1]) for v in vs)*sign>0];ps=[];fs=[]
  for vs in cc:
   j=len(ps);ps.extend(Vector(tuple(map(float,v[1:4]))) for v in vs);fs.append((j,j+1,j+2))
  trees[sign]=BVHTree.FromPolygons(ps,fs,all_triangles=True);cloth[sign]=cc
 memo={};errs_before=[];errs_after=[];changed=0;original_normals={}
 for m,vs in b['triangles'][:rec['preserved_triangles']]:
  if leather(vs[0]):
   for v in vs:
    if abs(float(v[3])-11)<1e-6:original_normals[tuple(v[1:4])]=v[4:7]
 for m,vs in b['triangles'][rec['preserved_triangles']:]:
  for v in vs:
   if abs(float(v[3])-11)<1e-6 and tuple(v[1:4]) in original_normals:v[4:7]=original_normals[tuple(v[1:4])]
   sign=1 if float(v[1])>0 else -1;p=Vector(tuple(map(float,v[1:4])));clomin=17.5 if 'jackboots' in rel else 11.2
   if p.z<clomin+.01:continue
   k=tuple(v[1:4]+v[9:])
   if k not in memo:
    h,no,ii,dist=trees[sign].find_nearest(p);face=cloth[sign][ii];fp=[Vector(tuple(map(float,x[1:4]))) for x in face];bc=barycentric_transform(h,*fp,Vector((1,0,0)),Vector((0,1,0)),Vector((0,0,1)));bc=[max(0,float(x)) for x in bc];bc=[x/sum(bc) for x in bc];rw=collections.defaultdict(float)
    for x,f in zip(face,bc):
     for bb,w in weights(x):rw[bb]+=w*f
    bones=sorted(rw,key=lambda bb:-rw[bb])[:3];refw=np.array([rw[x] for x in bones]);refw/=refw.sum();off=p-h;target=[];A=[]
    for ts in Ts:
     clothp=sum((posed(x,ts)*f for x,f in zip(face,bc)),Vector());offp=sum(((ts[bb].to_3x3()@off)*float(w) for bb,w in zip(bones,refw)),Vector());target.extend(clothp+offp);A.append(np.array([(ts[bb]@Vector((*p,1))).to_3d() for bb in bones]).T)
    A=np.concatenate(A,axis=0);target=np.array(target);best=None
    # Convex least squares including every edge/vertex of the 3-weight simplex.
    for count in range(1,len(bones)+1):
     for subset in itertools.combinations(range(len(bones)),count):
      weights_candidate=np.zeros(len(bones));last=subset[-1]
      if count==1:vals=np.array([1.])
      else:
       M=A[:,subset[:-1]]-A[:,last,None];rhs=target-A[:,last];x=np.linalg.lstsq(M,rhs,rcond=None)[0];vals=np.r_[x,1-x.sum()]
      if min(vals)<-1e-8:continue
      weights_candidate[list(subset)]=np.maximum(0,vals);weights_candidate/=weights_candidate.sum();err=float(np.linalg.norm(A@weights_candidate-target))
      if best is None or err<best[0]:best=(err,weights_candidate)
    oldw=dict(weights(v));ow=np.array([oldw.get(bb,0) for bb in bones]);errs_before.append(float(np.linalg.norm(A@ow-target)));errs_after.append(best[0]);ww=[(bb,float(w)) for bb,w in zip(bones,best[1]) if w>1e-8];total=sum(w for bb,w in ww);ww=[(bb,w/total) for bb,w in ww];memo[k]=[str(len(ww))]+[s for bb,w in ww for s in (str(bb),f'{w:.9f}')]
   v[9:]=memo[k];v[0]=max(zip(v[10::2],map(float,v[11::2])),key=lambda p:p[1])[0];changed+=1
 write_smd(dest,b);new=dict(rec,sha256=hashlib.sha256(dest.read_bytes()).hexdigest(),weight_fit_poses=37,upper_weights_optimized=True);rows.append(new);cache[rec['sha256']]=new;fit={'file':rel,'unique_weight_fits':len(memo),'changed_records':changed,'mean_material_point_error_before':sum(errs_before)/len(errs_before),'mean_material_point_error_after':sum(errs_after)/len(errs_after),'worst_fit_error_after':max(errs_after)};fits.append(fit);print('V32_CORRESPONDENCE_WEIGHT_FIT',fit,flush=True)
(Q/'cuff_weightfit.json').write_text(json.dumps({'results':rows,'unique_payloads':len(cache),'variants':len(rows),'candidate_only':True},indent=2));(Q/'WEIGHT_FIT_METRICS.json').write_text(json.dumps(fits,indent=2));print('V32_WEIGHTFIT_COMPLETE',len(rows),flush=True)
