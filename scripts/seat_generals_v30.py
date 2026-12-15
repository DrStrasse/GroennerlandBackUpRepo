"""Three actual general-device seating candidates on decoded SMD board geometry.
Removes provenance-identified support components, not arbitrary small symbols.
Preserves XY artwork and all non-device triangles/UV/weights/bind exactly.
NEW candidates only, no installation until independent tests/preview review.
"""
import bpy,sys,json,ast,math
from pathlib import Path
from mathutils import Vector
from mathutils.bvhtree import BVHTree
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd
code=(R/'scripts/repair_rank_stripes_v26.py').read_text()
for node in ast.parse(code).body:
 if isinstance(node,ast.FunctionDef) and node.name in ['components','tree','sample']:exec(ast.get_source_segment(code,node))
Q=R/'reports/v30';O=R/'staging/v30_rank_candidates';rows=[]
def refine(tris,limit=.10):
 def midpoint(a,b):
  v=a.copy();p=(Vector(tuple(map(float,a[1:4])))+Vector(tuple(map(float,b[1:4]))))/2;n=Vector(tuple(map(float,a[4:7])))+Vector(tuple(map(float,b[4:7])));n.normalize();uv=[(float(a[i])+float(b[i]))/2 for i in [7,8]];v[1:9]=[f'{x:.9f}' for x in [*p,*n,*uv]];assert a[9:]==b[9:];return v
 def key(a,b):return tuple(sorted((tuple(round(float(x),6) for x in a[1:4]),tuple(round(float(x),6) for x in b[1:4]))))
 for iteration in range(7):
  edges=set()
  for m,vs in tris:
   for a,b in zip(vs,vs[1:]+vs[:1]):
    if (Vector(tuple(map(float,a[1:4])))-Vector(tuple(map(float,b[1:4])))).length>limit:edges.add(key(a,b))
  if not edges:return tris
  new=[]
  for m,vs in tris:
   flags=[key(vs[i],vs[(i+1)%3]) in edges for i in range(3)];n=sum(flags)
   if not n:new.append((m,vs));continue
   if n==3:
    a,b,c=vs;ab=midpoint(a,b);bc=midpoint(b,c);ca=midpoint(c,a);pieces=[(a,ab,ca),(ab,b,bc),(ca,bc,c),(ab,bc,ca)]
   elif n==1:
    i=flags.index(True);a,b,c=[vs[(i+j)%3] for j in range(3)];ab=midpoint(a,b);pieces=[(a,ab,c),(ab,b,c)]
   else:
    # Rotate so the two split edges are AB and BC; common midpoint edges match neighbors.
    i=next(i for i in range(3) if flags[i] and flags[(i+1)%3]);a,b,c=[vs[(i+j)%3] for j in range(3)];ab=midpoint(a,b);bc=midpoint(b,c);pieces=[(ab,b,bc),(a,ab,bc),(a,bc,c)]
   new.extend((m,list(t)) for t in pieces)
  tris=new
 raise AssertionError('Adaptive refinement did not converge')
for rank in range(13,17):
 path=R/f'staging/v20/modelsrc/humans/male_04/sec/parade/rank_{rank:02d}.smd';d=read_smd(path);parts=components(d['triangles']);sides={}
 for sign in [1,-1]:
  pp=[p for p in parts if float(p[0][1][0][1])*sign>0];assert [len(x) for x in pp[:5]]==[2504,1368,12,60,316]
  if rank<16:
   assert len(pp)==5+3*(rank-12);symbols=[];posts=[]
   for i in range(rank-12):
    star,a,b=pp[5+3*i:8+3*i];assert [len(star),len(a),len(b)]==[14,28,28];symbols+=star;posts+=a+b
  else:
   assert [len(x) for x in pp[5:]]==[384,320,44,32,36,28,16,16,68,28,28,36,36];symbols=[t for p in pp[5:14] for t in p];posts=[t for p in pp[14:] for t in p]
  board=[t for p in pp[:3] for t in p];bvh=tree(board);pts=[Vector(tuple(map(float,v[1:4]))) for m,vs in symbols for v in vs];center=sum(pts,Vector())/len(pts);h,n=sample(bvh,center.x,center.y);axis=n.normalized();levels=[p.dot(axis) for p in pts];lo=min(levels);span=max(levels)-lo;assert span>.005
  original_symbol_count=len(symbols);symbols=refine(symbols);assert len(symbols)<16000
  sides[sign]={'symbols':symbols,'original_symbol_triangles':original_symbol_count,'posts':posts,'board':board,'keep':[t for p in pp[:5] for t in p],'bvh':bvh,'axis':axis,'lo':lo,'span':span}
 for label,thickness in [('thin',.04),('medium',.065),('bold',.085)]:
  out=[];rr=[]
  for sign,g in sides.items():
   bvh=g['bvh'];axis=g['axis'];lo=g['lo'];span=g['span'];cache={};oldgap=[];newgap=[];deltas=[]
   def zmap(p):
    h,n=sample(bvh,p.x,p.y);t=(p.dot(axis)-lo)/span;return h.z+(.008+thickness*t)/n.z
   for mat,vs in g['symbols']:
    nvs=[]
    for v in vs:
     v=v.copy();p=Vector(tuple(map(float,v[1:4])));key=tuple(p)
     if key not in cache:
      z=zmap(p);eps=.0005;dx=(zmap(p+Vector((eps,0,0)))-zmap(p-Vector((eps,0,0))))/(2*eps);dy=(zmap(p+Vector((0,eps,0)))-zmap(p-Vector((0,eps,0))))/(2*eps);h,n=sample(bvh,p.x,p.y);dz=thickness/span*axis.z/n.z;assert dz>0;cache[key]=(z,dx,dy,dz)
     z,dx,dy,dz=cache[key];normal=Vector(tuple(map(float,v[4:7])));normal=Vector((normal.x-dx*normal.z/dz,normal.y-dy*normal.z/dz,normal.z/dz)).normalized();np=Vector((p.x,p.y,z));h,n=sample(bvh,p.x,p.y);oldgap.append((p-h).dot(n));newgap.append((np-h).dot(n));deltas.append(z-p.z);v[1:7]=[f'{x:.9f}' for x in [*np,*normal]];nvs.append(v)
    out.append((mat,nvs))
   out+=g['keep'];assert min(newgap)>.00799 and max(newgap)<thickness+.00801
   rr.append({'side':'L' if sign>0 else 'R','removed_post_triangles':len(g['posts']),'symbol_triangles':len(g['symbols']),'old_vertex_board_normal_gap':[min(oldgap),max(oldgap)],'new_vertex_board_normal_gap':[min(newgap),max(newgap)],'vertical_changes':[min(deltas),max(deltas)],'xy_artwork_preserved':True,'uv_weights_preserved':True,'thickness_source_units':thickness,'thickness_mm_at_1inch_per_unit':thickness*25.4})
  dst=O/label/f'rank_{rank:02d}.smd';dst.parent.mkdir(parents=True,exist_ok=True);write_smd(dst,dict(d,triangles=out));rows.append({'rank':rank,'candidate':label,'file':str(dst.relative_to(R)),'sides':rr,'installed':False,'compiled':False});print('V30_GENERAL_NO_POSTS_CANDIDATE',rank,label,rr,flush=True)
(Q/'general_seating_candidates.json').write_text(json.dumps(rows,indent=2));assert len(rows)==12
print('V30_TWELVE_GENERAL_SEATING_CANDIDATES_READY',flush=True)
