"""Fit the editable belt to the actual female tunic; owner holsters are read-only."""
from pathlib import Path
import sys,json,copy,hashlib,math,os
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path('/var/tmp/gr_female_fix05');P=Path(__file__).resolve().parent;B=R/'baseline_FIX04';O=R/'belt_fitted';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd

def bvh(d):
 p=[];f=[]
 for m,tr in d['triangles']:f.append(tuple(range(len(p),len(p)+3)));p += [tuple(map(float,v[1:4])) for v in tr]
 return BVHTree.FromPolygons(p,f,all_triangles=True)

def normals(d,original):
 acc={};keys=[];vs=[];ns=[]
 for (_,tr),(_,ot) in zip(d['triangles'],original['triangles']):
  p=np.array([list(map(float,v[1:4])) for v in tr]);op=np.array([list(map(float,v[1:4])) for v in ot]);n=np.cross(p[1]-p[0],p[2]-p[0]);on=np.cross(op[1]-op[0],op[2]-op[0])
  for v,ov in zip(tr,ot):
   key=tuple(round(float(x),5) for x in ov[1:7]);sign=1 if np.dot(on,np.array(list(map(float,ov[4:7]))))>=0 else -1;nn=n*sign;acc[key]=acc.get(key,np.zeros(3))+nn;keys.append(key);vs.append(v);ns.append(nn)
 for key,v,n in zip(keys,vs,ns):
  nn=acc[key].copy()
  if np.linalg.norm(nn)<1e-12:nn=np.array(list(map(float,v[4:7])))
  nn/=max(np.linalg.norm(nn),1e-12)
  if np.dot(nn,n)<0 and np.linalg.norm(n)>1e-12:nn=n/np.linalg.norm(n)
  v[4:7]=[f'{x:.8f}' for x in nn]

mods=[m for m in json.loads((B/'MODELS.json').read_text()) if m['department'] in os.environ.get('DEPTS','fg,party').split(',')];rows=[]
for m in mods:
 ident=m['model'];dep=m['department'];folder=(B/m['qc']).parent;upper=read_smd(folder/'upper_long.smd');src=read_smd(folder/'belt.smd');d=copy.deepcopy(src);ut=bvh(upper);bt=bvh(src);cache={};gaps=[];misses=0
 for mat,tr in d['triangles']:
  for v in tr:
   key=tuple(v[1:4]);p=np.array(list(map(float,key)))
   if key not in cache:
    xy=p[:2]-np.array([0.,-.2]);rr=np.linalg.norm(xy);dir=np.array([xy[0]/rr,xy[1]/rr,0.]);z=float(np.clip(p[2],41.65,43.90));origin=np.array([0.,-.2,z]);hit,_,_,dist=bt.ray_cast(Vector(origin),Vector(dir),20)
    if hit is None:
     # Buckle tips outside the strap height: use the band's middle section.
     origin[2]=42.65;hit,_,_,dist=bt.ray_cast(Vector(origin),Vector(dir),20)
    assert hit is not None,(ident,key,'no original belt surface')
    body_origin=np.array([0.,-.2,p[2]]);uh,_,_,ud=ut.ray_cast(Vector(body_origin),Vector(dir),20);assert uh is not None,(ident,key,'no tunic surface')
    # Preserve FULL radial relief/thickness, fasteners and buckle depth.
    offset=rr-float(dist);offset=offset if offset>=0 else .03*math.tanh(offset/.03);newr=float(ud)+.075+offset;q=p.copy();q[:2]=np.array([0.,-.2])+dir[:2]*newr
    gaps.append(float(dist)-float(ud));cache[key]=q
   v[1:4]=[f'{x:.7f}' for x in cache[key]]
 normals(d,src);dest=O/'modelsrc'/ident/dep/'belt.smd';dest.parent.mkdir(parents=True,exist_ok=True);write_smd(dest,d)
 holsters={f:hashlib.sha256((folder/'../common'/f).read_bytes()).hexdigest() for f in ['holster_A.smd','holster_B.smd','holster_C.smd']}
 rows.append({'model':ident,'department':dep,'file':str(dest.relative_to(O)),'old_gap_range_su':[min(gaps),max(gaps)],'strap_target_standoff_su':.075,'geometry_triangles':len(d['triangles']),'UV_original':True,'weights_original':True,'owner_holsters_read_only_SHA256':holsters,'status':'FITTED_REQUIRES_ALL_HOLSTER_VARIANTS_AND_POSE_CHECKS'});print('BELT_FITTED',ident,dep,rows[-1]['old_gap_range_su'],flush=True)
report=P/'BELT_FIT.json'
existing=json.loads(report.read_text()) if report.exists() else []
keys={(r['model'],r['department']) for r in rows}
rows=[dict(r,department=r.get('department','fg')) for r in existing if (r['model'],r.get('department','fg')) not in keys]+rows
report.write_text(json.dumps(rows,indent=2))
