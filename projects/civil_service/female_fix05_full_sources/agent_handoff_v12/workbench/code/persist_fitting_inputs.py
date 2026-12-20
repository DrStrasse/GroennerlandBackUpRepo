from pathlib import Path
import zipfile,hashlib,json
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');out=P/'FIX05_FITTING_INPUTS_CHECKPOINT.zip';rows=[]
with zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for folder in [R/'head_trial_v3',R/'leg_trial/addon/materials']:
  for p in sorted(folder.rglob('*')):
   if not p.is_file():continue
   data=p.read_bytes();rel=p.relative_to(R).as_posix();h=hashlib.sha256(data).hexdigest();z.writestr(rel,data);rows.append({'file':rel,'sha256':h})
 z.writestr('INPUTS_MANIFEST.json',json.dumps({'status':'MINIMAL_RECONSTRUCTION_INPUTS_NOT_FINAL_OR_FULL_SOURCE_ARCHIVE','files':rows,'restore_in_transient_root':'gr_female_fix05','requires_exact_verified_FIX04_baseline':True,'rebuild_sequence':['restore_inputs.py (do not overwrite existing successful restored work)','apply_collar.py on fresh candidate only','extract head_trial_v3 and leg_trial folders from this checkpoint into transient root','install_fitting_candidate.py on stageA candidate','verify_sources.py on candidate'],'expected_candidate_files_manifest_SHA256':hashlib.sha256((R/'candidate/FILES_SHA256.json').read_bytes()).hexdigest(),'full_candidate_patch_transient_only':'FIX05_HEAD_LEGS_CANDIDATE_CHECKPOINT.tar.xz'},indent=2))
 for fn in ['apply_collar.py','install_fitting_candidate.py','FITTINGS_INSTALLED_STAGE.json','FITTINGS_PREFLIGHT.json','HEADWEAR_NORMAL_REPAIR.json','HEADWEAR_NORMAL_REPAIR_PARTY.json','LEG_TONE_TRIAL.json']:z.write(P/fn,'reconstruction_scripts_and_reports/'+fn)
 z.write(R/'candidate/FILES_SHA256.json','EXPECTED_CANDIDATE_FILES_SHA256.json')
receipt={'file':out.name,'bytes':out.stat().st_size,'sha256':hashlib.sha256(out.read_bytes()).hexdigest(),'input_payloads':len(rows),'not_full_FIX05':True};(P/'FITTING_INPUTS_CHECKPOINT_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print(receipt,flush=True)
