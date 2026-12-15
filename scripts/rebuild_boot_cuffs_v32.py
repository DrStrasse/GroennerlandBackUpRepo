"""Rebuild upper shafts with garment-following contours and correspondence skinning.
Only boot main-shaft triangles ABOVE z=11 and old upper piping are replaced.
Cloth/trim, original soles/ankles and combat laces are preserved verbatim.
Blender mathutils only; no edits to published trees or master assets.
"""
import sys,json,math,hashlib,os,collections,copy
from pathlib import Path
from mathutils import Vector
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,write_smd,weights
S=R/'compile/v30_rc1';O=R/'staging/v32_cuffs';Q=R/'reports/v32';O.mkdir(parents=True,exist_ok=True);Q.mkdir(parents=True,exist_ok=True)
def leather(v):return (int(float(v[7])*16),int(float(v[8])*16))==(7,3)
def key(v):return tuple(round(float(x),5) for x in v[1:4])
def components(ts):
 par=list(range(len(ts)));seen={}
 def root(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 for i,(m,vs) in enumerate(ts):
  for v in vs:
   k=key(v)
   if k in seen:par[root(i)]=root(seen[k])
   else:seen[k]=i
 out=collections.defaultdict(list)
 for i,t in enumerate(ts):out[root(i)].append(t)
 return list(out.values())
def normws(ws):
 a=sorted(((b,w) for b,w in ws.items() if w>1e-9),key=lambda x:-x[1])[:3];total=sum(w for b,w in a);return [(b,w/total) for b,w in a]
def mixwa(a,b,t):
 out=collections.defaultdict(float)
 for bone,w in a:out[bone]+=w*(1-t)
 for bone,w in b:out[bone]+=w*t
 return normws(out)
def section(cloth,z,sign):
 edges=[]
 for m,vs in cloth:
  p=[Vector(tuple(map(float,v[1:4]))) for v in vs]
  if sum(v.x for v in p)*sign<=0 or min(v.z for v in p)>z or max(v.z for v in p)<z:continue
  hits=[]
  for i,j in [(0,1),(1,2),(2,0)]:
   a,b=p[i],p[j]
   if (a.z<=z<b.z) or (b.z<=z<a.z):
    t=(z-a.z)/(b.z-a.z);hits.append((a.lerp(b,t),mixwa(weights(vs[i]),weights(vs[j]),t)))
  if len(hits)==2:edges.append(hits)
 assert len(edges)>3,(z,sign,len(edges));return edges
def cross2(a,b):return a.x*b.y-a.y*b.x
def rayhit(edges,c,angle):
 d=Vector((math.cos(angle),math.sin(angle),0));hits=[]
 for (a,aw),(b,bw) in edges:
  v=b-a;v.z=0;off=a-c;off.z=0;det=cross2(d,v)
  if abs(det)<1e-12:continue
  t=cross2(off,v)/det;s=cross2(off,d)/det
  if t>=0 and -1e-6<=s<=1.000001:hits.append((t,mixwa(aw,bw,max(0,min(1,s)))))
 assert hits,(c,angle);return max(hits,key=lambda a:a[0])
rows=[];cache={}
for path in sorted((S/'modelsrc/humans').glob('*/**/service/lower_*boots_*.smd')):
 sha=hashlib.sha256(path.read_bytes()).hexdigest();rel=path.relative_to(S);dest=O/rel;dest.parent.mkdir(parents=True,exist_ok=True)
 if sha in cache:
  prev=cache[sha];assert not dest.exists();os.link(O/prev['file'],dest);rows.append(dict(prev,file=str(rel)));continue
 d=read_smd(path);cloth=[t for t in d['triangles'] if not leather(t[1][0])];boot=[t for t in d['triangles'] if leather(t[1][0])];basez=11.;rim=18.3 if 'jackboots' in path.name else 12.;keep=cloth.copy();removed=[];base_rings={};oldpiping=0
 for comp in components(boot):
  pts=[Vector(tuple(map(float,v[1:4]))) for m,vs in comp for v in vs];lo=min(p.z for p in pts);hi=max(p.z for p in pts)
  if hi-lo>10:
   # Main native foot/sole/shaft is a connected component on each side.
   sign=1 if sum(p.x for p in pts)>0 else -1;ring={key(v):v for m,vs in comp for v in vs if abs(float(v[3])-basez)<1e-5};assert len(ring)==16,(path,len(ring));base_rings[sign]=list(ring.values())
   for t in comp:
    zs=[float(v[3]) for v in t[1]]
    if max(zs)<=basez+1e-6:keep.append(t)
    else:assert min(zs)>=basez-1e-6;removed.append(t)
  elif lo>rim-.3:removed.extend(comp);oldpiping+=len(comp)
  else:keep.extend(comp) # All actual combat laces remain, including those straddling z=11.
 assert len(base_rings)==2 and oldpiping==1024
 ref=next(v for m,vs in boot for v in vs);material=boot[0][0];newstart=len(keep);vertices=[];wslist=[];faces=[];contact_indices=[];rings_meta=[]
 def vertex(p,ws):vertices.append(p);wslist.append(ws);return len(vertices)-1
 def tri(a,b,c):faces.append((a,b,c))
 def bridge(a,b):
  assert len(a)==len(b)
  for i in range(len(a)):
   j=(i+1)%len(a);tri(a[i],a[j],b[j]);tri(a[i],b[j],b[i])
 for sign in [-1,1]:
  oldring=base_rings[sign];center=sum((Vector(tuple(map(float,v[1:4]))) for v in oldring),Vector())/len(oldring);oldring.sort(key=lambda v:math.atan2(float(v[2])-center.y,float(v[1])-center.x));aa=[math.atan2(float(v[2])-center.y,float(v[1])-center.x) for v in oldring];angles=[];base_radius=[];base_ws=[]
  for i in range(16):
   j=(i+1)%16;a=Vector(tuple(map(float,oldring[i][1:4])));b=Vector(tuple(map(float,oldring[j][1:4])));end=aa[j]+(math.tau if j==0 else 0)
   edge=[[(a,weights(oldring[i])),(b,weights(oldring[j]))]]
   for k in range(8):
    angle=aa[i]+(end-aa[i])*k/8;r,w=rayhit(edge,center,angle);angles.append(angle);base_radius.append(r);base_ws.append(w)
  N=len(angles);assert N==128;clomin=min(float(v[3]) for m,vs in cloth for v in vs if float(v[1])*sign>0);fitz=clomin+.12
  # Main wall and true rolled return. The lining ends inside the existing
  # trouser insertion, not with a fake solid cap through the leg.
  zz=sorted(set([basez+.25,basez+.6]+[z for z in [12.,13.5,15.,16.2,17.,17.55,17.85] if basez+.65<z<rim-.25]+[rim-.25,rim,rim+.06]))
  profile=[(z,.10,'wall') for z in zz]+[(rim+.10,.092,'roll'),(rim+.12,.075,'roll'),(rim+.10,.058,'roll'),(rim+.06,.050,'lining'),(rim-.05,.050,'lining'),(max(clomin+.06,rim-.45),.050,'lining')]
  baseloop=[vertex(Vector(tuple(map(float,v[1:4]))),weights(v)) for v in oldring];prior=None
  for z,clear,part in profile:
   edges=section(cloth,max(z,clomin+.001),sign);t=max(0,min(1,(z-basez)/(fitz-basez)));blend=t*t*(3-2*t);ring=[]
   for k,angle in enumerate(angles):
    rr,ww=rayhit(edges,center,angle);radius=base_radius[k]+((rr+clear)-base_radius[k])*blend;p=Vector((center.x+radius*math.cos(angle),center.y+radius*math.sin(angle),z));w=mixwa(base_ws[k],ww,blend);idx=vertex(p,w);ring.append(idx)
    if z>=rim-.25:contact_indices.append(idx)
   if prior is None:
    # 16-to-128 zipper: no T junction on the preserved lower shaft boundary.
    for i in range(16):
     j=(i+1)%16;tri(baseloop[i],baseloop[j],ring[(i*8+8)%N])
     for k in range(7,-1,-1):
      a=(i*8+k)%N;b=(i*8+k+1)%N
      if k==7:continue
      tri(baseloop[i],ring[b],ring[a])
     tri(baseloop[i],ring[(i*8+8)%N],ring[(i*8+7)%N])
   else:bridge(prior,ring)
   prior=ring;rings_meta.append({'side':sign,'z':z,'part':part,'vertices':len(ring)})
 # Area-weighted smooth normals on new wall/rolled return. The base retains
 # exact old normals so the existing lower seam is not modified.
 normals=[Vector() for p in vertices]
 for a,b,c in faces:
  nn=(vertices[b]-vertices[a]).cross(vertices[c]-vertices[a]);assert nn.length>1e-10
  for i in [a,b,c]:normals[i]+=nn
 for i,nn in enumerate(normals):assert nn.length>1e-12;normals[i]=nn.normalized()
 for face in faces:
  vs=[]
  for i in face:
   ww=wslist[i];v=ref.copy();v[0]=str(max(ww,key=lambda b:b[1])[0]);v[1:7]=[f'{x:.9f}' for x in [*vertices[i],*normals[i]]];v[9:]=[str(len(ww))]+[s for b,w in ww for s in (str(b),f'{w:.9f}')];vs.append(v)
  keep.append((material,vs))
 d['triangles']=keep;assert not dest.exists();write_smd(dest,d);rec={'file':str(rel),'base_sha256':sha,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source_triangles':len(cloth)+len(boot),'candidate_triangles':len(keep),'preserved_triangles':newstart,'removed_upper_triangles':len(removed),'new_triangles':len(faces),'base_z':basez,'rim_z':rim,'contact_from_z':rim-.25,'circumference_samples':128,'cloth_and_lampasses_verbatim':True,'soles_ankles_and_laces_verbatim':True,'garment_correspondence_weights':True,'roll_has_inner_return':True,'rings':rings_meta,'compiled':False,'runtime_accepted':False};cache[sha]=rec;rows.append(rec);print('V32_UPPER_BOOT_REBUILT',rel,'tris',rec['source_triangles'],'->',len(keep),flush=True)
(Q/'cuff_rebuild.json').write_text(json.dumps({'results':rows,'unique_payloads':len(cache),'variants':len(rows),'candidate_only':True},indent=2));print('V32_CUFF_REBUILD_COMPLETE',len(rows),len(cache),flush=True)
