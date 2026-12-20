"""StageB: install individually fitted headwear/hair and individual matte leg materials.
Intermediate candidate ONLY. Does not claim ranks or final visual/native acceptance.
Every replacement unlinks first; FIX04 hardlinked baseline is immutable.
"""
from pathlib import Path
import json,re,hashlib,math,copy,csv,io,sys
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';K=R/'candidate';H=R/'head_trial_v3';L=R/'leg_trial';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
mods=json.loads((K/'MODELS.json').read_text());originals={(m['model'],m['department']):m for m in json.loads((B/'MODELS.json').read_text())};block=re.compile(r'\$bodygroup\s+"([^"]+)"\s*\{([^{}]*)\}',re.I)
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def groupsig(text):return [(n,[f or None for f,b in re.findall(r'\bstudio\s+"([^"\n]+)"|\b(blank)\b',body,re.I)]) for n,body in block.findall(text)]
compat=[];migration=[];presets=[];changed=[]
for m in mods:
 ident=m['model'];dep=m['department'];q=K/m['qc'];bq=B/m['qc'];original=originals[ident,dep];text=q.read_text();hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None);fitted_dept='party' if dep=='party' else 'fg';hs=H/'modelsrc'/ident/fitted_dept
 for fn in ['hat_peaked.smd','hat_cap.smd','hat_beret.smd']:
  # Never substitute FG geometry for unique PARTY peaked hat / PARTY cap UV.
  src=hs/fn;assert src.is_file(),src
  data=read_smd(src);native=read_smd(bq.parent/fn);assert len(data['triangles'])==len(native['triangles']),(ident,dep,fn)
  assert data['nodes']==native['nodes'] and data['frames']==native['frames']
  for (mat,tr),(nm,nt) in zip(data['triangles'],native['triangles']):
   for v,nv in zip(tr,nt):assert list(map(float,v[7:9]))==list(map(float,nv[7:9]))
  data['triangles']=[(nm,tr) for (mat,tr),(nm,nt) in zip(data['triangles'],native['triangles'])]
  dest=q.parent/fn
  if dest.exists():dest.unlink()
  write_smd(dest,data)
 separate=hg is not None and bool(hg['states'][0]['file'])
 if separate:
  assert len(hg['states'])==4,(ident,dep,'do not install twice')
  for hi in [1,2,3]:
   fname=f'fix05_hair_hat{hi}.smd';src=hs/fname;assert src.exists();put(q.parent/fname,src.read_bytes());hg['states'].append({'index':len(hg['states']),'file':fname,'label':f'FIX05 fitted original hairstyle for headwear {hi}; base hair unchanged'})
  nl='\r\n' if '\r\n' in text else '\n';body=nl.join(['$bodygroup "Hair"','{']+[' studio "'+s['file']+'"' if s['file'] else ' blank' for s in hg['states']]+['}']);text=block.sub(lambda h:body if h[1]=='Hair' else h[0],text)
  if m['default_recommended'].get('headwear',0)==0:m['default_recommended']['Hair']=0
 # All66 skirts: change material LABEL ONLY; retain every other source byte.
 for st in next(g for g in m['bodygroups'] if g['name']=='Pants')['states'][:2]:
  src=bq.parent/st['file'];t=src.read_text();n=t
  for oldmat in ['u_9888d9e716ad91b7','skirt','skirt_black']:n=n.replace('\n'+oldmat+'\n','\n'+ident+'_matte\n')
  assert n!=t;put(q.parent/st['file'],n)
 cd='$cdmaterials "models/gr/female_fix05/legs/"'
 if cd not in text:text=text.replace('$cdmaterials',cd+'\n$cdmaterials',1)
 oldmdl=m['mdl'];m['mdl']=f'gr/uniform_fix05/{dep}/{ident}.mdl';assert text.count(oldmdl)==1;text=text.replace(oldmdl,m['mdl']);put(q,text)
 assert groupsig(text)==[(g['name'],[s['file'] for s in g['states']]) for g in m['bodygroups']]
 assert [g['name'] for g in m['bodygroups']]==[g['name'] for g in original['bodygroups']]
 assert next(g for g in m['bodygroups'] if g['name']=='Ribbons')==next(g for g in original['bodygroups'] if g['name']=='Ribbons')
 m['raw_independent_combinations']=math.prod(len(g['states']) for g in m['bodygroups']);assert m['raw_independent_combinations']<2**31
 m['native_compiled']=False;m['fix05_stage']='HEAD_LEGS_CANDIDATE_RANK_EXPANSION_AND_FINAL_ACCEPTANCE_PENDING';put(q.parent/'BODYGROUPS.json',json.dumps(m,ensure_ascii=False,indent=2))
 multold=multnew=1;gr=[];newmult={}
 for a,b in zip(original['bodygroups'],m['bodygroups']):
  gr.append({'name':b['name'],'old_states':len(a['states']),'candidate_states':len(b['states']),'old_body_multiplier':multold,'candidate_body_multiplier':multnew});newmult[b['name']]=multnew;multold*=len(a['states']);multnew*=len(b['states'])
 migration.append({'model':ident,'department':dep,'old_mdl':oldmdl,'candidate_mdl':m['mdl'],'groups':gr,'stage':'INTERIM_BEFORE_17_RANK_EXPANSION','old_saved_numeric_body_values_incompatible':True})
 def preset(label,values):return {'name':label,'states':values,'body':sum(newmult[k]*v for k,v in values.items()),'validation':'STATIC_CANDIDATE_NOT_NATIVE_OR_FULL_POSE_ACCEPTANCE'}
 ps=[preset('default',dict(m['default_recommended']))]
 for hi in [1,2,3]:
  values=dict(m['default_recommended']);values['headwear']=hi
  if separate:values['Hair']=hi+3
  ps.append(preset(f'fitted_headwear_{hi}',values))
 presets.append({'model':ident,'department':dep,'presets':ps})
 compat.append({'model':ident,'department':dep,'separate_Hair':separate,'candidate_pairs':([{'Hair':0,'headwear':0}]+[{'Hair':hi+3,'headwear':hi} for hi in [1,2,3]]) if separate else [{'headwear':hi,'integrated_native_head_hair_unchanged':True} for hi in [0,1,2,3]],'original_Hair_states_unchanged':True,'not_validated_other_Hair_hat_pairs':True,'potential_accessory_exclusions':[{'headwear':3,'Headset':3}] if ident in ['female_04','female_rochelle'] else [],'clearance_review':'HEADWEAR_CLEARANCE_DIAGNOSTIC.json; closed internal hat faces may intersect skull internally. Exterior/animated review required.','status':'CANDIDATE_NOT_FINAL_APPROVED_COMPATIBILITY'})
 changed.append(m['qc']);print('FITTING_CANDIDATE_INSTALLED',ident,dep,flush=True)
for p in (L/'addon/materials').rglob('*'):
 if p.is_file():put(K/p.relative_to(L),p.read_bytes())
put(K/'MODELS.json',json.dumps(mods,ensure_ascii=False,indent=2));buf=io.StringIO(newline='');w=csv.writer(buf);w.writerow(['model','department','group','index','file','label'])
for m in mods:
 for g in m['bodygroups']:
  for s in g['states']:w.writerow([m['model'],m['department'],g['name'],s['index'],s['file'],s['label']])
put(K/'BODYGROUPS_ALL.csv',buf.getvalue())
for fn,data in [('FIX05_HAIR_HAT_COMPATIBILITY_CANDIDATE.json',compat),('FIX05_BODY_MIGRATION_INTERIM.json',migration),('FIX05_PRESETS_CANDIDATE.json',presets)]:put(K/fn,json.dumps(data,ensure_ascii=False,indent=2));(P/fn).write_text(json.dumps(data,ensure_ascii=False,indent=2))
put(K/'README.md','# FIX05 CANDIDATE — HEAD/LEGS STAGE, NOT FINAL\n\n66 independent QC; separate gr/uniform_fix05 runtime modelnames.55 nonparty collar badge files/calls removed; cloth/Ribbons unchanged. Individual headwear fits and additional separate fitted hairstyle variants; original head/base hair unchanged. Individual matte hosiery materials for all11 women and both skirt shoes, across6departments; pants2/3 unchanged. Party unique hat geometry/signs and cap UV retained. Rank17 assets still isolated trials, NOT installed. Hair/hat compatibility and body multipliers are CANDIDATE/INTERIM, not final. Some accessory combinations and posed/native acceptance remain unpassed. See FIX05_*_CANDIDATE.json. Do not distribute as completed FIX05. FIX04 immutable.\n')
base_rows={r['file']:r for r in json.loads((B/'FILES_SHA256.json').read_text())['files']};rows=[];delta=[]
for p in sorted(K.rglob('*')):
 if not p.is_file() or '__pycache__' in p.parts or p==K/'FILES_SHA256.json':continue
 rel=p.relative_to(K).as_posix();old=B/rel
 if rel in base_rows and old.exists() and old.stat().st_ino==p.stat().st_ino:row=base_rows[rel]
 else:row={'file':rel,'bytes':p.stat().st_size,'sha256':sha(p)};delta.append(rel)
 rows.append(row)
# Protect EVERYTHING outside the4requested areas and metadata; refuse accidental drift.
allowed_names={'MODELS.json','BODYGROUPS_ALL.csv','README.md','BODYGROUPS.json','hat_peaked.smd','hat_cap.smd','hat_beret.smd','fix05_hair_hat1.smd','fix05_hair_hat2.smd','fix05_hair_hat3.smd'}
for rel in delta:
 p=Path(rel)
 assert p.name in allowed_names or p.suffix=='.qc' or p.name.startswith('native_f_skirt_') or rel.startswith('addon/materials/models/gr/female_fix05/legs/') or rel.startswith('FIX05_') or rel=='reference/FIX04_README.md',('UNSANCTIONED_CHANGE',rel)
 if rel in base_rows:assert sha(B/rel)==base_rows[rel]['sha256'],('BASELINE_MUTATED',rel)
deleted=[r for r in base_rows if not (K/r).exists()];assert len(deleted)==55 and all(Path(r).name=='native_f_collar_badges.smd' for r in deleted)
put(K/'FILES_SHA256.json',json.dumps({'status':'FIX05_HEAD_LEGS_CANDIDATE_NOT_FINAL','files':rows},indent=2));report={'status':'INSTALLED_INTERMEDIATE_CANDIDATE_NOT_FINAL_FIX05','models':66,'heads_hats_per_model':3,'separate_hair_models':42,'skirt_meshes_material_labels_only':132,'new_leg_VMT_VTF_pairs':11,'Party_unique_hat_geometry_and_cap_UV_retained':True,'base_heads_hair_belts_holsters_bands_glasses_headsets_upper_long_pants2_3_untouched':True,'runtime_namespace':'gr/uniform_fix05','rank_QC_expansion_installed':False,'native_compiled':False,'native_GMod_tested':False,'changed_files':delta,'deleted_files':deleted};(P/'FITTINGS_INSTALLED_STAGE.json').write_text(json.dumps(report,indent=2));print('FITTINGS_CANDIDATE_STAGE_PASS',flush=True)
