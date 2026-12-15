"""Shared read-only base + explicit overlay for final user-authorized refinements.
All writes go to /var/tmp, never V34 hardlinks or the checked baseline archive.
"""
from pathlib import Path
import sys,re,json,hashlib,collections
import numpy as np
sys.path.insert(0,str(Path(__file__).parent));from fit_v35_requested import Mesh,Surface,unit
BASE=Path('/var/tmp/gr36/base/v35');WORK=Path('/var/tmp/gr36/overlay');WORK.mkdir(exist_ok=True);REPORT=Path('/var/tmp/gr36/reports');REPORT.mkdir(exist_ok=True)
def path(rel):return WORK/rel if (WORK/rel).is_file() else BASE/rel
class Asset(Mesh):
 def __init__(self,rel,original=False):
  self.rel=rel;super().__init__(BASE/rel if original else path(rel));self.nodes={int(i):(n,int(p)) for i,n,p in re.findall(r'(?m)^\s*(\d+)\s+"([^"\n]+)"\s+(-?\d+)\s*$', ''.join(self.lines[:self.lineids[0]-1]))};self.boneids={n:i for i,(n,p) in self.nodes.items()};self.W=np.zeros((len(self.tokens),len(self.nodes)))
  for i,v in enumerate(self.tokens):
   n=int(v[9]) if len(v)>9 else 0
   if not n:self.W[i,int(v[0])]=1
   for j in range(n):self.W[i,int(v[10+2*j])]=float(v[11+2*j])
 def groupids(self,ids):return np.where(np.isin(self.vertex_groups,list(ids)))[0]
 def save(self,positions=None,weights=None,normals=None,uv=None,materials=None):
  p=self.pos if positions is None else positions;w=self.W if weights is None else weights;changed=0
  for i,v0 in enumerate(self.tokens):
   v=v0.copy()
   if positions is not None and not np.array_equal(p[i],self.pos[i]):v[1:4]=[f'{x:.9f}' for x in p[i]]
   if normals is not None and i in normals:v[4:7]=[f'{x:.9f}' for x in normals[i]]
   if uv is not None and i in uv:v[7:9]=[f'{x:.9f}' for x in uv[i]]
   if weights is not None and not np.array_equal(w[i],self.W[i]):
    ids=np.argsort(-w[i])[:3];ids=[int(j) for j in ids if w[i,j]>1e-7];total=sum(w[i,j] for j in ids);assert total>0;v[0]=str(ids[0]);v=v[:9]+[str(len(ids))]+[s for j in ids for s in [str(j),f'{w[i,j]/total:.9f}']]
   if v!=v0:self.lines[self.lineids[i]]=' '.join(v)+'\n';changed+=1
  if materials:
   for ti,mat in materials.items():self.lines[self.lineids[self.tris[ti,0]]-1]=mat+'\n'
  dest=WORK/self.rel;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(''.join(self.lines));return {'file':self.rel,'changed_vertex_records':changed,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest()}
def source_surface(asset,groups=None):
 groups={0} if groups is None else set(groups);return Surface(asset,np.array([asset.vertex_groups[t[0]] in groups for t in asset.tris]))
def weighted(surface,idx,bar,nbones):
 w=np.zeros(nbones)
 for vi,f in zip(surface.ids[idx],bar):w+=surface.mesh.W[vi]*max(0,float(f))
 w/=w.sum();return w

def recalc_changed_normals(m,positions,selected):
 sums=collections.defaultdict(lambda:np.zeros(3));selected=set(selected)
 for t in m.tris:
  if not any(i in selected for i in t):continue
  old=m.pos[t];new=positions[t];on=np.cross(old[1]-old[0],old[2]-old[0]);nn=np.cross(new[1]-new[0],new[2]-new[0]);assert np.linalg.norm(nn)>1e-10
  oldn=np.mean([list(map(float,m.tokens[i][4:7])) for i in t],axis=0);nn*=1 if on@oldn>=0 else -1
  for i in t:
   if i in selected:sums[(m.keys[i],tuple(m.tokens[i][4:7]))]+=nn
 return {i:unit(sums[(m.keys[i],tuple(m.tokens[i][4:7]))]) for i in selected}
def write_report(name,data):(REPORT/name).write_text(json.dumps(data,indent=2,default=lambda x:x.item() if hasattr(x,'item') else list(x))+'\n')
