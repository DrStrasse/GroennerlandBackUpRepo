"""Read-only independent scope, skeleton and QC preservation audit for overlay.
Does not invoke authoring scripts, does not count lint as engine compilation.
"""
from pathlib import Path
import re,json,hashlib,sys,collections,gc,ctypes
import numpy as np
sys.path.insert(0,str(Path(__file__).parent));from v35_final_common import *
from qc_order_v35 import units,CATEGORIES,ORDER,bodypart_order
from smd_io_v26 import read_smd

def header(p):
 text=p.read_text();return text.split('\ntriangles\n')[0]
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def check():
 reports=[];qcs=[];smdcount=0;newcount=0
 for p in sorted(WORK.rglob('*.smd')):
  rel=p.relative_to(WORK).as_posix();old=BASE/rel;m=Asset(rel);assert np.isfinite(m.pos).all();assert np.isfinite(m.W).all();assert np.all(m.W>=0);assert np.max(np.abs(m.W.sum(1)-1))<2e-6;assert np.max((m.W>1e-7).sum(1))<=3
  norms=np.array([list(map(float,v[4:7])) for v in m.tokens]);assert np.isfinite(norms).all();assert np.max(np.abs(np.linalg.norm(norms,axis=1)-1))<.002
  if not old.exists():
   assert p.name=='holster.smd';assert header(p)==header(BASE/rel.replace('holster.smd','body.smd'));newcount+=1;del m;gc.collect();ctypes.CDLL('libc.so.6').malloc_trim(0);continue
  assert header(p)==header(old),('Skeleton/header changed',rel);a=Asset(rel,True);assert len(a.tokens)==len(m.tokens);assert np.array_equal(a.tris,m.tris)
  if re.search('/rank_\d+\.smd$',rel):
   assert np.array_equal(a.W,m.W);assert np.array_equal(a.pos[:,:2],m.pos[:,:2]);assert np.all(m.pos[:,2]>=a.pos[:,2]);assert .117<m.pos[:,2].max()-a.pos[:,2].max()<.14
   assert all(x[7:]==y[7:] for x,y in zip(a.tokens,m.tokens));assert [a.lines[i-1] for i in a.lineids[::3]]==[m.lines[i-1] for i in m.lineids[::3]]
  elif '/h/' in rel:
   assert '/army/fld/' in rel and (p.name=='body.smd' or p.name.startswith('lo_'));assert np.array_equal(a.pos,m.pos);assert np.array_equal(a.W,m.W)
   for x,y in zip(a.tokens,m.tokens):assert x[:7]==y[:7] and x[9:]==y[9:]
   # Prior boot/lace geometry, UV and weights stay byte-identical.
   for i,(x,y) in enumerate(zip(a.tokens,m.tokens)):
    if p.name.startswith("lo_") and (int(float(x[7])*16),int(float(x[8])*16))!=(2,2):assert x==y,('Boot/lace regression',rel,i)
  elif p.name.endswith('_power.smd'):
   bone=a.boneids['NPCMedium-Pelvis'];lower=np.where(a.W[:,bone]>.9999)[0];assert len(lower)>500;assert all(a.tokens[i]==m.tokens[i] for i in lower),('Previous lower power regression',rel)
  smdcount+=1;del m,a,norms;gc.collect();ctypes.CDLL('libc.so.6').malloc_trim(0)
 for p in sorted(WORK.rglob('*.qc')):
  rel=p.relative_to(WORK).as_posix();a=units((BASE/rel).read_text());b=units(p.read_text());newparts=bodypart_order(b);oldparts=bodypart_order(a)
  for command,block in b:
   if command!='bodygroup':continue
   ls=block.splitlines();assert ls[1]=='{' and ls[2]=='' and ls[-2]=='' and ls[-1]=='}';assert all(re.fullmatch(r'(?:blank|studio "[^"\n]+")',s) for s in ls[3:-2])
  if '/svc/' in rel:
   assert newparts[:-1]==oldparts and newparts[-1]==('bodygroup','holster');removed=[u for u in b if not (u[0]=='bodygroup' and u[1].startswith('$bodygroup "holster"\n'))];assert removed==a
   hb=[t for c,t in b if c=='bodygroup' and t.startswith('$bodygroup "holster"\n')][0];assert hb=='$bodygroup "holster"\n{\n\nblank\nstudio "holster.smd"\n\n}\n'
  else:
   assert '/fld/' in rel;assert newparts==oldparts;removed=[u for u in b if not (u[0]=='cdmaterials' and 'models/gr/v35/h/fld/' in u[1]) and u[0]!='texturegroup'];assert removed==a
  cats=[ORDER.index(CATEGORIES[c]) for c,t in b];assert cats==sorted(cats);qcs.append(rel)
 assert smdcount==199 and newcount==12 and len(qcs)==15,(smdcount,newcount,len(qcs))
 # Existing source assets not present in overlay remain exact by construction.
 assert not list(WORK.rglob('*.vrd'));assert not list(WORK.rglob('*.vta'))
 assert len(list(WORK.rglob('*.vtf')))==1
 for p in WORK.rglob('*.smd'):
  assert not any(x in p.stem for x in ['hash','patch','payload'])
 result={'status':'PASS_SOURCE_SCOPE_AND_SKELETON_QC_ONLY','changed_existing_smd':smdcount,'new_existing_design_holsters':newcount,'qc_sets_checked':len(qcs),'qc_original_directives_unchanged':True,'existing_bodygroup_and_skin_indices_preserved':True,'nodes_parents_bind_headers_identical':True,'prior_boot_laces_and_lower_power_preserved':True,'prior_field_belts_not_modified':True,'vrd_vta_existing_vtf_unchanged':True,'native_compiler_executed':False,'game_executed':False}
 write_report('scope_audit.json',result);print(json.dumps(result,indent=2))
if __name__=='__main__':check()
