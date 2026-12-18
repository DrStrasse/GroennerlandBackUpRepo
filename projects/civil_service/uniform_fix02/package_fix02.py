from pathlib import Path
import json,hashlib,zipfile,shutil,csv
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix02');K=R/'kit';B=Path('/var/tmp/gr_uniform_fix01/baseline');D=R/'delivery';D.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 if p.exists():p.unlink()
 p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(data)
assert json.loads((P/'BAND_VALIDATION.json').read_text())['native_gmod_tested']==False
assert len(list((P/'QA').glob('*_sleeve.png')))==22
# Install as explicitly labelled WIP: never silently replace a previously accepted release.
for f in sorted((R/'band_trial/modelsrc').rglob('*.smd')):put(K/f.relative_to(R/'band_trial'),f.read_bytes())
print('Installed 55 WIP band source meshes into separate FIX02 candidate',flush=True)
# Run strict geometry/scope audit before adding delivery-only metadata.
import subprocess
subprocess.run(['python',str(P/'validate_source.py')],check=True,cwd=P)
# Archive inherited top-level reports to avoid presenting their 70-model state as current.
keep={'MODELS.json'}
for f in list(K.iterdir()):
 if f.is_file() and f.suffix.lower() in ['.json','.csv','.md'] and f.name not in keep:
  dest=K/'reference/reports_before_fix02'/f.name;dest.parent.mkdir(parents=True,exist_ok=True)
  if dest.exists():dest.unlink()
  f.rename(dest)
put(K/'README.md',(P/'README.md').read_bytes());put(K/'verify_sources_fix02.py',(P/'verify_sources_fix02.py').read_bytes());put(K/'BODYGROUPS_ALL.csv',(P/'BODYGROUPS_FIX02.csv').read_bytes())
report_names=['SOURCE_VALIDATION.json','BAND_VALIDATION.json','BAND_POSE_WEIGHT_TRIAL.json','CONTINUOUS_BAND_TRIAL.json','QC_PREFLIGHT_FIX02.json','EPAULETTES_BUILD.json','ARMY_BUILD.json','RANK_MATERIAL_PATH_FIX.json']
for n in report_names:put(K/'qa_reports/fix02'/n,(P/n).read_bytes())
rows=[];delta=[]
for f in sorted(K.rglob('*')):
 if not f.is_file() or '__pycache__' in f.parts:continue
 rel=f.relative_to(K).as_posix();h=sha(f);r={'file':rel,'bytes':f.stat().st_size,'sha256':h};rows.append(r);old=B/rel
 if not old.exists() or old.stat().st_ino!=f.stat().st_ino and sha(old)!=h:delta.append(dict(r,baseline_sha256=sha(old) if old.exists() else None))
manifest={'status':'SOURCE_INTEGRITY_ONLY_NOT_NATIVE_ACCEPTANCE','models':81,'files':rows};put(K/'FILES_SHA256_FIX02.json',json.dumps(manifest,indent=2).encode());(P/'FILES_SHA256_FIX02.json').write_text(json.dumps(manifest,indent=2))
# Full one-archive deliverable lives on transient disk until uploaded; a compact cumulative
# checkpoint also persists in the workspace. The compact patch is for original V04 baseline.
full=D/'CIVIL_SERVICE_FIX02_ALL_SOURCES_WIP.zip'
with zipfile.ZipFile(full,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for r in rows:z.write(K/r['file'],r['file'])
 z.write(K/'FILES_SHA256_FIX02.json','FILES_SHA256_FIX02.json')
print('Full source archive written',full.stat().st_size,flush=True)
with zipfile.ZipFile(full) as check:
 for r in rows:
  h=hashlib.sha256()
  with check.open(r['file']) as f:
   while block:=f.read(1048576):h.update(block)
  assert h.hexdigest()==r['sha256'],r['file']
print('All full archive member hashes verified',flush=True)
patch=P/'FIX02_CUMULATIVE_SOURCE_PATCH.zip'
with zipfile.ZipFile(patch,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for r in delta:z.write(K/r['file'],'patch/'+r['file'])
 z.write(K/'FILES_SHA256_FIX02.json','patch/FILES_SHA256_FIX02.json');z.writestr('PATCH_MANIFEST.json',json.dumps(delta,indent=2));z.write(P/'README.md','README.md')
with zipfile.ZipFile(patch) as z:
 for r in delta:assert hashlib.sha256(z.read('patch/'+r['file'])).hexdigest()==r['sha256']
receipt={'archive':full.name,'transient_archive_path':str(full),'bytes':full.stat().st_size,'sha256':sha(full),'models':81,'all_source_member_hashes_verified':True,'source_files':len(rows)+1,'cumulative_patch':patch.name,'cumulative_patch_bytes':patch.stat().st_size,'cumulative_patch_sha256':sha(patch),'cumulative_patch_changed_or_added_files':len(delta),'patch_baseline':'original V04 complete commit 93071abc70a78f71b7b0e807070ba7471507e946, not applied fix01','native_compiled':False,'native_gmod_tested':False}
(P/'DELIVERY_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True)
