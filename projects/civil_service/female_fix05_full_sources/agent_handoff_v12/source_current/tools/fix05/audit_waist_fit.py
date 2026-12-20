"""Source-side diagnostic, not a substitute for StudioMDL/GMod acceptance."""
from pathlib import Path
import sys,json,hashlib,math,os
import numpy as np
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';F=R/os.environ.get('BELT_ROOT','belt_fitted')
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));from skinning import world

def arrays(d,pose):
 vv=[v for _,tr in d['triangles'] for v in tr];pp=np.array([list(map(float,v[1:4])) for v in vv]);sp=next(i for i,(n,p) in d['nodes'].items() if n=='ValveBiped.Bip01_Spine');sub=set()
 for i in d['nodes']:
  j=i
  while j>=0 and j!=sp:j=d['nodes'][j][1]
  if j==sp:sub.add(i)
 ww=np.array([sum(w for i,w in weights(v) if i in sub) for v in vv])[:,None];pivot=world(d)['ValveBiped.Bip01_Spine'][:3,3]
 angle,axis={'rest':(0,'X'),'forward25':(25,'X'),'back15':(-15,'X'),'side20':(20,'Y'),'twist25':(25,'Z')}[pose];rot=np.array(Matrix.Rotation(math.radians(angle),3,axis));return pp+((pp-pivot)@rot.T+pivot-pp)*ww

def tree(pts):return BVHTree.FromPolygons(pts.tolist(),[tuple(range(i,i+3)) for i in range(0,len(pts),3)],all_triangles=True)
def surftree(d,pose):
 rest=arrays(d,'rest').reshape(-1,3,3);posed=arrays(d,pose).reshape(-1,3,3);mask=(rest[:,:,2].max(1)<49)&(rest[:,:,2].min(1)>35)&(np.abs(rest[:,:,0]).max(1)<10)
 return tree(posed[mask].reshape(-1,3))
def radial_gap(ut,p):
 c=np.array([0.,-.2,p[2]]);v=p-c;rr=np.linalg.norm(v);direction=v/rr;origin=c.copy();last=None;travel=0.
 for _ in range(20):
  h,n,i,dist=ut.ray_cast(Vector(origin),Vector(direction),20-travel)
  if h is None:break
  last=travel+dist;travel=last+.0001;origin=c+direction*travel
  if travel>=20:break
 if last is None:raise ValueError(('no waist radial hit',p.tolist()))
 return float(rr-last)

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def attrs(d):return [(m,[v[7:9] for v in tr]) for m,tr in d['triangles']]
models=json.loads((B/'MODELS.json').read_text());rows=[]
for m in models:
 if m['department'] not in ['fg','party']:continue
 ident=m['model'];dep=m['department'];folder=(B/m['qc']).parent;u=read_smd(folder/'upper_long.smd');a=read_smd(folder/'belt.smd');b=read_smd(F/'modelsrc'/ident/dep/'belt.smd');assert attrs(a)==attrs(b)[:len(attrs(a))],(ident,'UV/weights changed');assert a['nodes']==b['nodes'] and a['frames']==b['frames'];pp=arrays(u,'rest').reshape(-1,3,3);mask=(pp[:,:,2].max(1)<46.5)&(pp[:,:,2].min(1)>38.0)&(np.abs(pp[:,:,0]).max(1)<10)
 poses={}
 for pose in ['rest','forward25','back15','side20','twist25']:
  ut=surftree(u,pose);stats={}
  for stage,d in [('before',a),('after',b)]:
   bp=np.unique(np.round(arrays(d,pose),6),axis=0);g=[]
   for p in bp:
    g.append(radial_gap(ut,p))
   stats[stage]={'signed_outermost_radial_gap_min_su':min(g),'signed_outermost_radial_gap_percentiles_su':np.percentile(g,[1,5,50,95,99]).tolist(),'vertices_below_minus_001':sum(x<-.01 for x in g),'vertices':len(g)}
  poses[pose]=stats
 deps=[]
 for dm in models:
  if dm['model']!=ident or (dm['department']=='party')!=(dep=='party'):continue
  df=(B/dm['qc']).parent;du=read_smd(df/'upper_long.smd');db=read_smd(df/'belt.smd');geom=lambda d:[[v[1:4]+v[9:] for v in tr] for _,tr in d['triangles']]
  assert geom(du)==geom(u),(ident,dm['department'],'tunic differs');assert geom(db)==geom(a),(ident,dm['department'],'belt differs');deps.append(dm['department'])
 holsters={n:sha(folder/'../common'/n) for n in ['holster_A.smd','holster_B.smd','holster_C.smd']}
 row={'model':ident,'department':dep,'geometry_weight_equivalent_departments':deps,'original_triangle_UV_materials_preserved':True,'original_triangles':len(a['triangles']),'fitted_triangles':len(b['triangles']),'weights_unchanged':all(v[0]==w[0] and v[9:]==w[9:] for (_,t),(_,tt) in zip(a['triangles'],b['triangles']) for v,w in zip(t,tt)),'owner_holsters_read_only_sha256':holsters,'poses':poses,'native_acceptance':False};rows.append(row);print('WAIST_AUDIT',ident,dep,json.dumps({p:v['after']['vertices_below_minus_001'] for p,v in poses.items()}),flush=True)
(P/(os.environ.get('BELT_ROOT','belt_fitted').upper()+'_GEOMETRY_POSE_AUDIT.json')).write_text(json.dumps(rows,indent=2))
