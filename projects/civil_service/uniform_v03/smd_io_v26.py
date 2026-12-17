"""Dependency-free SMD I/O, shared by Blender checks and host tools."""
from pathlib import Path
import re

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

def weights(v):
 return [(int(v[0]),1.)] if len(v)<10 or int(v[9])==0 else [(int(v[i]),float(v[i+1])) for i in range(10,len(v),2)]
