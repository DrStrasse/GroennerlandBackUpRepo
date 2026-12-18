from pathlib import Path
import json,hashlib,zipfile
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_uniform_fix02');K=R/'kit';B=Path('/var/tmp/gr_uniform_fix01/baseline');D=R/'delivery'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rows=json.loads((K/'FILES_SHA256_FIX02.json').read_text())['files'];delta=[]
for r in rows:
 f=K/r['file'];old=B/r['file']
 if not old.exists() or old.stat().st_ino!=f.stat().st_ino and sha(old)!=r['sha256']:delta.append(dict(r,baseline_sha256=sha(old) if old.exists() else None))
full=D/'CIVIL_SERVICE_FIX02_ALL_SOURCES_WIP.zip'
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
