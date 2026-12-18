"""Strict scope and source geometry checks against exact FIX03 checkpoint.
Source QA is not visual acceptance or an in-engine animation test.
"""
from pathlib import Path
import json,hashlib,sys,collections,math,re
import numpy as np
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_uniform_fix03/kit');K=Path('/var/tmp/gr_uniform_fix04/kit');sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,weights
sys.path.insert(0,str(P.parent/'uniform_fix02'));from skinning import world
models=['female_01','female_02','female_03','female_04','female_06','female_07','female_fang','female_hawke','female_rochelle','female_wraith','female_zoey'];deps=['fg','orpo','gestapo','komitet','party']
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
expected=set();meshes=[]
for model in models:
 for dep in deps:
  folder=K/'modelsrc'/model/dep;file=folder/('band2.smd' if dep=='party' else 'armband.smd');rel=file.relative_to(K).as_posix();d=read_smd(file);base=read_smd(B/rel);assert d['nodes']==base['nodes'] and d['frames']==base['frames'];assert len(d['triangles'])==20992
  edges=collections.Counter();normbad=0;weightbad=0;wsumerr=0;area=1e99;outward=0
  points=[];w=world(d);origin=w['ValveBiped.Bip01_R_UpperArm'][:3,3];axis=w['ValveBiped.Bip01_R_Forearm'][:3,3]-origin;axis/=np.linalg.norm(axis)
  allpos=[]
  for mat,tr in d['triangles']:
   assert mat=='band_f_'+dep
   pos=np.array([list(map(float,v[1:4])) for v in tr]);assert np.isfinite(pos).all();area=min(area,float(np.linalg.norm(np.cross(pos[1]-pos[0],pos[2]-pos[0]))));ids=[tuple(v[1:4]) for v in tr];allpos.extend(ids)
   for i,j in [(0,1),(1,2),(2,0)]:edges[tuple(sorted((ids[i],ids[j])))]+=1
   for v in tr:
    n=np.array(list(map(float,v[4:7])));uv=np.array(list(map(float,v[7:9])));assert np.isfinite(n).all() and np.isfinite(uv).all();normbad+=abs(np.linalg.norm(n)-1)>1e-5
    sk=weights(v);assert 1<=len(sk)<=3 and all(bid in d['nodes'] and ww>=0 and math.isfinite(ww) for bid,ww in sk);wsumerr=max(wsumerr,abs(sum(ww for bid,ww in sk)-1))
  assert all(c==2 for c in edges.values()),(model,dep,'open/nonmanifold rim');assert area>1e-9 and normbad==0 and wsumerr<1e-6
  # Physically welded silhouette despite duplicated SMD vertices. Each island seam
  # uses equal XYZ/weights; UV wraps only on the inner rear circumference.
  bypos={}
  for mat,tr in d['triangles']:
   for v in tr:
    key=tuple(v[1:4]);sk=tuple(v[9:]);assert key not in bypos or bypos[key]==sk;bypos[key]=sk
  assert len(bypos)==10496
  qc=next(folder.glob('*.qc'));qrel=qc.relative_to(K).as_posix();assert qc.read_text()==(B/qrel).read_text()+'\n$cdmaterials "models/gr/uniform_fix04/female_bands/"\n'
  expected|={rel,qrel};meshes.append({'model':model,'department':dep,'triangles':20992,'welded_vertices':len(bypos),'boundary_edges':0,'nonmanifold_edges':0,'minimum_twice_triangle_area':area,'max_skin_weight_sum_error':wsumerr,'bind_skeleton_unchanged':True,'seam_weights_identical':True,'finite_unit_normals':True})
for dep in deps:
 for ext in ['.vmt','.vtf']:expected.add('addon/materials/models/gr/uniform_fix04/female_bands/band_f_'+dep+ext)
changed=[];added=[];same=0
for p in sorted(K.rglob('*')):
 if not p.is_file() or '__pycache__' in p.parts:continue
 rel=p.relative_to(K).as_posix();old=B/rel
 if old.exists() and (old.stat().st_ino==p.stat().st_ino or sha(old)==sha(p)):same+=1;continue
 assert rel in expected,('UNREQUESTED_FILE_CHANGE',rel)
 rec={'file':rel,'bytes':p.stat().st_size,'sha256':sha(p),'baseline_sha256':sha(old) if old.exists() else None};(changed if old.exists() else added).append(rec)
assert len(changed)==110 and len(added)==10,(len(changed),len(added));assert not any(not (K/p.relative_to(B)).exists() for p in B.rglob('*') if p.is_file() and '__pycache__' not in p.parts)
# Verify unchanged FIX03 baseline directly against persisted patch hashes, not
# merely shared inode equality, to detect accidental writes through hardlinks.
import zipfile
with zipfile.ZipFile(P.parent/'uniform_fix03/FIX03_FEMALE_PRINT_SOURCE_CANDIDATE.zip') as z:
 for row in json.loads(z.read('PATCH_MANIFEST.json'))['files']:assert sha(B/row['file'])==row['sha256'],('BASELINE_MUTATED',row['file'])
report={'status':'FEMALE_BAND_RIM_SCOPE_AND_MESH_PASS_NOT_NATIVE_ACCEPTANCE','baseline_commit':'012f28de040edce26f77319bd85e8fd361a4c1e3','changed_files':changed,'added_files':added,'unchanged_files':same,'mesh_checks':meshes,'baseline_FIX03_patch_payloads_unchanged':True,'male_sources_and_all_clothing_glasses_epaulettes_bodygroups_unchanged':True,'only55_female_band_meshes55_QC_material_paths10_new_material_files_changed':True,'native_tested':False,'user_requirement_closed':False}
(P/'VALIDATION.json').write_text(json.dumps(report,indent=2));print('FIX04_SCOPE_AND_GEOMETRY_PASS',len(changed),len(added),same,flush=True)
