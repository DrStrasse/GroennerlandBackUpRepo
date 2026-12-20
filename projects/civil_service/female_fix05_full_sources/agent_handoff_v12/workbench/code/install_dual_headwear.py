"""Install TWO real hat meshes per type and recompute QC/catalog/body metadata.
Working source candidate only. No writes to accepted belts, owner holsters, ranks or heads.
"""
from pathlib import Path
import json,re,csv,io,math,hashlib,sys,os,shutil
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';B=R/'baseline_FIX04';H=R/os.environ.get('HEAD_ROOT','head_dual_v7');mods=json.loads((K/'MODELS.json').read_text());before=json.loads((K/'MODELS.json').read_text());old={(m['model'],m['department']):m for m in json.loads((B/'MODELS.json').read_text())};block=re.compile(r'\$bodygroup\s+"([^"]+)"\s*\{([^{}]*)\}',re.I);rows=[];compat=[];presets=[];migration=[];pub_migration=[]
locks=json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
for row in locks:assert sha(K/row['file'])==row['sha256']
def put(p,s):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_text(s)
def jsonput(p,s):put(p,json.dumps(s,ensure_ascii=False,indent=2))
# Install approved additive assets before the one metadata/migration calculation.
scalp_ids={'female_hawke','female_wraith'} if os.environ.get('ADD_REMOVABLE_SCALPS')=='1' else set()
scalp_rows=[]
for ident in scalp_ids:
 for src in (R/'scalp_sources').rglob('*'):
  if not src.is_file():continue
  relative=src.relative_to(R/'scalp_sources')
  if not ((relative.parts[0]=='modelsrc' and relative.parts[1]==ident) or (relative.parts[0]=='addon' and src.name in [ident+'_bare_scalp.vmt',ident+'_bare_scalp.vtf'])):continue
  target=K/src.relative_to(R/'scalp_sources');target.parent.mkdir(parents=True,exist_ok=True)
  if target.exists():target.unlink()
  shutil.copy2(src,target)
for m,pm in zip(mods,before):
 ident=m['model'];dep=m['department'];family='party' if dep=='party' else 'fg';q=K/m['qc'];folder=q.parent;srcroot=H/'modelsrc'/ident/family;bf=(B/m['qc']).parent;hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None);sep=bool(hg and hg['states'][0]['file']);states=[{'index':0,'file':None,'label':'none'}]
 for role in ['base','hair']:
  for hi,hat in enumerate(['hat_peaked','hat_cap','hat_beret'],1):
   name=hat+('_hair' if role=='hair' else '')+'.smd';source=(srcroot/name).read_text();native=(bf/(hat+'.smd')).read_text();ss=source.split('triangles\n',1);ns=native.split('triangles\n',1);sl=ss[1].splitlines();nl=ns[1].splitlines();assert len(sl)==len(nl),(ident,dep,hat,'triangle count');mapping={}
   for sm,nm in zip(sl[:-1:4],nl[:-1:4]):
    assert sm not in mapping or mapping[sm]==nm;mapping[sm]=nm
   for i in range(0,len(sl)-1,4):sl[i]=mapping[sl[i]]
   put(folder/name,ns[0]+'triangles\n'+'\n'.join(sl)+'\n');ix=hi if role=='base' else hi+3;states.append({'index':ix,'file':name,'label':hat+(' / native bare-or-integrated head' if role=='base' else ' / external-hair copy' if sep else ' / physical duplicate, same integrated native head; no invented external hair')})
 if sep:
  for hi in [1,2,3]:put(folder/f'fix05_hair_hat{hi}.smd',(srcroot/f'fix05_hair_hat{hi}.smd').read_text());hg['states'][hi+3]['label']=f'Original hairstyle fitted for separate headwear copy {hi+3}'
 if ident in scalp_ids:
  assert len(hg['states'])==7
  hg['states'].append({'index':7,'file':'../common/fix05_bare_scalp.smd','label':'Bare head with user-approved additive removable scalp; no external hair'})
  text=q.read_text();replacement_hair='\n'.join(['$bodygroup "Hair"','{']+[' studio "'+st['file']+'"' if st['file'] else ' blank' for st in hg['states']]+['}']);text=block.sub(lambda match:replacement_hair if match[1]=='Hair' else match[0],text)
  if 'models/gr/female_fix05/scalps/' not in text:text='$cdmaterials "models/gr/female_fix05/scalps/"\n'+text
  put(q,text);scalp_rows.append({'model':ident,'department':dep,'Hair_state':7,'original_head_and_Hair_0_3_unchanged':True})
 hw=next(g for g in m['bodygroups'] if g['name']=='headwear');assert len(hw['states']) in [4,7];hw['states']=states
 # Existing default should use the copy only if it already selected fitted external Hair4..6.
 vals=m['default_recommended'];hi=vals.get('headwear',0)
 if sep and 1<=hi<=3 and vals.get('Hair',0)==hi+3:vals['headwear']=hi+3
 replacement='\n'.join(['$bodygroup "headwear"','{']+[' studio "'+s['file']+'"' if s['file'] else ' blank' for s in states]+['}']);put(q,block.sub(lambda match:replacement if match[1]=='headwear' else match[0],q.read_text()))
 m['raw_independent_combinations']=math.prod(len(g['states']) for g in m['bodygroups']);assert m['raw_independent_combinations']<2**31;m['fix05_stage']='DUAL_HEADWEAR_REWORK_SOURCE_CANDIDATE_REVIEW_PENDING';jsonput(folder/'BODYGROUPS.json',m)
 multipliers={};mu=1;og=old[ident,dep];oldmu=1;groups=[];pmu=1;pg=[]
 for original,prior,g in zip(og['bodygroups'],pm['bodygroups'],m['bodygroups']):
  assert original['name']==prior['name']==g['name'];multipliers[g['name']]=mu;mapping={}
  for st in original['states']:
   f=st['file'];mm=re.search(r'project_f_rank_(\d+)\.smd',f or '');ni=st['index']
   if g['name']=='Collar':ni=0
   if g['name']=='Epaulettes':ni=0 if dep=='party' else int(mm[1]) if mm else 17 if f is None else 18
   mapping[str(st['index'])]=ni
  groups.append({'name':g['name'],'FIX04_states':len(original['states']),'FIX05_states':len(g['states']),'FIX04_body_multiplier':oldmu,'FIX05_body_multiplier':mu,'old_state_to_new_state':mapping});pg.append({'name':g['name'],'published_candidate_states':len(prior['states']),'reworked_states':len(g['states']),'published_body_multiplier':pmu,'reworked_body_multiplier':mu});mu*=len(g['states']);oldmu*=len(original['states']);pmu*=len(prior['states'])
 migration.append({'model':ident,'department':dep,'FIX04_mdl':og['mdl'],'FIX05_mdl':m['mdl'],'old_saved_numeric_body_values_incompatible':True,'groups':groups,'headwear_context_rule':'If importing an external-Hair combination from an earlier version, choose new headwear4/5/6 with fitted Hair4/5/6. Original headwear1/2/3 now fit the native head without external Hair.'});pub_migration.append({'model':ident,'department':dep,'published_commit':'88e526936eefaeaa80762a15493addb528401e80','numeric_body_incompatible':True,'groups':pg})
 def preset(name,v):return {'name':name,'states':v,'body':sum(multipliers[k]*st for k,st in v.items())}
 ps=[preset('default',dict(vals))];pairs=[{'headwear':0,'Hair':0}] if sep else [{'headwear':0,'native_integrated_hair':True}];blank=next((s['index'] for s in hg['states'] if s['file'] is None),None) if sep else None
 if ident in scalp_ids:
  blank=7;pairs.append({'headwear':0,'Hair':7,'description':'complete bare head with removable scalp'})
  v=dict(vals);v['headwear']=0;v['Hair']=7;ps.append(preset('bare_head_with_removable_scalp',v))
 for hi in [1,2,3]:
  base=dict(vals);base['headwear']=hi
  if sep:assert blank is not None;base['Hair']=blank
  ps.append(preset(f'headwear_{hi}_native_head_no_external_hair',base));pairs.append({'headwear':hi,'Hair':blank} if sep else {'headwear':hi,'native_integrated_hair':True})
  hair=dict(vals);hair['headwear']=hi+3
  if sep:hair['Hair']=hi+3
  ps.append(preset(f'headwear_{hi+3}_external_hair_copy' if sep else f'headwear_{hi+3}_integrated_head_duplicate',hair));pairs.append({'headwear':hi+3,'Hair':hi+3} if sep else {'headwear':hi+3,'native_integrated_hair':True,'duplicate_geometry_intentional':True})
 if dep!='party':
  for grade in range(17):v=dict(vals);v['Epaulettes']=grade;ps.append(preset(f'project_rank_{grade:02d}',v))
 presets.append({'model':ident,'department':dep,'presets':ps});compat.append({'model':ident,'department':dep,'recommended_pairs':pairs,'original_headwear_1_3':'native bare-or-integrated head; no external Hair','hat_copy_4_6':'separate real hat SMD meshes, not hairstyles','original_Hair_states_0_3_unchanged':True,'native_head_and_integrated_hair_unchanged':True,'headwear_visual_acceptance':'REVIEW_PENDING_NOT_FINAL','accessory_acceptance':'RETEST_REQUIRED_AFTER_SHAPE_REWORK','native_acceptance':False});rows.append({'model':ident,'department':dep,'qc':m['qc'],'head_source':str(srcroot),'new_real_hat_copies':3,'belts':'USER_ACCEPTED_UNCHANGED','status':'WORKING_SOURCE_REVIEW_PENDING'});print('DUAL_QC_INSTALLED',ident,dep,flush=True)
jsonput(K/'MODELS.json',mods);buf=io.StringIO(newline='');w=csv.writer(buf);w.writerow(['model','department','group','index','file','label'])
for m in mods:
 for g in m['bodygroups']:
  for st in g['states']:w.writerow([m['model'],m['department'],g['name'],st['index'],st['file'],st['label']])
put(K/'BODYGROUPS_ALL.csv',buf.getvalue())
for name,data in [('FIX05_BODY_MIGRATION.json',migration),('FIX05_PRESETS.json',presets),('FIX05_HAIR_HAT_COMPATIBILITY.json',compat),('FIX05_PUBLISHED_CANDIDATE_BODY_MIGRATION.json',pub_migration),('HEADWEAR_DUAL_INSTALL.json',rows)]:jsonput(K/name,data);jsonput(P/name,data)
for row in locks:assert sha(K/row['file'])==row['sha256']
jsonput(P/'REMOVABLE_SCALPS_INSTALL.json',scalp_rows)
print('DUAL_HEADWEAR_INSTALLED_66_QC_198_REAL_EXTRA_HAT_FILES_BELTS_LOCK_PASS',flush=True)
