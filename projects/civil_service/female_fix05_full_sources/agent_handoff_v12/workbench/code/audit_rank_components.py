from pathlib import Path
import json,sys,collections
import numpy as np
from scipy.spatial import cKDTree
R=Path('/var/tmp/gr_female_fix05');P=Path(__file__).resolve().parent;sys.path.insert(0,str(R/'baseline_FIX04/tools'));from smd_io_v26 import read_smd
report=[]
for grade in range(9,17):
 d=read_smd(R/f'donor_FIX02/modelsrc/male_04/fg/rank_{grade:02d}.smd');tri=[t for m,t in d['triangles'] if sum(float(v[1]) for v in t)>0];pts=np.array([[list(map(float,v[1:4])) for v in t] for t in tri]);flat=pts.reshape(-1,3);_,ix=np.unique(np.round(flat,6),axis=0,return_inverse=True);par=np.arange(len(flat));
 def root(i):
  while par[i]!=i:par[i]=par[par[i]];i=par[i]
  return i
 def join(a,b):
  a=root(a);b=root(b)
  if a!=b:par[b]=a
 # Precise spatial weld avoids split edges caused by SMD output rounding.
 for a,b in cKDTree(flat).query_pairs(.00008):join(a,b)
 for i in range(len(tri)):join(i*3,i*3+1);join(i*3,i*3+2)
 comps=collections.defaultdict(list)
 for i in range(len(tri)):comps[root(i*3)].append(i)
 rows=[]
 for idx in comps.values():
  p=pts[idx].reshape(-1,3);rows.append({'triangles':len(idx),'triangle_indices_right_side':idx,'min':p.min(0).tolist(),'max':p.max(0).tolist()})
 rows.sort(key=lambda a:-a['triangles']);report.append({'grade':grade,'right_shoulder_components':rows});print('GRADE',grade,[(a['triangles'],np.round(a['min'],2).tolist(),np.round(a['max'],2).tolist()) for a in rows[:22]],flush=True)
(P/'RANK_COMPONENT_AUDIT.json').write_text(json.dumps(report,indent=2))
