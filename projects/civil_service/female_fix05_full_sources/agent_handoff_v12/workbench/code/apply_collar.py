"""FIX05 stage A: remove only native collar badge assets/calls, preserve cloth/ribbons.
Candidate is hardlinked: unlink before every write, never mutate FIX04 through links.
"""
from pathlib import Path
import json,re,hashlib,math,csv,copy
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';K=R/'candidate';assert K.is_dir();BADGE='native_f_collar_badges.smd';mods=json.loads((K/'MODELS.json').read_text());before=copy.deepcopy(mods);block=re.compile(r'\$bodygroup\s+"([^"]+)"\s*\{([^{}]*)\}',re.I)
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def sig(s):return [(name,[p or None for p,_ in re.findall(r'\bstudio\s+"([^"\n]+)"|\b(blank)\b',body,re.I)]) for name,body in block.findall(s)]
changes=[];migration=[]
for old,m in zip(before,mods):
 q=K/m['qc'];text=q.read_bytes().decode();assert sig(text)==[(g['name'],[s['file'] for s in g['states']]) for g in m['bodygroups']];party=m['department']=='party';g=next(g for g in m['bodygroups'] if g['name']=='Collar');assert [s['file'] for s in g['states']]==([None] if party else [BADGE,None]);og=next(g for g in old['bodygroups'] if g['name']=='Collar')
 if not party:
  nl='\r\n' if '\r\n' in text else '\n';new=block.sub(lambda hit:nl.join(['$bodygroup "Collar"','{',' blank','}']) if hit[1]=='Collar' else hit[0],text);assert BADGE not in new
  g['states']=[{'index':0,'file':None,'label':'none_collar_badges_removed_FIX05'}];m['default_recommended']['Collar']=0;m['raw_independent_combinations']=math.prod(len(g['states']) for g in m['bodygroups']);assert m['raw_independent_combinations']<2**31;put(q,new);badge=q.parent/BADGE;assert badge.is_file();badge.unlink();put(q.parent/'BODYGROUPS.json',json.dumps(m,ensure_ascii=False,indent=2));changes.append(m['qc'])
  # No formatting-normalization or edits outside the single requested QC block.
  assert block.sub(lambda h:'' if h[1]=='Collar' else h[0],text)==block.sub(lambda h:'' if h[1]=='Collar' else h[0],new)
 assert next(g for g in m['bodygroups'] if g['name']=='Ribbons')==next(g for g in old['bodygroups'] if g['name']=='Ribbons');assert [g['name'] for g in m['bodygroups']]==[g['name'] for g in old['bodygroups']]
 assert sig(q.read_bytes().decode())==[(g['name'],[s['file'] for s in g['states']]) for g in m['bodygroups']]
 assert sha(q.parent/'upper_long.smd')==sha(B/Path(m['qc']).parent/'upper_long.smd')
 mult_old=mult_new=1;gs=[]
 for o,n in zip(old['bodygroups'],m['bodygroups']):
  gs.append({'name':n['name'],'old_states':len(o['states']),'new_states':len(n['states']),'old_body_multiplier':mult_old,'new_body_multiplier':mult_new});mult_old*=len(o['states']);mult_new*=len(n['states'])
 migration.append({'model':m['model'],'department':m['department'],'groups':gs,'old_raw_combinations':mult_old,'new_raw_combinations':mult_new,'body_values_may_require_remapping':not party,'removed_Collar_state':0 if not party else None,'retained_no_badges_Collar_old_to_new':{'1':0} if not party else {'0':0},'stage':'COLLAR_ONLY_NOT_FINAL_RANK_HEADWEAR_MULTIPLIERS'})
assert len(changes)==55;assert not list((K/'modelsrc').rglob(BADGE))
put(K/'MODELS.json',json.dumps(mods,ensure_ascii=False,indent=2))
import io
buf=io.StringIO(newline='');writer=csv.writer(buf);writer.writerow(['model','department','group','index','file','label'])
for m in mods:
 for g in m['bodygroups']:
  for s in g['states']:writer.writerow([m['model'],m['department'],g['name'],s['index'],s['file'],s['label']])
put(K/'BODYGROUPS_ALL.csv',buf.getvalue());(P/'BODY_MIGRATION_COLLAR_STAGE.json').write_text(json.dumps(migration,ensure_ascii=False,indent=2))
# Preserve the source history under an unambiguous name; candidate not a release.
put(K/'reference/FIX04_README.md',(B/'README.md').read_bytes());put(K/'README.md','# FIX05 CANDIDATE — STAGE A ONLY\n\nCollar badge assets/calls removed in55non-PARTY models; cloth collar and Ribbons unchanged. FIX04 immutable. Rank17 expansion, individual headwear fitting, skirt leg materials, comparisons and native QA are NOT complete. Do not distribute as final FIX05. Old saved numeric body values need remapping; current multipliers are interim until rank/headwear groups are final.\n')
# Reuse verified baseline hashes only for byte-identical still-hardlinked files.
base_rows={r['file']:r for r in json.loads((B/'FILES_SHA256.json').read_text())['files']};rows=[];changed=[];deleted=[]
for f in sorted(K.rglob('*')):
 if not f.is_file() or '__pycache__' in f.parts or f==K/'FILES_SHA256.json':continue
 rel=f.relative_to(K).as_posix();prior=B/rel
 if rel in base_rows and prior.is_file() and prior.stat().st_ino==f.stat().st_ino:row=base_rows[rel]
 else:row={'file':rel,'bytes':f.stat().st_size,'sha256':sha(f)};changed.append(rel)
 rows.append(row)
for rel in base_rows:
 if not (K/rel).exists():deleted.append(rel)
assert len(deleted)==55 and all(Path(x).name==BADGE for x in deleted);allowed={*changes,'MODELS.json','BODYGROUPS_ALL.csv','README.md','reference/FIX04_README.md'}|{str(Path(x).parent/'BODYGROUPS.json') for x in changes};assert set(changed)<=allowed,(set(changed)-allowed)
put(K/'FILES_SHA256.json',json.dumps({'status':'FIX05_STAGE_A_SOURCE_ONLY_NOT_FINAL','files':rows},indent=2))
for rel in changed:
 if (B/rel).is_file() and rel in base_rows:assert sha(B/rel)==base_rows[rel]['sha256'],('BASELINE_MUTATED',rel)
report={'stage':'A_COLLAR_ASSETS_AND_CALLS_REMOVED_PENDING_VISUAL_REVIEW','changed_nonparty_QC':55,'removed_badge_files':55,'party_QC_unchanged':True,'collar_cloth_upper_long_exact':True,'Ribbons_and_other_groups_exact':True,'group_order_unchanged':True,'all55_FIX04_bands_and_all_glasses_belts_holsters_untouched':True,'changed_files':changed,'deleted_files':deleted,'numeric_body_values_incompatible':True,'multipliers_are_interim':True,'native_compiled':False,'native_gmod_tested':False,'FIX05_complete':False};(P/'COLLAR_STAGE.json').write_text(json.dumps(report,ensure_ascii=False,indent=2));print('FIX05_COLLAR_STAGE_PASS',55,'QC',55,'removed assets',flush=True)
