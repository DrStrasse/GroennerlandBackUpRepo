"""Assemble complete independent FIX05 female sources, never writing through FIX04 links.
Native compile/game acceptance is explicitly unpassed; this is an editable SOURCE candidate.
"""
from pathlib import Path
import sys,json,re,math,csv,io,copy,hashlib
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';K=R/'candidate'
sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd,weights
mods=json.loads((K/'MODELS.json').read_text());oldmods={(m['model'],m['department']):m for m in json.loads((B/'MODELS.json').read_text())};block=re.compile(r'\$bodygroup\s+"([^"]+)"\s*\{([^{}]*)\}',re.I)
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def copyfile(src,dst):put(dst,src.read_bytes())
compat=[];migration=[];presets=[];rows=[]
for m in mods:
 ident=m['model'];dep=m['department'];q=K/m['qc'];folder=q.parent;original=oldmods[ident,dep];bf=(B/original['qc']).parent;family='party' if dep=='party' else 'fg';hroot=R/('head_rochelle_tilt' if ident=='female_rochelle' else 'head_final')/'modelsrc'/ident/family
 for name in ['hat_peaked.smd','hat_cap.smd','hat_beret.smd','belt.smd']:
  source=R/'belt_accepted/modelsrc'/ident/family/name if name=='belt.smd' else hroot/name;d=read_smd(source);native=read_smd(bf/name);assert d['nodes']==native['nodes'] and d['frames']==native['frames'];assert len(d['triangles'])==len(native['triangles'])
  for (mat,tt),(nm,nt) in zip(d['triangles'],native['triangles']):
   for v,nv in zip(tt,nt):assert list(map(float,v[7:9]))==list(map(float,nv[7:9])),(ident,dep,name,'UV')
  if name!='belt.smd':
   head=next(i for i,(n,p) in native['nodes'].items() if n=='ValveBiped.Bip01_Head1');assert all(weights(v)==[(head,1.)] for _,tr in d['triangles'] for v in tr)
  d['triangles']=[(nm,tr) for (_,tr),(nm,nt) in zip(d['triangles'],native['triangles'])];dest=folder/name
  if dest.exists():dest.unlink()
  write_smd(dest,d)
 hg=next((g for g in m['bodygroups'] if g['name']=='Hair'),None);separate=bool(hg and hg['states'][0]['file'])
 if separate:
  assert len(hg['states'])==7
  for hi in [1,2,3]:copyfile(hroot/f'fix05_hair_hat{hi}.smd',folder/f'fix05_hair_hat{hi}.smd')
 ep=next(g for g in m['bodygroups'] if g['name']=='Epaulettes');old_default_file=ep['states'][m['default_recommended'].get('Epaulettes',0)]['file']
 if dep=='party':ep['states']=[{'index':0,'file':None,'label':'Party blank only'}];m['default_recommended']['Epaulettes']=0
 else:
  for grade in range(17):copyfile(R/'rank_accepted/modelsrc'/ident/dep/f'project_f_rank_{grade:02d}.smd',folder/f'project_f_rank_{grade:02d}.smd')
  ep['states']=[{'index':i,'file':f'project_f_rank_{i:02d}.smd','label':f'actual_project_grade_{i:02d}'+('_same_project_star_detail_restored' if i in [9,10,11,12] else '')} for i in range(17)]+[{'index':17,'file':None,'label':'none'},{'index':18,'file':'rank_approved_V04_blank.smd','label':'approved clean blank'}]
  mm=re.search(r'project_f_rank_(\d+)\.smd',old_default_file or '');m['default_recommended']['Epaulettes']=int(mm[1]) if mm else 17 if old_default_file is None else 18
 text=q.read_text();newblock='\n'.join(['$bodygroup "Epaulettes"','{']+[' studio "'+s['file']+'"' if s['file'] else ' blank' for s in ep['states']]+['}']);text=block.sub(lambda g:newblock if g[1]=='Epaulettes' else g[0],text);text=re.sub(r'^// Modular V04 departmental derivative[^\n]*','// FIX05 female editable source candidate; native StudioMDL/GMod acceptance unpassed.',text);put(q,text)
 assert [g['name'] for g in m['bodygroups']]==[g['name'] for g in original['bodygroups']]
 assert next(g for g in m['bodygroups'] if g['name']=='Ribbons')==next(g for g in original['bodygroups'] if g['name']=='Ribbons')
 m['raw_independent_combinations']=math.prod(len(g['states']) for g in m['bodygroups']);assert m['raw_independent_combinations']<2**31;m['fix05_stage']='FULL_EDITABLE_SOURCE_CANDIDATE_NATIVE_UNPASSED';m['native_compiled']=False;put(folder/'BODYGROUPS.json',json.dumps(m,ensure_ascii=False,indent=2))
 oldmul=newmul=1;gg=[];mult={}
 for og,ng in zip(original['bodygroups'],m['bodygroups']):
  mapping={}
  for st in og['states']:
   gn=ng['name'];f=st['file'];mm=re.search(r'project_f_rank_(\d+)\.smd',f or '')
   if gn=='Collar':ni=0
   elif gn=='Epaulettes':ni=0 if dep=='party' else int(mm[1]) if mm else 17 if f is None else 18
   else:ni=st['index']
   mapping[str(st['index'])]=ni
  gg.append({'name':ng['name'],'FIX04_states':len(og['states']),'FIX05_states':len(ng['states']),'FIX04_body_multiplier':oldmul,'FIX05_body_multiplier':newmul,'old_state_to_new_state':mapping});mult[ng['name']]=newmul;oldmul*=len(og['states']);newmul*=len(ng['states'])
 migration.append({'model':ident,'department':dep,'FIX04_mdl':original['mdl'],'FIX05_mdl':m['mdl'],'old_saved_numeric_body_values_incompatible':True,'groups':gg});pairs=[{'Hair':0,'headwear':0}]+[{'Hair':hi+3,'headwear':hi} for hi in [1,2,3]] if separate else [{'headwear':hi,'integrated_native_head_hair_unchanged':True} for hi in range(4)]
 compat.append({'model':ident,'department':dep,'recommended_pairs':pairs,'original_Hair_states_0_3_unchanged':True,'other_original_Hair_hat_pairs':'Not included in source-fitting acceptance; retain native states without relabeling hair-only beret files','accessory_constraints':'See current accessory overlap audit; all-animation acceptance unpassed','native_acceptance':False})
 def preset(name,values):
  assert all(0<=v<len(next(g for g in m['bodygroups'] if g['name']==n)['states']) for n,v in values.items());return {'name':name,'states':values,'body':sum(mult[n]*v for n,v in values.items())}
 ps=[preset('default',dict(m['default_recommended']))]
 for hi in [1,2,3]:
  vals=dict(m['default_recommended']);vals['headwear']=hi
  if separate:vals['Hair']=hi+3
  ps.append(preset(f'fitted_headwear_{hi}',vals))
 if dep!='party':
  for grade in range(17):vals=dict(m['default_recommended']);vals['Epaulettes']=grade;ps.append(preset(f'project_rank_{grade:02d}',vals))
 presets.append({'model':ident,'department':dep,'presets':ps});rows.append({'model':ident,'department':dep,'qc':m['qc'],'head_source':str(hroot),'belt_source':'belt_accepted','rank_source':'rank_accepted' if dep!='party' else 'blank_only'});print('FIX05_FULL_SOURCES_INSTALLED',ident,dep,flush=True)
put(K/'MODELS.json',json.dumps(mods,ensure_ascii=False,indent=2));buf=io.StringIO(newline='');w=csv.writer(buf);w.writerow(['model','department','group','index','file','label'])
for m in mods:
 for g in m['bodygroups']:
  for st in g['states']:w.writerow([m['model'],m['department'],g['name'],st['index'],st['file'],st['label']])
put(K/'BODYGROUPS_ALL.csv',buf.getvalue())
for name,data in [('FIX05_HAIR_HAT_COMPATIBILITY.json',compat),('FIX05_BODY_MIGRATION.json',migration),('FIX05_PRESETS.json',presets),('FIX05_FULL_SOURCE_ASSEMBLY.json',rows)]:put(K/name,json.dumps(data,ensure_ascii=False,indent=2));(P/name).write_text(json.dumps(data,ensure_ascii=False,indent=2))
# Remove obsolete INTERIM/CANDIDATE stage metadata, to avoid contradictory state counts.
for name in ['FIX05_BODY_MIGRATION_INTERIM.json','FIX05_PRESETS_CANDIDATE.json','FIX05_HAIR_HAT_COMPATIBILITY_CANDIDATE.json']:
 p=K/name
 if p.exists():p.unlink()
