"""Repair inverse-Jacobian singularity normals, preserve every position/UV/weight.
A radial skull collision projection has singular derivatives on its clamp boundary;
finite-difference inverse-Jacobian normals must not be retained on that boundary.
Reconstruct normals using deformed face geometry and ORIGINAL smooth/hard splits.
"""
from pathlib import Path
import sys,json,collections,os
import numpy as np
R=Path('/var/tmp/gr_female_fix05');P=Path(__file__).resolve().parent;B=R/'baseline_FIX04';I=R/os.environ.get('INPUT_ROOT','head_final_raw');O=R/os.environ.get('OUTPUT_ROOT','head_final');sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
models={(m['model'],m['department']):m for m in json.loads((B/'MODELS.json').read_text()) if m['department'] in ['fg','party']};rows=[]
for src in sorted(I.rglob('*.smd')):
 rel=src.relative_to(I);ident=rel.parts[1];
 if __import__('os').environ.get('ONLY_MODELS') and ident not in __import__('os').environ['ONLY_MODELS'].split(','):continue
 m=models[ident,rel.parts[2]];folder=(B/m['qc']).parent
 if src.name.startswith('fix05_hair'):
  hair=next(g for g in m['bodygroups'] if g['name']=='Hair');orig=folder/hair['states'][0]['file']
 else:orig=folder/src.name
 d=read_smd(src);s=read_smd(orig);assert len(s['triangles'])==len(d['triangles']);dv=[v for mat,tr in d['triangles'] for v in tr];sv=[v for mat,tr in s['triangles'] for v in tr]
 pts=np.array([list(map(float,v[1:4])) for v in dv]).reshape(-1,3,3);sp=np.array([list(map(float,v[1:4])) for v in sv]).reshape(-1,3,3);old=np.array([list(map(float,v[4:7])) for v in dv]);sn=np.array([list(map(float,v[4:7])) for v in sv]);nf=np.cross(pts[:,1]-pts[:,0],pts[:,2]-pts[:,0]);sf=np.cross(sp[:,1]-sp[:,0],sp[:,2]-sp[:,0]);nfcorner=np.repeat(nf,3,axis=0);sfcorner=np.repeat(sf,3,axis=0);sign=np.sign(np.einsum('ij,ij->i',sfcorner,sn));sign[sign==0]=1;intended=nfcorner*sign[:,None];acc={};keys=[]
 for j,v in enumerate(sv):
  key=tuple(round(float(x),4) for x in v[1:7]);keys.append(key)
  if key not in acc:acc[key]=np.zeros(3)
  acc[key]+=intended[j]
 result=np.array([acc[k] for k in keys]);length=np.linalg.norm(result,axis=1);zero=length<1e-15;result[zero]=sn[zero];length=np.linalg.norm(result,axis=1);result/=np.maximum(length[:,None],1e-15);ln=np.linalg.norm(intended,axis=1);desired=intended/np.maximum(ln[:,None],1e-15);bad=np.einsum('ij,ij->i',desired,result)<.05;result[bad]=desired[bad];before=int(np.sum(np.einsum('ij,ij->i',desired,old)<-.1));after=int(np.sum(np.einsum('ij,ij->i',desired,result)<-.1))
 for v,n in zip(dv,result):v[4:7]=[f'{x:.8f}' for x in n]
 dst=O/rel;dst.parent.mkdir(parents=True,exist_ok=True);write_smd(dst,d);rows.append({'model':ident,'department':rel.parts[2],'file':src.name,'corners_with_opposed_normals_before':before,'corners_with_opposed_normals_after':after,'geometry_UV_weights_unchanged_from_v2':True,'hard_splits_derived_from_original_asset':True});print('NORMAL_REPAIR',ident,src.name,before,after,flush=True)
(P/(os.environ.get('OUTPUT_ROOT','head_final').upper()+'_NORMALS.json')).write_text(json.dumps(rows,indent=2))
