"""Current60-QC roster, source paths, presets and default compilation-list audit.
Never runs a model compiler or the game.
"""
from pathlib import Path
import json,sys,csv,io,subprocess,collections,re
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';B=R/'published_V11';OWNER='female_wraith'
s=(P/'preflight_dual_sources.py').read_text().split('originals={')[0];ns={'__file__':str(P/'preflight_dual_sources.py')};exec(compile(s,'current60_structure_only','exec'),ns);rows=ns['pre'];mods=json.loads((K/'MODELS.json').read_text());old=json.loads((B/'MODELS.json').read_text());assert mods==[m for m in old if m['model']!=OWNER];assert len(rows)==len(mods)==60;assert len(set(m['model'] for m in mods))==10;assert all('wraith' not in m['model']+m['qc']+m['mdl'] for m in mods)
for fn in ['FIX05_PRESETS.json','FIX05_BODY_MIGRATION.json','FIX05_PUBLISHED_CANDIDATE_BODY_MIGRATION.json','FIX05_HAIR_HAT_COMPATIBILITY.json','FIX05_FULL_SOURCE_ASSEMBLY.json','HEADWEAR_DUAL_INSTALL.json']:
 d=json.loads((K/fn).read_text());o=json.loads((B/fn).read_text());assert d==[r for r in o if r['model']!=OWNER] and len(d)==60,fn
presets=json.loads((K/'FIX05_PRESETS.json').read_text());migrations=json.loads((K/'FIX05_BODY_MIGRATION.json').read_text());rankfamilies=0
for m,ps,mg in zip(mods,presets,migrations):
 mult={};mul=1
 for group,row in zip(m['bodygroups'],mg['groups']):assert row['FIX05_states']==len(group['states']) and row['FIX05_body_multiplier']==mul;mult[group['name']]=mul;mul*=len(group['states'])
 assert mul==m['raw_independent_combinations']
 for p in ps['presets']:assert p['body']==sum(mult[k]*v for k,v in p['states'].items())
 ep=next(g for g in m['bodygroups'] if g['name']=='Epaulettes')
 if m['department']=='party':assert len(ep['states'])==1 and ep['states'][0]['file'] is None
 else:assert [r['file'] for r in ep['states']]==[f'project_f_rank_{i:02d}.smd' for i in range(17)]+[None,'rank_approved_V04_blank.smd'];rankfamilies+=1
 if m['department']=='army':assert all(r['file'] is None for g in m['bodygroups'] if g['name']=='armband' for r in g['states'])
csvrows=list(csv.DictReader(io.StringIO((K/'BODYGROUPS_ALL.csv').read_text())));assert not any(r['model']==OWNER for r in csvrows)
compiletool=K/'compile_all.py';out=subprocess.run([sys.executable,str(compiletool)],capture_output=True,text=True,check=True);lines=out.stdout.splitlines();commands=[x for x in lines if x.startswith('studiomdl.exe ')];assert len(commands)==60 and not any('wraith' in x.lower() for x in commands)
neg=subprocess.run([sys.executable,str(compiletool),'--model',OWNER],capture_output=True,text=True);assert neg.returncode!=0 and 'Unknown model IDs' in neg.stderr
# Explicit current distribution asset scan: no remaining source/art file for the owner.
exts={'.qc','.smd','.vta','.mdl','.vvd','.vtx','.vtf','.vmt','.png','.webp','.jpg','.jpeg'};bad=[p.relative_to(K).as_posix() for p in K.rglob('*') if p.is_file() and p.suffix.lower() in exts and 'wraith' in p.relative_to(K).as_posix().lower()];assert not bad,bad
report={'status':'CURRENT60_SOURCE_STRUCTURE_PRESETS_AND_REMOVAL_PASS_NATIVE_UNTESTED','character_count':10,'character_QC_count':60,'departments':dict(collections.Counter(m['department'] for m in mods)),'retained_character_ids':sorted(set(m['model'] for m in mods)),'active_catalogs_removed_owner_entries':0,'removed_owner_source_art_paths':0,'all_retained_model_records_and_presets_identical':True,'retained_bodygroup_counts_and_numeric_multipliers_unchanged':True,'nonparty_17_rank_families':rankfamilies,'Party_blank_only_models':10,'max_material_slots':max(r['material_slots_from_smd'] for r in rows),'default_compile_dry_run_commands':len(commands),'removed_owner_compile_selector_rejected':True,'native_compiler_executed':False,'native_game_and_motion_acceptance':'NOT_RUN_OR_PREVIOUS_FAILED_STATUS_UNCHANGED'};assert rankfamilies==50;(P/'WITHOUT_WRAITH_V12_STRUCTURE.json').write_text(json.dumps(report,indent=2));(R/'without_wraith_v12_compile_commands.txt').write_text(out.stdout);print('CURRENT60_SOURCE_AUDIT_PASS',json.dumps(report),flush=True)
