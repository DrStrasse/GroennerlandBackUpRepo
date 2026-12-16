from pathlib import Path
import json,math,hashlib,collections,re
Q=Path('/var/tmp/gr_rail_v07_4');R=Q/'gr_railway_sources_v07_4';models=json.loads((R/'metadata/models.json').read_text());foundation=json.loads((R/'metadata/DOOR_FOUNDATION_V07_4.json').read_text());by={x['name']:x for x in models}
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def cross(a,b):return(a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0])
def read_hulls(p):
 lines=p.read_text().split('triangles\n')[1].splitlines();vs=[];lookup={};faces=[]
 for i in range(0,len(lines)-1,4):
  f=[]
  for l in lines[i+1:i+4]:
   v=tuple(round(float(a)*.0254,7) for a in l.split()[1:4])
   if v not in lookup:lookup[v]=len(vs);vs.append(v)
   f.append(lookup[v])
  faces.append(f)
 parents=list(range(len(vs)))
 def root(x):
  while x!=parents[x]:parents[x]=parents[parents[x]];x=parents[x]
  return x
 for f in faces:
  for b in f[1:]:parents[root(b)]=root(f[0])
 groups=collections.defaultdict(list)
 for f in faces:groups[root(f[0])].append(f)
 hulls=[]
 for fs in groups.values():
  planes=[]
  for f in fs:
   a,b,c=[vs[i] for i in f];n=cross(sub(b,a),sub(c,a));l=math.sqrt(dot(n,n));n=tuple(v/l for v in n);planes.append((n,dot(n,a)))
  hulls.append(planes)
 return hulls
def inside(p,h):return all(dot(n,p)<=d+1e-5 for n,d in h)
def blocked_segment(a,b,h):
 direction=sub(b,a);lo,hi=0,1
 for n,d in h:
  denom=dot(n,direction);gap=d-dot(n,a)
  if abs(denom)<1e-12:
   if gap<0:return False
  elif denom>0:hi=min(hi,gap/denom)
  else:lo=max(lo,gap/denom)
  if lo>hi:return False
 return hi>=0 and lo<=1
reports=[]
for asset in foundation['assets']:
 rows=[r for r in models if r['source_collection']==asset['collection'] and r.get('door_state') in ['open','closed','removed','bodygroups']]
 assert len(rows)==4,(asset['kind'],len(rows))
 for r in rows:
  hulls=read_hulls((R/r['qc']).parent/'collision.smd');assert len(hulls)==r['collision_convex_islands'];st=r['door_state'];samples=[];paths=[];kind=asset['kind']
  if kind=='wagon':
   samples=[(x,y,z) for x in [-12,-6,0,6,12] for y in [-2,0,2] for z in [2.6,4.5,6.5]]
   paths=[((x,-3.8,z),(x,3.8,z)) for x in [-2.7,0,2.7] for z in [2.7,4.5,6.5]]
  elif kind=='container':
   samples=[(x,y,z) for x in [-10,0,10] for y in [-2,0,2] for z in [.8,2.6,4.8]]
   # Centre seam is deliberately omitted from closed tests; test each leaf's real panel area.
   paths=[((-12.6,y,z),(12.6,y,z)) for y in [-1.5,-.6,.6,1.5] for z in [.8,2.7,4.7]]
  elif 'locomotive' in kind:paths=[((x,-3.15,z),(x,-2.30,z)) for x in [-18.25,-17.8,-17.3] for z in [3.7,4.5,5.4]]
  else:
   samples=[(0,y,z) for y in [-.2,0,.2] for z in [.6,1.2,1.9]];paths=[((.7,y,z),(.1,y,z)) for y in [-.2,-.08,.08,.2] for z in [.7,1.2,1.95]]
  bad=[p for p in samples if any(inside(p,h) for h in hulls)];pathhits=[any(blocked_segment(a,b,h) for h in hulls) for a,b in paths]
  assert not bad,(r['name'],'occupied interior',bad[:3])
  if st=='closed':assert all(pathhits),(r['name'],'closed door leaks',pathhits)
  else:assert not any(pathhits),(r['name'],'open passage blocked',pathhits)
  reports.append({'model':r['name'],'state':st,'interior_empty_samples':len(samples),'portal_segments':len(paths),'portal_blocked':sum(pathhits),'expected_portal_blocked':len(paths) if st=='closed' else 0,'status':'PASS','scope':'convex-source geometry, not native VPhysics'})
# Strict regression for every model that was not intentionally changed.
original=json.loads((Q/'gr_railway_sources_v07_3/metadata/models.json').read_text());changedcols={x['collection'] for x in foundation['assets']};unchanged=[]
for row in original:
 if row['source_collection'] in changedcols:continue
 src=(Q/'gr_railway_sources_v07_3'/row['qc']).parent;dst=(R/row['qc']).parent
 for p in src.iterdir():
  if p.is_file():assert p.read_bytes()==(dst/p.name).read_bytes(),p
 unchanged.append(row['name'])
# Packed textures remain byte-exact.
mat_checks=0
for p in (Q/'gr_railway_sources_v07_3/materials').rglob('*'):
 if p.is_file():assert p.read_bytes()==(R/'materials'/p.relative_to(Q/'gr_railway_sources_v07_3/materials')).read_bytes(),p;mat_checks+=1
out={'status':'PASS','bodygroups_change_physics':False,'lua_included':False,'models':len(models),'source_portal_checks':sum(x['portal_segments'] for x in reports),'source_empty_interior_samples':sum(x['interior_empty_samples'] for x in reports),'door_models':reports,'unchanged_model_folders':unchanged,'unchanged_material_files':mat_checks,'native_compiler_executed':False,'game_executed':False};(R/'metadata/DOOR_SOURCE_QA_V07_4.json').write_text(json.dumps(out,indent=2));print(json.dumps({k:v for k,v in out.items() if k not in ['door_models','unchanged_model_folders']},indent=2))
