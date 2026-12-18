"""Deduplicate the cumulative checkpoint without omitting any resulting source file.
Unchanged baseline-identical additions use verified source-copy references; other
identical payloads are stored once by SHA256. The full one-archive ZIP is unchanged.
"""
from pathlib import Path
import json,zipfile,hashlib
P=Path(__file__).resolve().parent;K=Path('/var/tmp/gr_uniform_fix02/kit');B=Path('/var/tmp/gr_uniform_fix01/baseline');receipt=json.loads((P/'DELIVERY_RECEIPT.json').read_text());patch=P/receipt['cumulative_patch']
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
with zipfile.ZipFile(patch) as z:delta=json.loads(z.read('PATCH_MANIFEST.json'))
rows=json.loads((K/'FILES_SHA256_FIX02.json').read_text())['files'];lookup={r['sha256']:r['file'] for r in rows if (B/r['file']).is_file() and (B/r['file']).stat().st_size==r['bytes'] and sha(B/r['file'])==r['sha256']}
temp=patch.with_suffix('.tmp');stored=set()
with zipfile.ZipFile(temp,'w',zipfile.ZIP_DEFLATED,compresslevel=9) as z:
 for r in delta:
  if r['sha256'] in lookup:r['baseline_copy_from']=lookup[r['sha256']]
  else:
   payload='payload/'+r['sha256'];r['payload']=payload
   if payload not in stored:z.write(K/r['file'],payload);stored.add(payload)
 z.write(K/'FILES_SHA256_FIX02.json','FILES_SHA256_FIX02.json');z.writestr('PATCH_MANIFEST.json',json.dumps(delta,indent=2));z.write(P/'README.md','README.md')
with zipfile.ZipFile(temp) as z:
 for r in delta:
  assert (sha(B/r['baseline_copy_from']) if 'baseline_copy_from' in r else hashlib.sha256(z.read(r['payload'])).hexdigest())==r['sha256']
temp.replace(patch);receipt.update(cumulative_patch_bytes=patch.stat().st_size,cumulative_patch_sha256=sha(patch),cumulative_patch_format='SHA-deduplicated payloads and verified original-baseline file-copy references',cumulative_patch_all_payloads_or_baseline_copy_hashes_verified=True);(P/'DELIVERY_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print('COMPACT_CHECKPOINT',patch.stat().st_size,'bytes',len(stored),'unique payloads',sum('baseline_copy_from' in r for r in delta),'baseline copies',flush=True)
