from pathlib import Path
import json,hashlib,zipfile
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_female_fix05/baseline_FIX04');K=Path('/var/tmp/gr_female_fix05/candidate');report=json.loads((P/'FITTINGS_INSTALLED_STAGE.json').read_text());files=report['changed_files']+['FILES_SHA256.json'];manifest=[];seen=set();zpath=P/'FIX05_HEAD_LEGS_CANDIDATE_CHECKPOINT.zip'
with zipfile.ZipFile(zpath,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for rel in files:
  p=K/rel;data=p.read_bytes();h=hashlib.sha256(data).hexdigest();payload='payload/'+h
  if h not in seen:z.writestr(payload,data);seen.add(h)
  old=B/rel;manifest.append({'file':rel,'sha256':h,'baseline_sha256':hashlib.sha256(old.read_bytes()).hexdigest() if old.exists() else None,'payload':payload})
 z.writestr('PATCH_MANIFEST.json',json.dumps({'status':'INTERMEDIATE_66_MODEL_HEAD_LEGS_CANDIDATE_NOT_FULL_FIX05','baseline_women_archive_SHA256':'3394460f3b04fb9f081ef1b31d875e38283a198b5bc8aaf0b54b88a0e5838404','files':manifest,'delete':report['deleted_files'],'ranks_17_not_installed':True,'native_compilation_and_GMod_not_passed':True},indent=2))
 for fn in ['FITTINGS_INSTALLED_STAGE.json','HEADWEAR_FIT_TRIAL_V2.json','HEADWEAR_FIT_PARTY_TRIAL.json','HEADWEAR_NORMAL_REPAIR.json','HEADWEAR_NORMAL_REPAIR_PARTY.json','HEADWEAR_CLEARANCE_DIAGNOSTIC.json','LEG_TONE_TRIAL.json','sources_after_fitting.log','compile_dry_run_after_fitting.txt']:z.write(P/fn,'reports/'+fn)
receipt={'file':zpath.name,'bytes':zpath.stat().st_size,'sha256':hashlib.sha256(zpath.read_bytes()).hexdigest(),'changed_paths':len(manifest),'unique_payloads':len(seen),'status':'NOT_FULL_SOURCES_NOT_FINISHED_FIX05'};(P/'FITTINGS_CHECKPOINT_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print(receipt,flush=True)
