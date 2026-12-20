"""Install ONLY Wraith's new removable crop into the exact latest published candidate.
No publication. Hawke, accepted belts, native heads/faces/eyes/holsters and hats are unchanged.
"""
from pathlib import Path
import json,hashlib,csv,io
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'published_V10';K=R/'candidate';O=R/'wraith_short_crop_v11'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
original=json.loads((B/'FILES_SHA256.json').read_text());expected={r['file']:r['sha256'] for r in original['files']}
for rel,h in expected.items():assert sha(K/rel)==h,('REQUIRES_EXACT_PUBLISHED_CANDIDATE',rel)
changed=set();added=set();models=json.loads((K/'MODELS.json').read_text());rel='modelsrc/female_wraith/common/fix05_bare_scalp.smd';put(K/rel,(O/'modelsrc/female_wraith/common/fix05_short_hair_base.smd').read_bytes());changed.add(rel)
for p in (O/'addon').rglob('*'):
 if p.is_file():rel=p.relative_to(O).as_posix();assert rel not in expected;put(K/rel,p.read_bytes());added.add(rel)
for kind in ['diffuse','normal']:
 rel=f'texture_sources/female_wraith/short_crop_v11_{kind}.png';assert rel not in expected;put(K/rel,(O/f'female_wraith_v11_short_crop_{kind}.png').read_bytes());added.add(rel)
label='Wraith-only V11 short forward crop: actual tapered strand bundles; native face/eyes and original hairstyles unchanged; local working visual review'
for m in models:
 if m['model']!='female_wraith':continue
 hair=next(g for g in m['bodygroups'] if g['name']=='Hair');assert len(hair['states'])==8 and hair['states'][7]['file']=='../common/fix05_bare_scalp.smd';hair['states'][7]['label']=label;q=K/m['qc'];s=q.read_text();new='$cdmaterials "models/gr/female_fix05/wraith_short_crop_v11/"\n';assert new not in s;put(q,new+s);changed.add(m['qc'])
put(K/'MODELS.json',json.dumps(models,ensure_ascii=False,indent=2));changed.add('MODELS.json');reader=csv.DictReader(io.StringIO((K/'BODYGROUPS_ALL.csv').read_text()));fields=reader.fieldnames;rows=list(reader)
for row in rows:
 if row['model']=='female_wraith' and row['group']=='Hair' and row['index']=='7':row['label']=label
text=io.StringIO(newline='');writer=csv.DictWriter(text,fieldnames=fields,lineterminator='\n');writer.writeheader();writer.writerows(rows);put(K/'BODYGROUPS_ALL.csv',text.getvalue());changed.add('BODYGROUPS_ALL.csv')
# New local status is separate from historical published documents and receipts.
put(K/'WRAITH_SHORT_CROP_V11_LOCAL.md','# Local Wraith-only short crop V11\n\nThe user rejected Wraith V10 and requested a new natural short hairstyle. This local working revision replaces ONLY her removable Hair7 component, with a lower compact crown, real tapered forward short strands and rounded nape. No long centre-part comb. Native face/head/eyes, original Hair0-6, Hawke, all hats/external-hair copies,66 accepted belts, holsters, references and every other character remain unchanged.\n\nPNG masters under texture_sources/female_wraith/short_crop_v11_*.png; own material under addon/materials/models/gr/female_fix05/wraith_short_crop_v11. State counts and numeric body multipliers unchanged. The V10 root README/QA describe the published historical snapshot; this file and WRAITH_V11_LOCAL_SCOPE identify the newer local revision. Not published, not user-accepted, StudioMDL/GMod/flex not run.\n\nThe preview now approximates the ORIGINAL EyeRefract blue iris from the ORIGINAL eye texture and QC eye centres for both old and new. This is a renderer-only white-eye fix, not an asset or face edit.\n')
# Verify ALL unrelated source bytes, not just file names or the currently rendered model.
unchanged=0
for rel,h in expected.items():
 if rel not in changed:assert sha(K/rel)==h,('OUT_OF_SCOPE_CHANGE',rel);unchanged+=1
for r in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']:assert sha(K/r['file'])==r['sha256']
assert sha(B/'modelsrc/female_wraith/common/fix05_bare_scalp.smd')==expected['modelsrc/female_wraith/common/fix05_bare_scalp.smd']
report={'status':'LOCAL_INSTALLED_NOT_USER_ACCEPTED_NOT_PUBLISHED','starting_publication':'0c44005207d101de1de6a559f5b7bbd6c4be337c','only_model':'female_wraith','changed_published_files':sorted(changed),'new_material_and_PNG_files':sorted(added),'unchanged_published_source_files_sha256_verified':unchanged,'accepted_belts_sha256_verified':66,'all_Hawke_files_unchanged':True,'original_Wraith_head_face_eyes_original_hair_and_all_hats_holsters_unchanged':True,'references_and_other_models_unchanged':True,'state_counts_multipliers_changed':False,'native_compilation_GMod_flex':'NOT_RUN'};(P/'WRAITH_V11_INSTALL.json').write_text(json.dumps(report,indent=2));put(K/'WRAITH_V11_LOCAL_SCOPE.json',json.dumps(report,indent=2));newrows=[]
for p in sorted(K.rglob('*')):
 if p.is_file() and p.name!='FILES_SHA256.json':newrows.append({'file':p.relative_to(K).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
put(K/'FILES_SHA256.json',json.dumps({'revision':'WRAITH_SHORT_CROP_V11_LOCAL_NOT_FINAL_NOT_PUBLISHED','files':newrows},indent=2));print('WRAITH_V11_FOCUSED_INSTALL_PASS',len(changed),'changed published files;',unchanged,'published files unchanged;66 belts;all Hawke and native Wraith head/eyes preserved',flush=True)
