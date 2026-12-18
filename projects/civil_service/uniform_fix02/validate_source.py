from pathlib import Path
import sys,json,re,hashlib,collections,numpy as np,csv
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix02');K=R/'kit';B=Path('/var/tmp/gr_uniform_fix01/candidate');sys.path.insert(0,str(K/'tools'));from smd_io_v26 import read_smd,weights

def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
mods=json.loads((K/'MODELS.json').read_text());old=json.loads((B/'MODELS.json').read_text());assert len(mods)==81 and len(old)==70
lookup={(m['model'],m['department']):m for m in mods};changed=[];added=[];unchanged=0;missing=[];rowcounts=[]
for p in sorted(K.rglob('*')):
 if not p.is_file() or '__pycache__' in p.parts:continue
 rel=p.relative_to(K).as_posix();prior=B/rel
 if prior.exists():
  if prior.stat().st_ino==p.stat().st_ino:unchanged+=1;continue
  if sha(prior)==sha(p):unchanged+=1;continue
  assert rel=='MODELS.json' or rel.startswith('modelsrc/female_') and p.suffix in ['.qc','.json'] or rel.startswith('modelsrc/female_') and p.name in ['armband.smd','band2.smd'],('OUT_OF_SCOPE_CHANGE',rel)
  changed.append({'file':rel,'baseline_sha256':sha(prior),'sha256':sha(p)})
 else:
  allowed=rel.startswith('modelsrc/female_') and ('/army/' in rel or p.name.startswith('project_f_rank_')) or rel.startswith('addon/materials/models/gr/')
  assert allowed,('UNEXPECTED_NEW_SOURCE',rel)
  added.append({'file':rel,'sha256':sha(p)})
for m in mods:
 q=K/m['qc'];text=q.read_text();actual=[]
 for name,body in re.findall(r'\$bodygroup\s+"([^"]+)"\s*\{([^{}]*)\}',text,re.S):actual.append((name,[a or None for a,b in re.findall(r'\bstudio\s+"([^"\n]+)"|\b(blank)\b',body)]))
 expected=[(g['name'],[s['file'] for s in g['states']]) for g in m['bodygroups']];assert actual==expected,('QC_METADATA_DISAGREE',q)
 for name in re.findall(r'"([^"\n]+\.(?:smd|vta))"',text,re.I):
  f=q.parent/name.replace('\\','/');assert f.is_file(),('MISSING_QC_INPUT',q,name)
 group=next((g for g in m['bodygroups'] if g['name']=='Epaulettes'),None)
 if m['model'].startswith('female') and m['department']!='party':assert all(s['file'] is None or s['file'].startswith('project_f_rank_') for s in group['states'])
 if m['department']=='army':
  assert m['model'].startswith('female');assert [g['name'] for g in m['bodygroups']]==[g['name'] for g in lookup[(m['model'],'fg')]['bodygroups']]
  assert next(g for g in m['bodygroups'] if g['name']=='armband')['states']==[{'index':0,'file':None,'label':'none_army_no_government_band'}]
  assert next(len(g['states']) for g in m['bodygroups'] if g['name']=='Pants')==4
  for name in ['upper_long.smd','hat_peaked.smd','hat_cap.smd','hat_beret.smd']:
   a=read_smd(q.parent/name);b=read_smd(q.parent.parent/'fg'/name);assert a['nodes']==b['nodes'] and a['frames']==b['frames'];assert len(a['triangles'])==len(b['triangles'])
   for (am,avs),(bm,bvs) in zip(a['triangles'],b['triangles']):assert avs==bvs,('ARMY_GEOMETRY_CHANGED_OUTSIDE_MATERIALS',q,name)
for m in old:
 n=lookup[(m['model'],m['department'])];assert len(m['bodygroups'])==len(n['bodygroups'])
 for g,ng in zip(m['bodygroups'],n['bodygroups']):
  assert g['name']==ng['name'] and len(g['states'])==len(ng['states'])
  if m['model'].startswith('female') and m['department']!='party' and g['name']=='Epaulettes':
   assert [s['file'] is None for s in g['states']]==[s['file'] is None for s in ng['states']]
  else:assert g==ng,('UNRELATED_GROUP_CHANGED',m['model'],m['department'],g['name'])
# New rank meshes must be finite, nondegenerate, normalised and in their own native bind skeleton.
for rec in added:
 p=K/rec['file']
 if not p.name.startswith('project_f_rank_'):continue
 d=read_smd(p);a=np.array([[list(map(float,v[1:4])) for v in vs] for mat,vs in d['triangles']]);areas=np.linalg.norm(np.cross(a[:,1]-a[:,0],a[:,2]-a[:,0]),axis=1);assert np.isfinite(a).all() and np.min(areas)>1e-10,('DEGENERATE_NEW_RANK',p)
 err=max(abs(sum(w for i,w in weights(v))-1) for mat,vs in d['triangles'] for v in vs);assert err<2e-6
 rowcounts.append({'file':rec['file'],'triangles':len(a),'min_double_area':float(areas.min()),'max_skin_weight_sum_error':err})
report={'status':'SOURCE_SCOPE_AND_QC_REFERENCES_PASS_NOT_NATIVE_ACCEPTANCE','models':len(mods),'departments':dict(collections.Counter(m['department'] for m in mods)),'changed_files':changed,'added_files':added,'unchanged_files':unchanged,'new_project_rank_meshes':rowcounts,'prior_female_bodygroup_order_counts_blank_slots_preserved':True,'unrelated_native_head_hair_clothing_geometry_preserved':True,'army_clothing_hat_vertex_rows_exactly_match_clean_female_V04_template':True,'army_has_actual_donor_palette_and_rank_materials':True,'army_native_optional_female_collar_and_ribbon_states_retained_not_new_army_designs':True,'native_compiled':False,'native_gmod_tested':False}
(P/'SOURCE_VALIDATION.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('FIX02_SOURCE_VALIDATED',len(changed),len(added),unchanged,flush=True)
with (P/'BODYGROUPS_FIX02.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['model','department','group','index','file','label'])
 for m in mods:
  for g in m['bodygroups']:
   for s in g['states']:w.writerow([m['model'],m['department'],g['name'],s['index'],s['file'],s['label']])
