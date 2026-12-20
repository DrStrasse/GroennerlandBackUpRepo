from pathlib import Path
import json,re,collections,sys,hashlib
P=Path(__file__).resolve().parent;K=Path('/var/tmp/gr_female_fix05/candidate');B=K.parent/'baseline_FIX04';mods=json.loads((K/'MODELS.json').read_text())
matroot=K/'addon/materials';registry={p.relative_to(matroot).as_posix().lower():p for p in matroot.rglob('*.vmt')};cache={};pre=[];targets=set()
for m in mods:
 qc=K/m['qc'];text=qc.read_text();modelname=re.search(r'\$modelname\s+"([^"]+)"',text)[1];assert modelname==m['mdl'] and modelname not in targets;targets.add(modelname)
 actual=[(name,[a or None for a,b in re.findall(r'\bstudio\s+"([^"\n]+)"|\b(blank)\b',body)]) for name,body in re.findall(r'\$bodygroup\s+"([^"]+)"\s*\{([^{}]*)\}',text,re.S)]
 assert actual==[(g['name'],[s['file'] for s in g['states']]) for g in m['bodygroups']],qc
 inputs=[];materials=set();physics={s.replace('\\','/') for s in re.findall(r'\$collision(?:joints|model)\s+"([^"]+)"',text)}
 for name in sorted(set(re.findall(r'"([^"\n]+\.(?:smd|vta))"',text,re.I))):
  f=(qc.parent/name.replace('\\','/')).resolve();assert f.is_relative_to(K.resolve()) and f.is_file(),(qc,name);inputs.append(f.relative_to(K).as_posix())
  if f.suffix.lower()=='.smd' and name.replace('\\','/') not in physics:
   if f not in cache:
    lines=f.read_text().splitlines();cache[f]=set()
    if 'triangles' in lines:
     start=lines.index('triangles')+1;end=lines.index('end',start);cache[f]={lines[i].strip() for i in range(start,end,4)}
   materials|=cache[f]
 paths=[s.replace('\\','/').strip('/').lower() for s in re.findall(r'\$cdmaterials\s+"([^"]+)"',text)];missing=[]
 for name in materials:
  if not any((path+'/'+name+'.vmt').lower() in registry for path in paths) and (name+'.vmt').lower() not in registry:missing.append(name)
 assert not missing,(qc,missing)
 pre.append({'model':m['model'],'department':m['department'],'qc':m['qc'],'model_target':modelname,'bodygroup_count':len(actual),'material_slots_from_smd':len(materials),'referenced_local_inputs':inputs,'missing_local_inputs':[],'missing_material_definitions':[],'QC_and_catalog_states_match':True})


originals={(m['model'],m['department']):m for m in json.loads((B/'MODELS.json').read_text())};rank_rows=[];protected_explicit=0
for m in mods:
 old=originals[m['model'],m['department']];qdir=Path(m['qc']).parent;dep=m['department'];ident=m['model'];assert [g['name'] for g in m['bodygroups']]==[g['name'] for g in old['bodygroups']]
 for gn in ['Ribbons','hands','Tunic','glasses','belt','holster','armband','Headset']:
  ng=next((g for g in m['bodygroups'] if g['name']==gn),None);og=next((g for g in old['bodygroups'] if g['name']==gn),None);assert ng==og,(ident,dep,gn)
 hw=next(g for g in m['bodygroups'] if g['name']=='headwear');assert [st['file'] for st in hw['states']]==[None,'hat_peaked.smd','hat_cap.smd','hat_beret.smd','hat_peaked_hair.smd','hat_cap_hair.smd','hat_beret_hair.smd']
 cg=next(g for g in m['bodygroups'] if g['name']=='Collar');assert len(cg['states'])==1 and cg['states'][0]['file'] is None
 assert not (K/qdir/'native_f_collar_badges.smd').exists()
 ep=next(g for g in m['bodygroups'] if g['name']=='Epaulettes')
 if dep=='party':assert len(ep['states'])==1 and ep['states'][0]['file'] is None
 else:
  assert [s['file'] for s in ep['states']]==[f'project_f_rank_{i:02d}.smd' for i in range(17)]+[None,'rank_approved_V04_blank.smd'];hh=[]
  for grade in range(17):
   p=K/qdir/f'project_f_rank_{grade:02d}.smd';lines=p.read_text().splitlines();a=lines.index('triangles')+1;b=lines.index('end',a);h=hashlib.sha256()
   for j in range(a,b,4):
    for v in lines[j+1:j+4]:h.update((' '.join(v.split()[1:9])+'\n').encode())
   hh.append(h.hexdigest())
  assert len(set(hh))==17,(ident,dep,'rank geometry duplicates');rank_rows.append({'model':ident,'department':dep,'distinct_geometry_normal_UV_fingerprints':17,'fingerprints_00_16':hh})
 if dep=='army':assert all(st['file'] is None for g in m['bodygroups'] if g['name']=='armband' for st in g['states'])
 for fn in ['upper_long.smd','../common/head.smd','../common/holster_A.smd','../common/holster_B.smd','../common/holster_C.smd','rank_approved_V04_blank.smd']:
  if (B/qdir/fn).exists():assert (K/qdir/fn).read_bytes()==(B/qdir/fn).read_bytes(),('PROTECTED',ident,dep,fn);protected_explicit+=1
 for st in next(g for g in old['bodygroups'] if g['name']=='Pants')['states']:
  a=(B/qdir/st['file']).read_text();b=(K/qdir/st['file']).read_text()
  if st['index']<2:
   for mat in ['u_9888d9e716ad91b7','skirt','skirt_black']:a=a.replace('\n'+mat+'\n','\n'+ident+'_matte\n')
  assert a==b,('LEG_OR_PANTS_DRIFT',ident,dep,st['file']);protected_explicit+=1
 for g in old['bodygroups']:
  if g['name'] in ['Hair','Ribbons','hands','glasses','Headset','holster','armband']:
   for st in g['states']:
    if st['file']:assert (K/qdir/st['file']).read_bytes()==(B/qdir/st['file']).read_bytes(),(ident,dep,g['name'],st['file']);protected_explicit+=1
# Global protection: no baseline asset beyond the scoped edited meshes and metadata may drift.
allowed={'MODELS.json','BODYGROUPS_ALL.csv','README.md','KNOWN_LIMITATIONS.md','COMPILE_DRY_RUN.txt','FILES_SHA256.json','BODYGROUPS.json','INDEX.md','PACKAGE_PREFLIGHT.json','hat_peaked.smd','hat_cap.smd','hat_beret.smd','belt.smd'};protected=0;deleted=[];changed=[]
for row in json.loads((B/'FILES_SHA256.json').read_text())['files']:
 rel=row['file'];p=K/rel;old=B/rel;name=p.name
 scoped=rel in {m['qc'] for m in mods} or name in allowed or name.startswith('project_f_rank_') or name.startswith('native_f_skirt_') or name=='native_f_collar_badges.smd'
 if not p.exists() and rel.startswith('review/'):
  historical=K/'review/history_fix04'/Path(rel).name
  assert historical.is_file() and hashlib.sha256(historical.read_bytes()).hexdigest()==row['sha256'],('HISTORICAL_REVIEW_DRIFT',rel)
  protected+=1;continue
 if not p.exists():assert name=='native_f_collar_badges.smd',('UNEXPECTED_DELETION',rel);deleted.append(rel);continue
 if scoped:
  if p.stat().st_ino!=old.stat().st_ino and hashlib.sha256(p.read_bytes()).hexdigest()!=row['sha256']:changed.append(rel)
 else:
  assert hashlib.sha256(p.read_bytes()).hexdigest()==row['sha256'],('UNAUTHORIZED_BASELINE_CHANGE',rel);protected+=1
assert len(deleted)==55
# The body multipliers/presets must match the ACTUAL final group state counts.
migrations=json.loads((K/'FIX05_BODY_MIGRATION.json').read_text());presets=json.loads((K/'FIX05_PRESETS.json').read_text())
for m,mg,ps in zip(mods,migrations,presets):
 mul=1;mult={}
 for g,r in zip(m['bodygroups'],mg['groups']):assert r['FIX05_body_multiplier']==mul and r['FIX05_states']==len(g['states']);mult[g['name']]=mul;mul*=len(g['states'])
 assert mul==m['raw_independent_combinations']<2**31
 for pp in ps['presets']:assert pp['body']==sum(mult[k]*v for k,v in pp['states'].items())
report={'status':'FULL_SOURCE_STRUCTURE_PATHS_DISTINCT_RANKS_AND_PROTECTED_ASSETS_PASS_NATIVE_UNPASSED','models':len(pre),'unique_modelnames':len(targets),'nonparty_models_with17actual_distinct_rank_geometries':len(rank_rows),'Party_blank_only_models':11,'collar_badge_files_deleted':len(deleted),'rank_09_12_symbol_restoration_explicitly_disclosed':'RANK_STAR_DETAIL_RESTORATION.json','max_material_slots':max(r['material_slots_from_smd'] for r in pre),'models_above_old_32_slot_limit':sum(r['material_slots_from_smd']>32 for r in pre),'target_compiler_limit_acceptance':False,'protected_baseline_files_verified':protected,'extra_explicit_protection_checks':protected_explicit,'owner_holsters_unchanged':True,'FIX04_bands_unchanged_and_Army_no_band':True,'native_compiled':False,'GMod_tested':False,'headwear_states_per_QC':7,'real_additional_hat_mesh_files':198,'headwear_visual_acceptance':'REVIEW_PENDING','rank_motion_acceptance':'FAILED_OPEN_BLOCKER','old_saved_numeric_body_values_incompatible':True,'rank_details':rank_rows,'models_detail':pre}
(P/'FINAL_SOURCE_PREFLIGHT.json').write_text(json.dumps(report,indent=2));print('FULL_SOURCE_PREFLIGHT_PASS',len(pre),'models',len(rank_rows),'rank families','max materials',report['max_material_slots'],'protected',protected,flush=True)
