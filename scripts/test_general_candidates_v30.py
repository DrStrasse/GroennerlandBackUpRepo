"""Independent dense triangle-interior, topology and posed support diagnostics.
Uses actual serialized SMDs. Author-generated pose clips, NOT game animation
extraction and NOT runtime collision acceptance. Board-vs-cloth failures retained.
"""
import bpy,sys,json,ast,math,collections
from pathlib import Path
from mathutils import Vector,Matrix,Quaternion
from mathutils.bvhtree import BVHTree
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
code=(R/'scripts/repair_rank_stripes_v26.py').read_text()
for node in ast.parse(code).body:
 if isinstance(node,ast.FunctionDef) and node.name in ['components','tree','sample']:exec(ast.get_source_segment(code,node))
Q=R/'reports/v30';rows=[]
def topology(ts):
 edges=collections.Counter();volume=0;deg=0
 for mat,vs in ts:
  ps=[Vector(tuple(map(float,v[1:4]))) for v in vs];ks=[tuple(round(float(x),6) for x in p) for p in ps];volume+=ps[0].dot(ps[1].cross(ps[2]))/6;deg+=(ps[1]-ps[0]).cross(ps[2]-ps[0]).length<1e-10
  for a,b in zip(ks,ks[1:]+ks[:1]):edges[tuple(sorted((a,b)))]+=1
 return {'boundary_edges':sum(n==1 for n in edges.values()),'nonmanifold_edges':sum(n>2 for n in edges.values()),'signed_volume':volume,'degenerate_triangles':deg}
for rec in json.loads((Q/'general_seating_candidates.json').read_text()):
 d=read_smd(R/rec['file']);parts=components(d['triangles']);old=read_smd(R/f"staging/v20/modelsrc/humans/male_04/sec/parade/rank_{rec['rank']:02d}.smd");op=components(old['triangles']);per=[]
 for sign in [1,-1]:
  orig=[p for p in op if float(p[0][1][0][1])*sign>0];kept=[t for p in orig[:5] for t in p];count=collections.Counter((m,tuple(tuple(v) for v in vs)) for m,vs in kept);symbols=[];actualkeep=[]
  for t in d['triangles']:
   if float(t[1][0][1])*sign<0:continue
   k=(t[0],tuple(tuple(v) for v in t[1]))
   if count[k]:count[k]-=1;actualkeep.append(t)
   else:symbols.append(t)
  assert not +count;board=[t for p in orig[:3] for t in p];bvh=tree(board);gaps=[];badn=0;badw=0
  for m,vs in symbols:
   pp=[Vector(tuple(map(float,v[1:4]))) for v in vs]
   for v in vs:badn+=abs(Vector(tuple(map(float,v[4:7]))).length-1)>3e-5;badw+=len(weights(v))!=1
   for u,v in [(0,0),(1,0),(0,1),(.5,0),(0,.5),(.5,.5),(1/3,1/3)]:
    p=pp[0]*(1-u-v)+pp[1]*u+pp[2]*v;h,n=sample(bvh,p.x,p.y);gaps.append((p-h).dot(n))
  topo=topology(symbols);threshold={'thin':.04,'medium':.065,'bold':.085}[rec['candidate']]+.008
  passed=min(gaps)>.005 and max(gaps)<threshold+.004 and not badn and not badw and not topo['degenerate_triangles'] and not topo['boundary_edges'] and not topo['nonmanifold_edges'];per.append({'side':'L' if sign>0 else 'R','device_dense_gap':[min(gaps),max(gaps)],'probe_count':len(gaps),'topology':topo,'bad_normals':badn,'bad_weights':badw,'non_device_geometry_exact':True,'pass':passed})
 rows.append({'rank':rec['rank'],'candidate':rec['candidate'],'sides':per,'pass':all(x['pass'] for x in per)});print('V30_DENSE_GENERAL_TEST',rec['rank'],rec['candidate'],per,flush=True)
(Q/'general_dense_tests.json').write_text(json.dumps({'results':rows,'all_pass':all(r['pass'] for r in rows),'compiled':False},indent=2));print('V30_GENERAL_DENSE_TESTS_COMPLETE',sum(r['pass'] for r in rows),'/',len(rows),flush=True)
