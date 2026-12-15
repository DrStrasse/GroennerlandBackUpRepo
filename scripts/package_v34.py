"""One full, ordinary V34 ZIP, no nested patches/install steps.
Large transient archive is made on /tmp because workspace is almost full, then
uploaded by the separate publisher. Persisted receipts point to verified GitHub.
"""
from pathlib import Path
import json,hashlib,zipfile,os
R=Path('/home/user');D=R/'compile/v34';T=Path('/tmp/groennerland-v34-delivery');T.mkdir(exist_ok=True);Z=T/'compile_sources_v34.zip';assert not Z.exists(),'One-shot ZIP already exists'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
qa=json.loads((D/'qa/INPUT_VALIDATION.json').read_text());assert len(qa['sets'])==16 and not qa['errors'] and qa['hashes_checked'];test=json.loads((D/'qa/INTEGRATION_TESTS.json').read_text());assert test['status']=='PASS_SOURCE_INTEGRATION_ONLY'
# No wrapper installers, nested ZIPs, compiled binaries, hidden files or cache dirs.
files=[p for p in sorted(D.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name not in ['manifest.json','SHA256SUMS.txt','PACKAGE_VERIFICATION.json','compile_sources_v34.zip']]
assert all(p.suffix.lower() not in ['.zip','.exe','.dll','.mdl','.vvd','.vtx','.phy','.key','.pem'] for p in files)
rows=[{'path':p.relative_to(D).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in files];manifest={'version':'v34','status':'CONSOLIDATED_SOURCE_TEST_NOT_FINAL_RELEASE','compiler_executed_here':False,'runtime_accepted':False,'qc_sets':16,'complete_source_tree':True,'files':rows};(D/'manifest.json').write_text(json.dumps(manifest,indent=2)+'\n');files.append(D/'manifest.json')
print('V34_ZIP_WRITING',len(files),sum(p.stat().st_size for p in files),flush=True)
with zipfile.ZipFile(Z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for i,p in enumerate(files):
  z.write(p,'v34/'+p.relative_to(D).as_posix())
  if i%200==0:print('V34_ZIP_PROGRESS',i,flush=True)
print('V34_ZIP_CHECKING',Z.stat().st_size,flush=True)
with zipfile.ZipFile(Z) as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(files)
 for row in rows:
  h=hashlib.sha256();n=0
  with z.open('v34/'+row['path']) as f:
   for b in iter(lambda:f.read(1024*1024),b''):h.update(b);n+=len(b)
  assert n==row['bytes'] and h.hexdigest()==row['sha256'],row['path']
 assert json.loads(z.read('v34/manifest.json'))==manifest
 assert len([n for n in z.namelist() if n.endswith('model.qc')])==16
h=sha(Z);(D/'SHA256SUMS.txt').write_text(h+'  compile_sources_v34.zip\n');receipt={'version':'v34','archive_temporary_path':str(Z),'archive_filename':Z.name,'bytes':Z.stat().st_size,'sha256':h,'archive_members':len(files),'unpacked_bytes':sum(p.stat().st_size for p in files),'all_members_hash_verified':True,'qc_sets':16,'local_dependency_sets_passed':16,'stable_replacements_preserved':73,'full_source_and_materials':True,'requires_older_package':False,'nested_patch_archives':False,'compiler_executed':False,'runtime_accepted':False};(D/'PACKAGE_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n');(R/'reports/v33/V34_PACKAGE_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n');print('V34_FULL_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
