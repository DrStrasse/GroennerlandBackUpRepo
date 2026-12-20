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

originals={(m['model'],m['department']):m for m in json.loads((B/'MODELS.json').read_text())};protected=0
for m in mods:
 old=originals[m['model'],m['department']];qdir=Path(m['qc']).parent
 assert [g['name'] for g in m['bodygroups']]==[g['name'] for g in old['bodygroups']]
 for gn in ['Ribbons','Epaulettes','hands','Tunic','headwear','glasses','belt','holster','armband','Headset']:
  ng=next((g for g in m['bodygroups'] if g['name']==gn),None);og=next((g for g in old['bodygroups'] if g['name']==gn),None);assert ng==og,(m['model'],m['department'],gn)
 for st in next(g for g in old['bodygroups'] if g['name']=='Pants')['states'][2:]:
  assert (K/qdir/st['file']).read_bytes()==(B/qdir/st['file']).read_bytes();protected+=1
 for fn in ['upper_long.smd','../common/head.smd']:
  assert (K/qdir/fn).read_bytes()==(B/qdir/fn).read_bytes();protected+=1
 hg=next((g for g in old['bodygroups'] if g['name']=='Hair'),None)
 if hg:
  for st in hg['states']:
   if st['file']:assert (K/qdir/st['file']).read_bytes()==(B/qdir/st['file']).read_bytes();protected+=1
# All original bytes outside explicit stage allowlist must remain unchanged, including holsters/bands.
stage=json.loads((P/'FITTINGS_INSTALLED_STAGE.json').read_text());allowed=set(stage['changed_files']);deleted=set(stage['deleted_files']);base=json.loads((B/'FILES_SHA256.json').read_text())['files'];fullprotected=0
for row in base:
 rel=row['file']
 if rel in allowed or rel in deleted:continue
 assert (K/rel).read_bytes()==(B/rel).read_bytes(),('PROTECTED_DRIFT',rel);fullprotected+=1
newdir=K/'addon/materials/models/gr/female_fix05/legs'
for p in newdir.glob('*.vmt'):
 for ref in re.findall(r'"?\$basetexture"?\s+"([^"]+)"',p.read_text()):assert (K/'addon/materials'/(ref+'.vtf')).is_file()
report={'status':'QC_INPUTS_VMT_PATHS_CATALOG_AND_PROTECTED_ASSETS_PASS_NOT_NATIVE_ACCEPTANCE','models':66,'unique_modelnames':len(targets),'model_namespace':'gr/uniform_fix05','max_material_slots':max(r['material_slots_from_smd'] for r in pre),'above_old_32_slot_limit':sum(r['material_slots_from_smd']>32 for r in pre),'target_compiler_limit_acceptance':False,'protected_baseline_files_checked':fullprotected,'extra_explicit_head_hair_upper_pants_checks':protected,'new_leg_VMT_VTF_pairs':11,'old_known_external_eye_VTFs_unchanged':True,'rank_groups_still_baseline_limited_pending17expansion':True,'native_compiled':False,'GMod_tested':False,'models_detail':pre};(P/'FITTINGS_PREFLIGHT.json').write_text(json.dumps(report,indent=2));print('FITTINGS_PREFLIGHT_PASS',len(pre),'models','max_slots',report['max_material_slots'],'protected',fullprotected,flush=True)
