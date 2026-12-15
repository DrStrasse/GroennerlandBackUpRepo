"""Actual V30 SMD-only patch: provenance-selected rear comms, fitted saddle,
side-facing connector and rerouted supported helmet-only cable. Masters untouched.
Run using Blender (mathutils). No Source compiler/runtime implied.
"""
import bpy,sys,json,math,copy,hashlib
from pathlib import Path
from mathutils import Vector,Matrix
from mathutils.bvhtree import BVHTree
from mathutils.kdtree import KDTree
R=Path('/home/user');S=R/'compile/v30_rc1';Q=R/'reports/v31';O=R/'staging/v31_antenna';O.mkdir(parents=True,exist_ok=True)
sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd,weights
rel=Path('modelsrc/cyborgs/core/unified/parade_part_helmet.smd');src=S/rel;d=read_smd(src);original=copy.deepcopy(d);prov=json.loads((Q/'helmet_provenance.json').read_text());trees={}
for name,rec in prov.items():
 t=KDTree(len(rec['points']))
 for i,p in enumerate(rec['points']):t.insert(Vector(p),i)
 t.balance();trees[name]=t
labels=[];groups={}
for tri in d['triangles']:
 ps=[Vector(tuple(map(float,v[1:4]))) for v in tri[1]];hits=[k for k,t in trees.items() if max(t.find(p)[2] for p in ps)<1e-4];label=hits[0] if len(hits)==1 else 'OTHER_PRESERVED';labels.append(label);groups.setdefault(label,[]).append(tri)
for n,num in [('V18_helmet_shell',1020),('V18_helmet_antenna',384),('V18_helmet_comms_base',188),('V18_helmet_comms_socket',60),('V18_head_lead_collar',60),('V18_helmet_rail_power_lead',960)]:assert len(groups[n])==num,(n,len(groups.get(n,[])))
points=[];faces=[]
for m,vs in groups['V18_helmet_shell']:
 a=len(points);points.extend(Vector(tuple(map(float,v[1:4]))) for v in vs);faces.append((a,a+1,a+2))
bvh=BVHTree.FromPolygons(points,faces,all_triangles=True)
p,n,_,_=bvh.ray_cast(Vector((1.6,40,71.4)),Vector((0,-1,0)),80);assert p is not None
if n.y<0:n=-n
n.normalize();u=Vector((1,0,0));u=(u-n*u.dot(n)).normalized();up=u.cross(n).normalized();rot=Matrix((u,n,up)).transposed();oldcenter=Vector((1.6,2.48413467,71.4));pad=.20;center=p+n*(pad+.30)
# Sample a curved saddle, not a flat floating support: every inward point is ray-fit.
N=8;grid=[];pad_depths=[]
for iz in range(N+1):
 for ix in range(N+1):
  outer=p+n*pad+u*((ix/N-.5)*1.68)+up*((iz/N-.5)*1.33);h,no,_,dist=bvh.ray_cast(outer+n, -n,4)
  assert h is not None,('No actual shell under saddle',ix,iz);inner=h-n*.012;grid.append((inner,outer));pad_depths.append((outer-h).dot(n))
assert min(pad_depths)>.015,('Mount plane intersects shell',min(pad_depths))
removed={'V18_helmet_rail_power_lead'};out=[];extra=5.5/2.54;antenna_z=[p[2] for p in prov['V18_helmet_antenna']['points']];azmin=min(antenna_z);azmax=max(antenna_z)
# Connector goes out of the housing's right side toward the helmet rail wiring.
oldsocket=Vector((1.6,2.88413477,71.25));oldcollar=Vector((1.6,3.03413463,71.25));socketcenter=center+u*.89-up*.12;collarcenter=center+u*1.10-up*.12;wirestart=center+u*1.25-up*.12
# Measured source cylinders are Z-axial (depth extent .35/.30 vs diameter .46/.44).
sockrot=Vector((0,0,1)).rotation_difference(u).to_matrix()
for label,(mat,vs) in zip(labels,d['triangles']):
 if label in removed:continue
 new=[]
 for v in vs:
  vv=v.copy();a=Vector(tuple(map(float,v[1:4])));nn=Vector(tuple(map(float,v[4:7])))
  if label in {'V18_helmet_comms_base','V18_helmet_antenna'}:
   q=center+rot@(a-oldcenter);J=rot.copy()
   if label=='V18_helmet_antenna':
    t=(a.z-azmin)/(azmax-azmin);q.z+=extra*t
    for k in range(3):J[2][k]+=extra/(azmax-azmin) if k==2 else 0
   nn=(J.inverted().transposed()@nn).normalized();vv[1:7]=[f'{x:.9f}' for x in [*q,*nn]]
  elif label in {'V18_helmet_comms_socket','V18_head_lead_collar'}:
   oc=oldsocket if label.endswith('comms_socket') else oldcollar;nc=socketcenter if label.endswith('comms_socket') else collarcenter;q=nc+sockrot@(a-oc);nn=(sockrot@nn).normalized();vv[1:7]=[f'{x:.9f}' for x in [*q,*nn]]
  new.append(vv)
 out.append((mat,new))
rubbermat,rubbervs=groups['V18_helmet_antenna'][0];rubberref=rubbervs[0]
def triangle(a,b,c,normals=None):
 fn=(b-a).cross(c-a).normalized();ns=normals or [fn,fn,fn];vs=[]
 for p,nn in zip([a,b,c],ns):
  v=rubberref.copy();v[1:7]=[f'{x:.9f}' for x in [*p,*nn]];vs.append(v)
 out.append((rubbermat,vs))
def quad(a,b,c,e):triangle(a,b,c);triangle(a,c,e)
# Close the originally open antenna tube ends; keep the seated root fixed.
for endindex in [0,-1]:
 ring=[Vector(p) for p in (prov['V18_helmet_antenna']['points'][:8] if endindex==0 else prov['V18_helmet_antenna']['points'][-8:])]
 fitted=[]
 for a in ring:
  q=center+rot@(a-oldcenter);q.z+=extra*((a.z-azmin)/(azmax-azmin));fitted.append(q)
 mid=sum(fitted,Vector())/8
 for k in range(8):
  aa,bb=fitted[k],fitted[(k+1)%8]
  triangle(mid,bb,aa) if endindex==0 else triangle(mid,aa,bb)
# Closed saddle, consistent outer/inner and rim winding.
for z in range(N):
 for x in range(N):
  a=z*(N+1)+x;b=a+1;c=b+N+1;e=a+N+1
  quad(grid[a][1],grid[e][1],grid[c][1],grid[b][1]);quad(grid[a][0],grid[b][0],grid[c][0],grid[e][0])
edge=list(range(N+1))+[(z*(N+1)+N) for z in range(1,N+1)]+[N*(N+1)+x for x in range(N-1,-1,-1)]+[z*(N+1) for z in range(N-1,0,-1)]
for a,b in zip(edge,edge[1:]+edge[:1]):quad(grid[a][0],grid[a][1],grid[b][1],grid[b][0])
# Route directly toward the rail. Original curve doubled back through the shell.
# Use shell-constrained linear path samples, then smooth; retain actual rail end.
route=[wirestart,wirestart+u*.45,wirestart+u*.85+Vector((0,-.65,-.25))]
for y in [1.,.5,0.,-.5,-1.]:
 h,no,_,_=bvh.ray_cast(Vector((20,y,70.8)),Vector((-1,0,0)),40);assert h is not None;route.append(h+Vector((.23,0,0)))
# Subdivide each segment; safe radial projection onto actual shell when too close.
centers=[]
for a,b in zip(route,route[1:]):
 for k in range(8):centers.append(a.lerp(b,k/8))
centers.append(route[-1]);adjusted=0
for i,c in enumerate(centers):
 h,no,_,dist=bvh.find_nearest(c);no=no.normalized()
 if no.dot(h-Vector((0,-1,68)))<0:no=-no
 signed=(c-h).dot(no)
 if signed<.115:centers[i]=c+no*(.115-signed);adjusted+=1
# Smooth the centerline, then repeat shell-clearance constraint.
for repeat in range(32):
 cs=[v.copy() for v in centers]
 for i in range(1,len(centers)-1):centers[i]=(cs[i-1]+cs[i]*2+cs[i+1])*.25
 for i,c in enumerate(centers):
  h,no,_,_=bvh.find_nearest(c)
  if no.dot(h-Vector((0,-1,68)))<0:no=-no
  signed=(c-h).dot(no)
  if signed<.115:centers[i]=c+no*(.115-signed)
assert (centers[0]-wirestart).length<1e-5,('Cable inlet needs refit',centers[0],wirestart)
K=12;r=.085;rings=[];radials=[]
for i,c in enumerate(centers):
 t=(centers[min(i+1,len(centers)-1)]-centers[max(0,i-1)]).normalized();a=t.cross(Vector((0,0,1))).normalized();b=t.cross(a).normalized();rr=[a*math.cos(k*2*math.pi/K)+b*math.sin(k*2*math.pi/K) for k in range(K)];rings.append([c+r*v for v in rr]);radials.append(rr)
for i in range(len(rings)-1):
 for k in range(K):
  kk=(k+1)%K;a,b,c,e=rings[i][k],rings[i][kk],rings[i+1][kk],rings[i+1][k];na,nb,nc,ne=radials[i][k],radials[i][kk],radials[i+1][kk],radials[i+1][k];triangle(a,b,c,[na,nb,nc]);triangle(a,c,e,[na,nc,ne])
for k in range(K):triangle(centers[0],rings[0][(k+1)%K],rings[0][k]);triangle(centers[-1],rings[-1][k],rings[-1][(k+1)%K])
d['triangles']=out;dst=O/rel;dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();write_smd(dst,d)
clear=[]
for c in centers:
 h,no,_,_=bvh.find_nearest(c)
 if no.dot(h-Vector((0,-1,68)))<0:no=-no
 clear.append((c-h).dot(no)-r)
rec={'file':str(rel),'base_sha256':hashlib.sha256(src.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(dst.read_bytes()).hexdigest(),'matched_component_triangles':{k:len(v) for k,v in groups.items()},'antenna_extension_cm':5.5,'extension_source_units':extra,'mount_support_grid_samples':len(grid),'mount_inward_embed':.012,'saddle_thickness_min':min(pad_depths),'saddle_thickness_max':max(pad_depths),'housing_normal':list(n),'connector_axis_toward_rail':list(u),'rerouted_cable_center_samples':len(centers),'cable_min_sampled_shell_gap':min(clear),'source_triangles':len(original['triangles']),'candidate_triangles':len(out),'source_connector_axis':'Z_measured','antenna_open_ends_capped':True,'all_hardware_head_bound':True,'compiled':False,'runtime_accepted':False,'status':'CANDIDATE_REQUIRES_INDEPENDENT_TEST_AND_PREVIEW'}
(Q/'antenna_candidate.json').write_text(json.dumps(rec,indent=2));print('V31_ANTENNA_CANDIDATE_COMPLETE',rec,flush=True)
