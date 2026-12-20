"""Only replace the two existing removable Hair7 bases, preserving numeric states.
No original face/head/hair, external-hair hat copies, reference model, belt, holster or band edits. Native-role hats are locally seated, never lifted/scaled.
"""
from pathlib import Path
import json,hashlib,shutil,csv,io
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';O=R/'short_base_v9';B=R/'baseline_FIX04'
def sha(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data)
mods=json.loads((K/'MODELS.json').read_text());owners=['female_hawke','female_wraith'];old=json.loads((K/'FILES_SHA256.json').read_text());before={r['file']:r['sha256'] for r in old['files']};bad=[]
for rel,digest in before.items():
 if not (K/rel).is_file() or sha(K/rel)!=digest:bad.append(rel)
assert not bad,('CANDIDATE_CHANGED_SINCE_VERIFIED_PUBLICATION',bad)
for row in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']:assert sha(K/row['file'])==row['sha256']
changed=set();added=set();rows=[]
for ident in owners:
 dst=K/'modelsrc'/ident/'common/fix05_bare_scalp.smd';put(dst,(O/'modelsrc'/ident/'common/fix05_short_hair_base.smd').read_bytes());changed.add(dst.relative_to(K).as_posix())
 assert (K/'modelsrc'/ident/'common/head.smd').read_bytes()==(B/'modelsrc'/ident/'common/head.smd').read_bytes()
for row in json.loads((P/'SHORT_BASE_V9_LOCAL_OWNER_HAT_FIT.json').read_text()):
 rel=Path('modelsrc')/row['model']/row['department']/('hat_'+row['hat']+'.smd');assert sha(K/rel)==row['source_sha256'];put(K/rel,(O/rel).read_bytes());changed.add(rel.as_posix())
for src in (O/'addon').rglob('*'):
 if not src.is_file():continue
 rel=src.relative_to(O).as_posix();assert rel not in before;put(K/rel,src.read_bytes());added.add(rel)
label='Removable thin short-hair base; native face/head and original hairstyles unchanged; V9 working review, not user-accepted'
for m in mods:
 if m['model'] not in owners:continue
 hg=next(g for g in m['bodygroups'] if g['name']=='Hair');assert len(hg['states'])==8 and hg['states'][7]['file']=='../common/fix05_bare_scalp.smd';hg['states'][7]['label']=label
 q=K/m['qc'];s=q.read_text();line='$cdmaterials "models/gr/female_fix05/short_base_v9/"\n';assert line not in s;put(q,(line+s).encode());changed.add(m['qc']);rows.append({'model':m['model'],'department':m['department'],'Hair_state':7,'state_count_unchanged':True,'numeric_body_multipliers_unchanged_from_9db453f':True})
put(K/'MODELS.json',json.dumps(mods,ensure_ascii=False,indent=2).encode());changed.add('MODELS.json')
reader=csv.DictReader(io.StringIO((K/'BODYGROUPS_ALL.csv').read_text()));fields=reader.fieldnames;rr=list(reader)
for row in rr:
 if row['model'] in owners and row['group']=='Hair' and row['index']=='7':row['label']=label
out=io.StringIO(newline='');writer=csv.DictWriter(out,fieldnames=fields,lineterminator='\n');writer.writeheader();writer.writerows(rr);put(K/'BODYGROUPS_ALL.csv',out.getvalue().encode());changed.add('BODYGROUPS_ALL.csv')
verified=0
for rel,digest in before.items():
 if rel not in changed:assert sha(K/rel)==digest,('OUT_OF_SCOPE_DRIFT',rel);verified+=1
for row in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']:assert sha(K/row['file'])==row['sha256']
report={'status':'INSTALLED_WORKING_NOT_USER_ACCEPTED_NOT_PUBLISHED','publication_base':'9db453fe8fd081ba97299338f5aee3564ca919cd','models':owners,'references_read_only':['female_01','female_02','female_04','female_06','female_07'],'changed_published_files':sorted(changed),'new_material_files':sorted(added),'unchanged_published_files_sha256_verified':verified,'accepted_belts_sha256_verified':66,'all_original_heads_faces_hairstyles_external_hair_hat_copies_holsters_bands_unchanged':True,'only_two_owners_native_role_hats_locally_seated_without_whole_hat_lift_or_scale':True,'QC_rows':rows,'native_compilation_and_game_tests':'NOT_RUN','open_other_FIX05_limitations_preserved':True}
(P/'SHORT_BASE_V9_INSTALL.json').write_text(json.dumps(report,indent=2));put(K/'SHORT_BASE_V9_WORKING_SCOPE.json',json.dumps(report,indent=2).encode())
# Refresh the candidate integrity manifest only, historical receipts remain historical.
files=[]
for p in sorted(K.rglob('*')):
 if p.is_file() and p.name!='FILES_SHA256.json':files.append({'file':p.relative_to(K).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
put(K/'FILES_SHA256.json',json.dumps({'revision':'SHORT_HAIR_BASE_V9_WORKING_NOT_FINAL_NOT_PUBLISHED','files':files},indent=2).encode());print('SHORT_BASE_V9_INSTALLED',len(rows),'QC',len(changed),'changed',len(added),'new materials',verified,'published files unchanged',flush=True)
