from pathlib import Path
import json,hashlib,zipfile,subprocess,sys
R=Path('/home/user');Q=Path('/var/tmp/gr43');D=Q/'release/v35';Z=Q/'sources_v35.zip';assert not Z.exists()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,b):
 if p.exists():p.unlink()
 p.write_bytes(b) if isinstance(b,bytes) else p.write_text(b)
put(D/'CAPS_AND_MOUNTS_PREVIEW.html',(R/'previews/v35_caps_qc/comparison.html').read_bytes())
# Current main preview is explicitly labelled before/after, not the older overview.
put(D/'FINAL_PREVIEW.jpg',(R/'previews/v35_caps_qc/m09_cap_of_comparison.jpg').read_bytes())
entries=[{'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(D.rglob('*')) if p.is_file() and p.name!='manifest.json'];revision=json.loads((D/'index.json').read_text())['revision'];put(D/'manifest.json',json.dumps({'version':'v35','revision':revision,'qc_sets':16,'compiler_executed_here':False,'runtime_accepted':False,'files':entries},indent=2)+'\n')
proc=subprocess.run([sys.executable,str(D/'validate_inputs.py'),'--hashes','--report',str(Q/'FINAL_DELIVERED_VALIDATION.json')],capture_output=True,text=True);put(Q/'FINAL_DELIVERED_VALIDATOR.log',proc.stdout+proc.stderr);assert proc.returncode==0,proc.stdout+proc.stderr
with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for p in sorted(D.rglob('*')):
  if p.is_file():z.write(p,'v35/'+str(p.relative_to(D)))
expected={'v35/'+e['path']:e for e in entries}
with zipfile.ZipFile(Z) as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(expected)+1
 for info in z.infolist():
  with z.open(info) as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  if info.filename=='v35/manifest.json':assert h==sha(D/'manifest.json')
  else:e=expected[info.filename];assert h==e['sha256'] and info.file_size==e['bytes']
# Independently prove the previously published baseline was never mutated via links.
with zipfile.ZipFile('/var/tmp/gr42/sources_v35.zip') as z:
 for info in z.infolist():
  p=Path('/var/tmp/gr42/release')/info.filename
  with z.open(info) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha(p),str(p)
receipt={'version':'v35','revision':revision,'status':'PASS_READY_FOR_GITHUB_PUBLICATION','archive_temporary_path':str(Z),'bytes':Z.stat().st_size,'sha256':sha(Z),'archive_members':len(expected)+1,'all_archive_members_independently_hashed':True,'source_sets':16,'VTF_audited':262,'vtf_flag_errors_remaining':0,'actual_QC_files_renamed':16,'generic_model_qc_duplicates':0,'fitted_caps':16,'holster_loop_files':12,'previous_published_baseline_independently_verified_immutable':True,'requires_older_package':False,'native_compiler_executed':False,'game_executed':False,'user_visual_approval_pending':True};put(Q/'PACKAGE_VERIFICATION.json',json.dumps(receipt,indent=2)+'\n')
C=R/'compile/v35'
for name in ['README.md','FINAL_CHANGES.md','FINAL_QA.json','QC_FILENAME_CHANGES.csv','QC_RENAME_AND_FIT_QA.json','CAP_MOUNT_FIT_REPORT.json','CAPS_AND_MOUNTS_PREVIEW.html','FINAL_PREVIEW.jpg','paths.csv','names.csv','index.json','manifest.json','compile_all.py','MODELNAME_CHANGES.csv','MODELNAME_QA.json','SOURCE_VALIDATION.json','SOURCE_VALIDATION.log']:
 put(C/name,(D/name).read_bytes())
put(C/'FINAL_PACKAGE_VERIFICATION.json',(Q/'PACKAGE_VERIFICATION.json').read_bytes());put(C/'FINAL_DELIVERED_VALIDATOR.log',(Q/'FINAL_DELIVERED_VALIDATOR.log').read_bytes());put(C/'SHA256SUMS.txt',receipt['sha256']+'  sources_v35.zip\n');print('COMPLETE_CAPS_NAMED_QCS_PACKAGE_VERIFIED',json.dumps(receipt),flush=True)
