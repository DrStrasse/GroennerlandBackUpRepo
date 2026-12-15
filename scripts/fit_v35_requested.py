"""Only the three user-selected geometry repairs; QC/materials/rig untouched.
Raw-line serializer retains every unselected vertex record byte-for-byte.
Requires numpy; reads immutable V34 geometries (same as V35 except materials).
"""
from pathlib import Path
import sys,json,math,collections,hashlib
import numpy as np
R=Path('/home/user');B=R/'compile/v34/modelsrc';O=Path('/tmp/gr-fit/modified');O.mkdir(parents=True,exist_ok=True)
def unit(v):
 v=np.asarray(v,dtype=float);return v/np.linalg.norm(v)
class Mesh:
 def __init__(self,p):
  self.path=p;self.lines=p.read_text().splitlines(keepends=True);self.tris=[];self.lineids=[];self.tokens=[];self.pos=[]
  a=next(i for i,l in enumerate(self.lines) if l.strip()=='triangles')+1
  while self.lines[a].strip()!='end':
   ids=[]
   for k in range(1,4):
    ids.append(len(self.tokens));v=self.lines[a+k].split();self.tokens.append(v);self.pos.append(list(map(float,v[1:4])));self.lineids.append(a+k)
   self.tris.append(ids);a+=4
  self.pos=np.array(self.pos);self.tris=np.array(self.tris);self.keys=[tuple(x) for x in self.pos];self.adj={};self.groups=[]
  for tri in self.tris:
   ps=[self.keys[i] for i in tri]
   for p in ps:self.adj.setdefault(p,set()).update(ps)
  unseen=set(self.adj)
  while unseen:
   p=unseen.pop();stack=[p];g={p}
   while stack:
    q=stack.pop();ns=self.adj[q]&unseen;unseen-=ns;g|=ns;stack.extend(ns)
   self.groups.append(g)
  self.groups.sort(key=lambda g:(-len(g),min(g)));self.gid={p:i for i,g in enumerate(self.groups) for p in g};self.vertex_groups=np.array([self.gid[p] for p in self.keys])
 def write(self,rel,changes,ws=None):
  new=self.pos.copy();selected=set(changes);ws=ws or {}
  for i,p in enumerate(self.keys):
   if p in changes:new[i]=changes[p]
  # Preserve normal splits/smoothing; derive normals from changed triangles.
  accum={};affected=[];minarea=1e9
  for tri in self.tris:
   if not any(self.keys[i] in selected for i in tri):continue
   assert all(self.keys[i] in selected for i in tri),'Partial triangle outside selection'
   a,b,c=self.pos[tri];old=np.cross(b-a,c-a);a,b,c=new[tri];normal=np.cross(b-a,c-a);assert np.linalg.norm(normal)>1e-10
   minarea=min(minarea,float(np.linalg.norm(normal)/2));avg=sum((np.array(list(map(float,self.tokens[i][4:7]))) for i in tri));sign=1 if old@avg>=0 else -1;normal*=sign
   for i in tri:
    key=(self.keys[i],tuple(self.tokens[i][4:7]));accum[key]=accum.get(key,np.zeros(3))+normal
  count=0
  for i,p in enumerate(self.keys):
   if p not in selected:continue
   v=list(self.tokens[i]);n=unit(accum[(p,tuple(v[4:7]))]);v[1:7]=[f'{x:.9f}' for x in [*new[i],*n]]
   if p in ws:
    w=sorted([(b,vv) for b,vv in ws[p].items() if vv>1e-7],key=lambda x:-x[1])[:3];total=sum(x[1] for x in w);assert total>0;v[0]=str(w[0][0]);v=v[:9]+[str(len(w))]+[x for b,vv in w for x in [str(b),f'{vv/total:.9f}']]
   self.lines[self.lineids[i]]=' '.join(v)+'\n';count+=1
  dest=O/rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(''.join(self.lines))
  return {'file':rel,'changed_vertex_records':count,'selected_unique_vertices':len(selected),'triangles':len(self.tris),'minimum_changed_triangle_area':minarea,'weights_changed':bool(ws),'source_sha256':hashlib.sha256(self.path.read_bytes()).hexdigest(),'candidate_sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
class Surface:
 def __init__(self,m,mask):
  self.mesh=m;self.ids=m.tris[mask];self.pts=m.pos[self.ids];self.a=self.pts[:,0];self.e1=self.pts[:,1]-self.a;self.e2=self.pts[:,2]-self.a
 def ray(self,origin,direction):
  o=np.array(origin);d=unit(direction);p=np.cross(np.broadcast_to(d,self.e2.shape),self.e2);det=np.einsum('ij,ij->i',self.e1,p);ok=np.abs(det)>1e-10;inv=np.zeros(len(det));inv[ok]=1/det[ok];tvec=o-self.a;u=np.einsum('ij,ij->i',tvec,p)*inv;q=np.cross(tvec,self.e1);v=q@d*inv;t=np.einsum('ij,ij->i',self.e2,q)*inv;ok&=(u>=-1e-7)&(v>=-1e-7)&(u+v<=1+1e-7)&(t>1e-7);ts=np.where(ok,t,np.inf);i=int(np.argmin(ts));assert math.isfinite(ts[i]),('No support',origin,direction)
  return o+d*t[i],i,np.array([1-u[i]-v[i],u[i],v[i]])
 def weights(self,face,bar):
  out=collections.defaultdict(float)
  for idx,f in zip(self.ids[face],bar):
   v=self.mesh.tokens[idx];n=int(v[9]) if len(v)>9 else 0;weights=[(int(v[10+2*k]),float(v[11+2*k])) for k in range(n)] if n else [(int(v[0]),1.)]
   for b,w in weights:out[b]+=max(0,float(f))*w
  return out
 def section(self,z,side):
  points=[]
  for ps in self.pts:
   for a,b in zip(ps,np.roll(ps,-1,axis=0)):
    if (a[2]-z)*(b[2]-z)<0:
     p=a+(b-a)*(z-a[2])/(b[2]-a[2])
     if p[0]*side>0:points.append(p)
  assert points;points=np.array(points);return (points[:,0].min()+points[:,0].max())/2

def fit_belt(rel):
 m=Mesh(B/rel);body=Mesh(B/str(Path(rel).parent/'body.smd'));mask=np.max(np.abs(body.pos[body.tris][:,:,0]),axis=1)<11;support=Surface(body,mask)
 ring=next(i for i,g in enumerate(m.groups) if len(g)==49);sel={i for i,g in enumerate(m.groups) if max(p[2] for p in g)<45.3};assert ring in sel
 buckle={i for i in sel if max(abs(p[0]) for p in m.groups[i])<2.6};holster=sel-{ring}-buckle;assert all(max(p[0] for p in m.groups[i])<-5 for i in holster)
 changes={};ringgaps=[]
 for p in m.groups[ring]:
  x,y,z=p;zz=44.8+(z-41.8)*.55;n=unit([x,y,0]);hit,_,_=support.ray(n*15+np.array([0,0,zz]),-n);q=hit+n*.12;changes[p]=q;ringgaps.append(.12)
 front,_,_=support.ray([0,-15,44.8],[0,1,0])
 for i in buckle:
  for p in m.groups[i]:changes[p]=np.array([(p[0]+.283)*.8,front[1]-.13+(p[1]+5.66)*.65,44.8+(p[2]-41.42)*.58])
 # Keep the complete holster/pistol rigid, fit its inner mounting plane to side.
 hp=np.array([p for i in holster for p in m.groups[i]]);hz=1.25;hit,_,_=support.ray([-15,0,44.7],[1,0,0]);dx=hit[0]-.10-hp[:,0].max();shift=np.array([dx,0,hz])
 for i in holster:
  for p in m.groups[i]:changes[p]=np.array(p)+shift
 r=m.write(rel,changes);r.update(kind='field_belt_holster_only',preserved_pouch_components=len(m.groups)-len(sel),holster_translation=shift.tolist(),belt_support_radial_gap=.12);return r

def fit_power(rel):
 m=Mesh(B/rel);body=Mesh(B/str(Path(rel).parent/(Path(rel).name.split('_')[0]+'_body.smd')));mask=np.max(np.abs(body.pos[body.tris][:,:,0]),axis=1)<11;support=Surface(body,mask)
 ids=[i for i,g in enumerate(m.groups) if min(p[0] for p in g)>4.8 and max(p[1] for p in g)<-3.8 and max(p[2] for p in g)<43.7];assert len(ids)==3
 n=unit([.8,-.6,0]);targetz=43.8;hit,_,_=support.ray(n*16+np.array([0,0,targetz]),-n)
 # Probe corners and use a single rigid plane outside the supporting skin.
 up=np.array([0,0,1.]);tx=unit(np.cross(up,n));probes=[]
 for x in [-1.25,0,1.25]:
  for z in [-2,0,2]:
   c=hit+tx*x+up*z;h,_,_=support.ray(c+n*12,-n);probes.append(float((h-hit)@n))
 plane=max(probes)+.10;center=hit+n*plane;old=np.array([6.4,-4.235,41.2]);oldn=np.array([0,-1,0]);oldx=np.cross(up,oldn);A=np.column_stack([tx,n,up]);C=np.column_stack([oldx,oldn,up]);rot=A@C.T
 changes={p:center+rot@(np.array(p)-old) for i in ids for p in m.groups[i]};r=m.write(rel,changes);r.update(kind='lower_power_module_only',rigid_rotation=rot.tolist(),mount_center=center.tolist(),support_corner_gaps=[plane-x for x in probes],preserved_other_components=len(m.groups)-3);return r

def lace_rings(m,g):
 faces=[[m.keys[i] for i in t] for t in m.tris if m.keys[t[0]] in g];edges=collections.Counter(tuple(sorted((a,b))) for f in faces for a,b in zip(f,f[1:]+f[:1]));boundary=collections.defaultdict(set)
 for (a,b),n in edges.items():
  if n==1:boundary[a].add(b);boundary[b].add(a)
 assert len(boundary)==16
 p=min(boundary);end={p};stack=[p]
 while stack:
  q=stack.pop();ns=boundary[q]-end;end|=ns;stack.extend(ns)
 assert len(end)==8
 dist={p:0 for p in end};queue=collections.deque(end)
 while queue:
  p=queue.popleft()
  for q in m.adj[p]:
   if q not in dist:dist[q]=dist[p]+1;queue.append(q)
 rings=[[p for p in g if dist[p]==k] for k in range(9)];assert all(len(r)==8 for r in rings)
 if np.mean(rings[0],axis=0)[0]>np.mean(rings[-1],axis=0)[0]:rings.reverse()
 return rings

LACE_CACHE={}
def fit_laces(rel):
 m=Mesh(B/rel);cachekey=hashlib.sha256(m.pos.tobytes()+repr([v[:1]+v[9:] for v in m.tokens]).encode()).hexdigest()
 if cachekey in LACE_CACHE:
  changes,wmap,stats=LACE_CACHE[cachekey];r=m.write(rel,changes,wmap);r.update(stats);return r
 laces=[i for i,g in enumerate(m.groups) if len(g)==72 and min(p[2] for p in g)>7 and max(p[2] for p in g)<11.2];assert len(laces)==24
 boots=[i for i,g in enumerate(m.groups) if len(g)!=72 and max(p[2] for p in g)<12.3];assert len(boots)>=2
 surface=Surface(m,np.array([m.gid[m.keys[t[0]]] in boots for t in m.tris]));changes={};wmap={};centergaps=[]
 byside={s:sorted([i for i in laces if np.mean(list(m.groups[i]),axis=0)[0]*s>0],key=lambda i:(sum(p[2] for p in m.groups[i])/72,i)) for s in [-1,1]}
 for side,groups in byside.items():
  assert len(groups)==12
  for order,gi in enumerate(groups):
   j=order//2;zmid=7.6+j*.64;rings=lace_rings(m,m.groups[gi]);oldcs=np.array([np.mean(r,axis=0) for r in rings]);slope=1 if oldcs[-1,2]>oldcs[0,2] else -1;centers=[];hits=[]
   for k in range(9):
    t=k/8;z=zmid+slope*(t-.5)*.44;xc=surface.section(z,side);x=xc+(t-.5)*1.26;h,idx,bar=surface.ray([x,-20,z],[0,1,0]);lift=.047+(.085*math.sin(math.pi*t)**4 if slope>0 else 0);centers.append(h+np.array([0,-lift,0]));hits.append((idx,bar));centergaps.append(lift)
   centers=np.array(centers)
   for k,ring in enumerate(rings):
    ot=unit(oldcs[min(k+1,8)]-oldcs[max(k-1,0)]);nt=unit(centers[min(k+1,8)]-centers[max(k-1,0)]);front=np.array([0,-1,0.]);ou=unit(front-ot*(front@ot));ov=np.cross(ot,ou);nu=unit(front-nt*(front@nt));nv=np.cross(nt,nu);idx,bar=hits[k];ws=surface.weights(idx,bar)
    for p in ring:
     d=np.array(p)-oldcs[k];a=math.atan2(d@ov,d@ou);q=centers[k]+.037*(math.cos(a)*nu+math.sin(a)*nv);changes[p]=q;wmap[p]=ws
 stats=dict(kind='officer_combat_boot_laces_only',lace_components=24,centerline_front_gap_min=min(centergaps),centerline_front_gap_max=max(centergaps),lace_radius=.037,nonlace_components_preserved=len(m.groups)-24);LACE_CACHE[cachekey]=(changes,wmap,stats);r=m.write(rel,changes,wmap);r.update(stats);return r

if __name__=='__main__':
 sample='--sample' in sys.argv;reports=[]
 for rel in ['humans/male_04/army/field/part_belt.smd'] if sample else [f'humans/male_{i}/army/field/part_belt.smd' for i in ['04','07','09']]:reports.append(fit_belt(rel));print('FITTED',rel,flush=True)
 for rel in ['cyborgs/core/unified/urban_part_power.smd'] if sample else [f'cyborgs/core/unified/{c}_part_power.smd' for c in ['urban','woodland','winter']]:reports.append(fit_power(rel));print('FITTED',rel,flush=True)
 paths=['humans/male_04/army/service/lower_combatboots_officer.smd'] if sample else [p.relative_to(B).as_posix() for p in B.rglob('lower_combatboots_*.smd') if p.stem.endswith(('_officer','_general'))]
 for rel in paths:reports.append(fit_laces(rel));print('FITTED',rel,flush=True)
 Path('/tmp/gr-fit/'+('sample_report.json' if sample else 'build_report.json')).write_text(json.dumps(reports,indent=2)+'\n')
