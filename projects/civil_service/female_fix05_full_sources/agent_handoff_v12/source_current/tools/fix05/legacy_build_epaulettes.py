"""Replace native female shoulderboards with actual project rank geometry.
Retain original per-character state matrix/order and blank states; no 17-grade expansion.
"""
# FIX05 opt-in: complete per-owner 00..16 fits; legacy behavior below is unchanged.
import sys as _fix05_sys, os as _fix05_os
if "--female-fix05" in _fix05_sys.argv:
 from pathlib import Path as _Fix05Path
 import runpy as _fix05_runpy
 _fix05_os.environ["FAMILIES"] = "fg"
 _fix05_runpy.run_path(str(_Fix05Path(__file__).resolve().parent.parent / "female_fix05" / "build_ranks_full.py"), run_name="__main__")
 raise SystemExit(0)

from pathlib import Path
import sys,os,shutil,json,re,collections,copy,hashlib
import numpy as np
from mathutils import Vector
from mathutils.bvhtree import BVHTree
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix02');B=Path('/var/tmp/gr_uniform_fix01/candidate');K=R/'kit'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,header,weights
if not K.exists():shutil.copytree(B,K,copy_function=os.link)

def put(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_text(s)
def save(p,d):
 ls=header(d)+['triangles']
 for m,vs in d['triangles']:ls+=[m]+[' '.join(v) for v in vs]
 put(p,'\n'.join(ls+['end'])+'\n')
def points(d,side):return np.unique(np.array([list(map(float,v[1:4])) for m,vs in d['triangles'] for v in vs if float(v[1])*side>0]),axis=0)
def frame(a,side):
 c=a.mean(0);_,_,vv=np.linalg.svd(a-c,full_matrices=False);L=vv[0];L*=1 if L[0]*side>0 else -1;W=vv[1];W*=1 if W[1]>0 else -1;N=np.cross(L,W);N*=1 if N[2]>0 else -1;W=np.cross(N,L);M=np.stack([L,W,N],axis=1);local=(a-c)@M;c+=M@((local.min(0)+local.max(0))/2);local=(a-c)@M;return c,M,np.ptp(local,axis=0)
def bvh(d,side):
 tris=[vs for m,vs in d['triangles'] if np.mean([float(v[1])*side for v in vs])>2.8];verts=[tuple(map(float,v[1:4])) for vs in tris for v in vs];return BVHTree.FromPolygons(verts,[tuple(range(i,i+3)) for i in range(0,len(verts),3)],all_triangles=True),tris

def skin(tr,hit):
 a,b,c=np.array([list(map(float,v[1:4])) for v in tr]);ab=b-a;ac=c-a;h=hit-a;den=np.dot(ab,ab)*np.dot(ac,ac)-np.dot(ab,ac)**2
 v1=(np.dot(ac,ac)*np.dot(h,ab)-np.dot(ab,ac)*np.dot(h,ac))/den if abs(den)>1e-12 else 0;v2=(np.dot(ab,ab)*np.dot(h,ac)-np.dot(ab,ac)*np.dot(h,ab))/den if abs(den)>1e-12 else 0;ww=np.maximum([1-v1-v2,v1,v2],0);ww/=sum(ww);out=collections.defaultdict(float)
 for t,v in zip(ww,tr):
  for i,w in weights(v):out[i]+=t*w
 out=sorted(out.items(),key=lambda a:-a[1])[:3];total=sum(w for i,w in out);return [(i,w/total) for i,w in out]
project={dep:{i:read_smd(B/'modelsrc/male_04'/dep/f'rank_{i:02d}.smd') for i in range(7)} for dep in ['fg','orpo','gestapo','komitet']}
source=project['fg'][0];sourceframe={s:frame(points(source,s),s) for s in [-1,1]};sourcebvh={s:bvh(source,s)[0] for s in [-1,1]}
models=json.loads((B/'MODELS.json').read_text());reports=[]
for ident in sorted({m['model'] for m in models if m['model'].startswith('female')}):
 upper=read_smd(B/'modelsrc'/ident/'fg/upper_long.smd');native=read_smd(B/'modelsrc'/ident/'fg/rank_approved_V04_blank.smd');targetframe={s:frame(points(native,s),s) for s in [-1,1]};targetbvh={s:bvh(upper,s) for s in [-1,1]};cache={};fitstats={s:{'rays_missed':0,'samples':0,'max_device_height':0} for s in [-1,1]}
 for grade in range(7):
  ds=project['fg'][grade];out=copy.deepcopy(upper);out['triangles']=copy.deepcopy(ds['triangles'])
  for mat,vs in out['triangles']:
   for v in vs:
    key=tuple(v[1:4]);side=1 if float(v[1])>0 else -1
    if key not in cache:
     p=np.array(list(map(float,v[1:4])));c,M,ext=sourceframe[side];tc,TM,te=targetframe[side];local=(p-c)@M;sc=np.array([np.clip(te[0]/ext[0],.65,1.05),np.clip(te[1]/ext[1],.85,1.12),1.]);flat=c+M@np.array([local[0],local[1],0]);sh,_,_,_=sourcebvh[side].ray_cast(Vector(flat-M[:,2]*4),Vector(M[:,2]),8)
     floor=float(np.dot(np.array(sh)-c,M[:,2])) if sh is not None else -.12;height=max(0,local[2]-floor);fitstats[side]['max_device_height']=max(fitstats[side]['max_device_height'],height)
     base=tc+TM@np.array([local[0]*sc[0],local[1]*sc[1],0]);tb,tris=targetbvh[side];hit,no,ix,dist=tb.ray_cast(Vector(base+TM[:,2]*5),Vector(-TM[:,2]),10);fitstats[side]['samples']+=1
     if hit is None:
      hit,no,ix,dist=tb.find_nearest(Vector(base));fitstats[side]['rays_missed']+=1
     hit=np.array(hit);new=base+TM[:,2]*(float(np.dot(hit-base,TM[:,2]))+.065+height*.9);ws=skin(tris[ix],hit);cache[key]=(new,ws,TM@np.diag(1/sc)@M.T)
    new,ws,NM=cache[key];no=NM@np.array(list(map(float,v[4:7])));no/=max(np.linalg.norm(no),1e-10);v[0]=str(ws[0][0]);v[1:7]=[f'{x:.6f}' for x in (*new,*no)];v[9:]=[str(len(ws))]+[t for i,w in ws for t in [str(i),f'{w:.8f}']]
  for dep in ['fg','orpo','gestapo','komitet']:
   donor=project[dep][grade];assert len(donor['triangles'])==len(out['triangles'])
   dd=copy.deepcopy(out);dd['triangles']=[(dm,vs) for (dm,dvs),(m,vs) in zip(donor['triangles'],out['triangles'])];save(K/'modelsrc'/ident/dep/f'project_f_rank_{grade:02d}.smd',dd)
 for m in models:
  if m['model']!=ident or m['department']=='party':continue
  folder=K/Path(m['qc']).parent;group=next(g for g in m['bodygroups'] if g['name']=='Epaulettes');q=K/m['qc'];text=q.read_text();mapping=[]
  for st in group['states']:
   old=st['file']
   if old is None:continue
   grade=int(re.search(r'epaulette_(\d+)',old)[1]) if old.startswith('native_') else 0;assert grade in range(7),old
   new=f'project_f_rank_{grade:02d}.smd';text=text.replace('studio "'+old+'"','studio "'+new+'"');st['file']=new;st['label']=f'project_geometry_grade_{grade:02d}_retained_female_slot_{st["index"]}';mapping.append({'slot':st['index'],'old':old,'new':new,'project_library_grade':grade})
  donor_qc=next((B/'modelsrc/male_04'/m['department']).glob('*.qc'));extra_cds=[c for c in re.findall(r'\$cdmaterials\s+"([^"]+)"',donor_qc.read_text()) if '/v35/h/m04/' in c]
  for cd in extra_cds:
   if '$cdmaterials "'+cd+'"' not in text:text+='\n$cdmaterials "'+cd+'"\n'
  put(q,text);put(folder/'BODYGROUPS.json',json.dumps(m,ensure_ascii=False,indent=2));reports.append({'model':ident,'department':m['department'],'state_mapping':mapping,'fit':fitstats,'original_group_order_and_state_count_preserved':True})
 print('PROJECT_FEMALE_EPAULETTES',ident,fitstats,flush=True)
put(K/'MODELS.json',json.dumps(models,ensure_ascii=False,indent=2));(P/'EPAULETTES_BUILD.json').write_text(json.dumps({'status':'PROJECT_GEOMETRY_FITTED_PENDING_RENDERED_REVIEW','mapping_policy':'Existing female grade asset ordinals 0..6 select the same numbered project library geometry, retaining every original female slot and blank. This replaces native sci-fi artwork with project designs; not a claim that sci-fi chevrons and project names are historically equivalent. No new female grade slots or 17-grade male expansion.','source':'actual rank_00..06.smd from immutable published male_04 departmental project library','reports':reports,'native_tested':False},ensure_ascii=False,indent=2))
