"""Subdivide ONLY belt-band faces to follow coat between sparse old vertices.
Unchanged pouch and holster triangle blocks are passed through byte-identically.
"""
import sys,collections,hashlib,json
from pathlib import Path
import numpy as np
sys.path.insert(0,str(Path(__file__).parent));from fit_v35_requested import Mesh,Surface,unit,B,O

def refine(rel):
 p=O/rel;m=Mesh(p);c=Mesh(B/str(Path(rel).parent/'body.smd'));sf=Surface(c,np.max(np.abs(c.pos[c.tris][:,:,0]),axis=1)<11);ring=next(i for i,g in enumerate(m.groups) if len(g)==49);faces=[];blocks={};cache={}
 def project(q):
  key=tuple(np.round(q,10))
  if key not in cache:
   n=unit([q[0],q[1],0]);hit,_,_=sf.ray(n*15+[0,0,q[2]],-n);cache[key]=hit+n*.15
  return cache[key]
 def split(vs,depth):
  if not depth:return [[(project(p),uv,w) for p,uv,w in vs]]
  mids=[]
  for a,b in [(0,1),(1,2),(2,0)]:mids.append((project((vs[a][0]+vs[b][0])/2),(vs[a][1]+vs[b][1])/2,vs[a][2]))
  a,b,c=vs;ab,bc,ca=mids;out=[]
  for f in [[a,ab,ca],[ab,b,bc],[ca,bc,c],[ab,bc,ca]]:out.extend(split(f,depth-1))
  return out
 for t in m.tris:
  if m.vertex_groups[t[0]]!=ring:continue
  vs=[(m.pos[i],np.array(list(map(float,m.tokens[i][7:9]))),m.tokens[i]) for i in t];sub=split(vs,3);blocks[m.lineids[t[0]]-1]=sub;faces.extend(sub)
 normals=collections.defaultdict(lambda:np.zeros(3));minimum=1e9;gaps=[]
 for f in faces:
  a,b,c=[v[0] for v in f];n=np.cross(b-a,c-a);area=np.linalg.norm(n)/2;assert area>1e-10;minimum=min(minimum,area)
  center=(a+b+c)/3;rad=np.array([center[0],center[1],0]);n*=1 if n@rad>=0 else -1
  for q,uv,w in f:normals[tuple(q)]+=n
  for q in [center,(a+b)/2,(b+c)/2,(c+a)/2]:
   ray=unit([q[0],q[1],0]);hit,_,_=sf.ray(ray*15+[0,0,q[2]],-ray);gaps.append(float((q-hit)@ray))
 assert min(gaps)>=-.025,(min(gaps),max(gaps))
 lines=[];i=0
 while i<len(m.lines):
  if i not in blocks:lines.append(m.lines[i]);i+=1;continue
  mat=m.lines[i]
  for f in blocks[i]:
   lines.append(mat)
   for q,uv,w in f:
    v=list(w);v[1:9]=[f'{x:.9f}' for x in [*q,*unit(normals[tuple(q)]),*uv]];lines.append(' '.join(v)+'\n')
  i+=4
 p.write_text(''.join(lines));return {'belt_band_faces_before':62,'belt_band_faces_after':len(faces),'belt_surface_gap_min':min(gaps),'belt_surface_gap_max':max(gaps),'belt_surface_probes':len(gaps),'minimum_added_triangle_area':minimum,'candidate_sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
if __name__=='__main__':
 report=json.loads(Path('/tmp/gr-fit/build_report.json').read_text())
 for r in report:
  if r['kind']=='field_belt_holster_only':r.update(refine(r['file']));print('BELT_REFINED',r['file'],r['belt_surface_gap_min'],r['belt_surface_gap_max'],flush=True)
 Path('/tmp/gr-fit/build_report.json').write_text(json.dumps(report,indent=2)+'\n')
