from pathlib import Path
import sys,json,hashlib,zipfile,collections,numpy as np,re
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix01');B=R/'baseline';K=R/'candidate';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,weights
j=json.loads((P/'BUILD_REPORT.json').read_text());expected={x['path'] for x in j['changes']};expected|={'MODELS.json'}|{f'modelsrc/{x}/party/BODYGROUPS.json' for x in [p.name for p in (B/'modelsrc').iterdir()]}
changed=[];unchanged=0
with zipfile.ZipFile(R/'baseline.zip') as z:
 for p in sorted(K.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(K).as_posix();old=B/rel;assert old.exists(),rel
  if p.stat().st_ino==old.stat().st_ino:unchanged+=1;continue
  a=p.read_bytes();b=old.read_bytes()
  if a==b:unchanged+=1;continue
  assert rel in expected,rel
  assert z.read(rel)==b,('BASELINE_CHANGED',rel)
  row={'file':rel,'sha256':hashlib.sha256(a).hexdigest(),'baseline_sha256':hashlib.sha256(b).hexdigest()}
  if p.suffix=='.smd':
   d=read_smd(p);orig=read_smd(old);assert d['nodes']==orig['nodes'] and d['frames']==orig['frames']
   if p.name in ['upper_long.smd','upper_short.smd','finish_A.smd','finish_B.smd']:
    assert len(d['triangles'])==len(orig['triangles'])-44
    it=iter(orig['triangles']);assert all(any(t==s for s in it) for t in d['triangles']);row['all_surviving_triangle_rows_exact']=True
   else:
    assert len(d['triangles'])==len(orig['triangles'])
    for (m,vs),(n,ws) in zip(d['triangles'],orig['triangles']):
     assert m==n
     for v,w in zip(vs,ws):assert v[7:9]==w[7:9]
   a=np.array([[list(map(float,v[1:4])) for v in vs] for m,vs in d['triangles']]);areas=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);row['near_zero_triangles']=int(sum(areas<1e-10));assert np.isfinite(a).all()
   row['weight_sum_max_error']=max(abs(sum(w for i,w in weights(v))-1) for m,vs in d['triangles'] for v in vs);assert row['weight_sum_max_error']<2e-6
   row['triangles']=len(a)
  changed.append(row)
models=json.loads((K/'MODELS.json').read_text());oldmodels=json.loads((B/'MODELS.json').read_text());assert len(models)==len(oldmodels)==70
for m,old in zip(models,oldmodels):
 assert m['qc']==old['qc'];assert [(g['name'],len(g['states'])) for g in m['bodygroups']]==[(g['name'],len(g['states'])) for g in old['bodygroups']]
 for g,og in zip(m['bodygroups'],old['bodygroups']):
  if m['department']=='party' and g['name']=='armband':assert [s['file'] for s in g['states']]==['band2.smd','band2.smd',None]
  else:assert g==og
(P/'VALIDATION.json').write_text(json.dumps({'status':'PARTIAL_FIX_SOURCE_CHECKED_NOT_ALL_USER_ITEMS_COMPLETED','baseline_changed_files_compared_to_original_archive':True,'changed_files':changed,'unchanged_files':unchanged,'bodygroup_order_counts_and_non_party_band_indices_unchanged':True,'models':len(models),'epaulettes_replacement_done':False,'female_army_done':False,'all_models_and_all_glasses_styles_visually_approved':False,'native_gmod_tested':False},indent=2));print('SCOPE_AND_SOURCE_VALIDATED',len(changed),unchanged,flush=True)
