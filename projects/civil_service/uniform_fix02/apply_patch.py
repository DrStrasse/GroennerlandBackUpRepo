"""Apply the cumulative FIX02 source checkpoint to ORIGINAL V04 complete sources.
Usage: python apply_patch.py /path/to/original_v04 /path/to/NEW_fix02
NOT for applied fix01. Never writes to the input folder. Not a model compiler.
"""
from pathlib import Path
import sys,json,zipfile,hashlib,shutil
P=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def safe(name):
 p=Path(name)
 if p.is_absolute() or '..' in p.parts:raise ValueError('Unsafe archive path')
 return p
def main():
 if len(sys.argv)!=3:raise SystemExit(__doc__)
 base=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();assert base.is_dir() and not out.exists();assert base not in out.parents and out not in base.parents
 receipt=json.loads((P/'DELIVERY_RECEIPT.json').read_text());patch=P/receipt['cumulative_patch'];assert sha(patch)==receipt['cumulative_patch_sha256']
 with zipfile.ZipFile(patch) as z:
  rows=json.loads(z.read('PATCH_MANIFEST.json'))
  for r in rows:
   rel=safe(r['file']);p=base/rel
   if r['baseline_sha256'] is not None:assert p.is_file() and sha(p)==r['baseline_sha256'],str(rel)+' differs from original V04'
   else:assert not p.exists(),str(rel)+' already exists: use original V04 baseline'
   if 'baseline_copy_from' in r:assert sha(base/safe(r['baseline_copy_from']))==r['sha256']
   else:assert hashlib.sha256(z.read(r['payload'])).hexdigest()==r['sha256']
  shutil.copytree(base,out,copy_function=shutil.copy2)
  for r in rows:
   dest=out/safe(r['file']);dest.parent.mkdir(parents=True,exist_ok=True)
   if dest.exists():dest.unlink()
   dest.write_bytes((base/safe(r['baseline_copy_from'])).read_bytes() if 'baseline_copy_from' in r else z.read(r['payload']))
  (out/'FILES_SHA256_FIX02.json').write_bytes(z.read('FILES_SHA256_FIX02.json'))
  # Historic root reports were moved, not current reports. Remove only exact duplicates
  # of the moved copies; no model or material source is deleted.
  archived=out/'reference/reports_before_fix02'
  if archived.exists():
   for old in archived.iterdir():
    root=out/old.name
    if root.is_file() and root.name not in ['MODELS.json','README.md'] and sha(root)==sha(old):root.unlink()
 print('Applied cumulative WIP sources to',out)
 print('Run verify_sources_fix02.py there. No native compilation or GMod acceptance is implied.')
if __name__=='__main__':main()
