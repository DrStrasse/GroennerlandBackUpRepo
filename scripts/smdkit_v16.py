from pathlib import Path
import re,numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree

def read_smd(p):
 s=[l.strip() for l in Path(p).read_text(errors='strict').splitlines()];a=s.index('nodes')+1;b=s.index('end',a);nodes={}
 for l in s[a:b]:
  m=re.fullmatch(r'\s*(\d+)\s+"([^"]+)"\s+(-?\d+)\s*',l);nodes[int(m[1])]=(m[2],int(m[3]))
 a=s.index('skeleton')+1;b=s.index('end',a);frames={};cur=None
 for l in s[a:b]:
  if l.startswith('time '):cur=int(l.split()[1]);frames[cur]={}
  elif l.strip():x=l.split();frames[cur][int(x[0])]=list(map(float,x[1:7]))
 ts=[]
 if 'triangles' in s:
  i=s.index('triangles')+1
  while s[i]!='end':ts.append((s[i],[s[i+j].split() for j in range(1,4)]));i+=4
 return {'nodes':nodes,'frames':frames,'triangles':ts}
def header(d,frames=None):
 ls=['version 1','nodes']+[f'{i} "{n}" {p}' for i,(n,p) in d['nodes'].items()]+['end','skeleton']
 for f,vs in (frames or d['frames']).items():
  ls+=['time '+str(f)]+[str(i)+' '+' '.join(f'{x:.9f}' for x in v) for i,v in vs.items()]
 return ls+['end']
def write_smd(p,d):
 ls=header(d)
 if d['triangles']:
  ls+=['triangles']
  for m,vs in d['triangles']:ls+=[m]+[' '.join(v) for v in vs]
  ls+=['end']
 Path(p).write_text('\n'.join(ls)+'\n')
def matrices(d):
 out={};f=d['frames'][min(d['frames'])]
 def solve(i):
  if i in out:return out[i]
  v=f[i];m=np.eye(4);m[:3,:3]=Rotation.from_euler('xyz',v[3:]).as_matrix();m[:3,3]=v[:3];par=d['nodes'][i][1];out[i]=solve(par)@m if par>=0 else m;return out[i]
 for i in d['nodes']:solve(i)
 return out

def weights(v):
 return [(int(v[0]),1.)] if len(v)<10 or int(v[9])==0 else [(int(v[i]),float(v[i+1])) for i in range(10,len(v),2)]
def convert_mesh(src,target):
 sm=matrices(src);tm=matrices(target);ids={n:i for i,(n,_) in target['nodes'].items()};corr={i:tm[ids[n]]@np.linalg.inv(sm[i]) for i,(n,_) in src['nodes'].items()};out={'nodes':target['nodes'],'frames':{0:target['frames'][min(target['frames'])]},'triangles':[]};transforms=[];refs=[]
 for mat,vs in src['triangles']:
  new=[]
  for v in vs:
   ws=weights(v);M=sum((corr[i]*w for i,w in ws),np.zeros((4,4)))/sum(w for _,w in ws);p=(M@np.array([*map(float,v[1:4]),1]))[:3];n=np.linalg.inv(M[:3,:3]).T@np.array(list(map(float,v[4:7])));n/=max(np.linalg.norm(n),1e-12);new.append([str(ids[src['nodes'][int(v[0])][0]])]+[f'{x:.9f}' for x in [*p,*n]]+v[7:9]+[str(len(ws))]+[s for i,w in ws for s in (str(ids[src['nodes'][i][0]]),f'{w:.9f}')]);transforms.append(M);refs.append(list(map(float,v[1:7])))
  out['triangles'].append((mat,new))
 return out,np.array(refs),transforms

def transform_vta(src,out,target,refs,transforms):
 ls=[l.strip() for l in Path(src).read_text().splitlines()];a=ls.index('vertexanimation')+1;frames={};f=None
 for l in ls[a:]:
  if l=='end':break
  if l.startswith('time '):f=int(l.split()[1]);frames[f]=[]
  else:x=l.split();frames[f].append((int(x[0]),np.array(list(map(float,x[1:7])))))
 tree=cKDTree(refs);mapping={};worst=0
 for idx,v in frames[0]:
  dist,j=tree.query(v)
  if dist<.001:worst=max(worst,dist);mapping[idx]=transforms[j]
 assert mapping,('No head references found in VTA',src)
 outside={idx for f,rows in frames.items() if f for idx,v in rows if idx not in mapping};assert not outside,('Animated vertices outside native head',len(outside))
 remap={idx:i for i,idx in enumerate(mapping)};excluded=len(frames[0])-len(mapping)
 outls=header(target,{f:{} for f in frames})+['vertexanimation'];neutral=[]
 for f,vs in frames.items():
  outls.append('time '+str(f))
  for idx,v in vs:
   if idx not in mapping:continue
   M=mapping[idx];p=(M@np.r_[v[:3],1])[:3];n=np.linalg.inv(M[:3,:3]).T@v[3:];n/=max(np.linalg.norm(n),1e-12);outls.append(str(remap[idx])+' '+' '.join(f'{x:.9f}' for x in np.r_[p,n]))
   if f==0:neutral.append(p)
 outls+=['end'];Path(out).write_text('\n'.join(outls)+'\n');return {'original_non_head_reference_vertices_excluded':excluded,'frames':len(frames),'neutral_vertices':len(neutral),'original_reference_match_max':worst,'neutral':np.array(neutral)}

def block(text,offset):
 a=text.index('{',offset);depth=0
 for i in range(a,len(text)):
  if text[i]=='{':depth+=1
  elif text[i]=='}':
   depth-=1
   if depth==0:return text[offset:i+1]
 raise ValueError('Unclosed QC block')

def reindex_animation(src,target):
 ids={n:i for i,(n,_) in target['nodes'].items()};mapping={i:ids[n] for i,(n,_) in src['nodes'].items()};frames={}
 for f,vs in src['frames'].items():frames[f]={mapping[i]:v for i,v in vs.items()}
 return {'nodes':target['nodes'],'frames':frames,'triangles':[]}
