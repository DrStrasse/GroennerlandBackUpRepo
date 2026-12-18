"""Persist the exact source-only female print candidate; not a finished release."""
from pathlib import Path
import json,zipfile,hashlib
P=Path(__file__).resolve().parent;K=Path('/var/tmp/gr_uniform_fix03/kit');r=json.loads((P/'VALIDATION.json').read_text());rows=r['changed_files']+r['added_files'];out=P/'FIX03_FEMALE_PRINT_SOURCE_CANDIDATE.zip';seen=set()
with zipfile.ZipFile(out,'w',zipfile.ZIP_LZMA) as z:
 for rec in rows:
  rec['payload']='payload/'+rec['sha256']
  if rec['payload'] not in seen:z.write(K/rec['file'],rec['payload']);seen.add(rec['payload'])
 z.writestr('PATCH_MANIFEST.json',json.dumps({'baseline_commit':r['baseline_commit'],'status':'SOURCE_CANDIDATE_NOT_FINAL_VISUAL_OR_NATIVE_ACCEPTANCE','files':rows},indent=2));z.write(P/'README.md','README.md');z.write(P/'FEMALE_PRINT_BAKE.json','FEMALE_PRINT_BAKE.json');z.write(P/'FEMALE_UPRIGHT_TRIAL.json','FEMALE_UPRIGHT_TRIAL.json');z.write(P/'PARTY_UNIQUE_UV.json','PARTY_UNIQUE_UV.json')
with zipfile.ZipFile(out) as z:
 for rec in rows:assert hashlib.sha256(z.read(rec['payload'])).hexdigest()==rec['sha256']
with out.open('rb') as f:digest=hashlib.file_digest(f,'sha256').hexdigest()
(P/'CHECKPOINT_RECEIPT.json').write_text(json.dumps({'archive':out.name,'bytes':out.stat().st_size,'sha256':digest,'files':len(rows),'unique_payloads':len(seen),'all_payload_hashes_verified':True,'baseline_commit':r['baseline_commit'],'native_tested':False,'status':'SOURCE_CANDIDATE_NOT_FINAL_VISUAL_OR_NATIVE_ACCEPTANCE'},indent=2));print('FIX03_SOURCE_CANDIDATE_PERSISTED',out.stat().st_size,'bytes',flush=True)
