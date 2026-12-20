"""Install the focused V10 refinement onto an exactly verified published candidate.
Replays the previous local V9 native-role hat fits, not a new hat redesign.
Does not change Hair state counts, multipliers, native heads/hair, belts or holsters.
"""
from pathlib import Path
import json,csv,io,hashlib,shutil,os
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';I=R/'short_base_v9';O=R/os.environ.get('V10_INSTALL_ROOT','short_base_v10c');owners=['female_hawke','female_wraith']
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data)
old=json.loads((K/'FILES_SHA256.json').read_text());before={r['file']:r['sha256'] for r in old['files']};bad=[rel for rel,digest in before.items() if not (K/rel).exists() or sha(K/rel)!=digest];assert not bad,('REQUIRES_EXACT_PUBLISHED_CANDIDATE_NOT_ALREADY_INSTALLED',bad)
changed=set();added=set()
for row in json.loads((P/'SHORT_BASE_V9_LOCAL_OWNER_HAT_FIT.json').read_text()):
 rel=Path('modelsrc')/row['model']/row['department']/('hat_'+row['hat']+'.smd');assert sha(K/rel)==row['source_sha256'];assert sha(I/rel)==row['output_sha256'];put(K/rel,(I/rel).read_bytes());changed.add(rel.as_posix())
for ident in owners:
 rel=f'modelsrc/{ident}/common/fix05_bare_scalp.smd';put(K/rel,(O/'modelsrc'/ident/'common/fix05_short_hair_base.smd').read_bytes());changed.add(rel)
for src in (O/'addon').rglob('*'):
 if src.is_file():
  rel=src.relative_to(O).as_posix();assert rel not in before;put(K/rel,src.read_bytes());added.add(rel)
for ident in owners:
 for suffix in ['diffuse','normal']:
  rel=f'texture_sources/{ident}/short_base_v10_{suffix}.png';assert rel not in before;put(K/rel,(O/(ident+'_v10_short_base_'+suffix+'.png')).read_bytes());added.add(rel)
mods=json.loads((K/'MODELS.json').read_text());label='Removable refined short-hair base V10: continuous hair UV, reduced polygon count, native face/head and original hairstyles unchanged; working review'
for m in mods:
 if m['model'] not in owners:continue
 hg=next(g for g in m['bodygroups'] if g['name']=='Hair');assert len(hg['states'])==8 and hg['states'][7]['file']=='../common/fix05_bare_scalp.smd';hg['states'][7]['label']=label;q=K/m['qc'];put(q,('$cdmaterials "models/gr/female_fix05/short_base_v10/"\n'+q.read_text()).encode());changed.add(m['qc'])
put(K/'MODELS.json',json.dumps(mods,ensure_ascii=False,indent=2).encode());changed.add('MODELS.json');reader=csv.DictReader(io.StringIO((K/'BODYGROUPS_ALL.csv').read_text()));fields=reader.fieldnames;rr=list(reader)
for r in rr:
 if r['model'] in owners and r['group']=='Hair' and r['index']=='7':r['label']=label
out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');writer.writeheader();writer.writerows(rr);put(K/'BODYGROUPS_ALL.csv',out.getvalue().encode());changed.add('BODYGROUPS_ALL.csv')
unchanged=0
for rel,digest in before.items():
 if rel not in changed:assert sha(K/rel)==digest,('OUT_OF_SCOPE_CHANGE',rel);unchanged+=1
beltrows=json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']
for r in beltrows:assert sha(K/r['file'])==r['sha256']
report={'status':'INSTALLED_LOCAL_WORKING_NOT_USER_ACCEPTED_NOT_PUBLISHED','models':owners,'publication_base':'9db453fe8fd081ba97299338f5aee3564ca919cd','geometry_root':O.name,'changed_published_files':sorted(changed),'new_material_and_editable_texture_files':sorted(added),'unchanged_published_files_SHA256_verified':unchanged,'accepted_belt_SHA256_checks':len(beltrows),'native_heads_faces_original_Hair0_6_references_holsters_bands_unchanged':True,'external_hair_hat_copies_unchanged':True,'native_role_hat_changes':'Exact replay of previous V9h/V9i local fits for only the two owners; no new V10 hat reshaping','bodygroup_counts_and_numeric_multipliers_changed_since_V9':False,'original_FIX04_old_numeric_save_compatibility':'STILL_INCOMPATIBLE_FROM_EARLIER_FIX05_CHANGES','native_compilation_and_GMod':'NOT_RUN','prior_rank_motion_and_FIX05_blockers':'REMAIN_OPEN'}
(P/'SHORT_BASE_V10_INSTALL.json').write_text(json.dumps(report,indent=2));put(K/'SHORT_BASE_V10_WORKING_SCOPE.json',json.dumps(report,indent=2).encode());files=[]
for p in sorted(K.rglob('*')):
 if p.is_file() and p.name!='FILES_SHA256.json':files.append({'file':p.relative_to(K).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
put(K/'FILES_SHA256.json',json.dumps({'revision':'SHORT_BASE_V10_WORKING_NOT_FINAL_NOT_PUBLISHED','files':files},indent=2).encode());print('V10_FOCUSED_INSTALL_PASS',len(changed),'changed',len(added),'new materials',unchanged,'published files unchanged',len(beltrows),'locked belts',flush=True)
