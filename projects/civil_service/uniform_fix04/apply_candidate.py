"""Optional source-only trial, NOT an accepted release or a model compiler.
Usage: python apply_candidate.py /path/to/extracted_FIX03 /path/to/NEW_FIX04_trial
Requires the exact FIX03 source delivery, commit 012f28de040edce26f77319bd85e8fd361a4c1e3.
Never overwrites the input folder. The candidate retains unresolved visual/native QA.
"""
from pathlib import Path
import sys,json,hashlib,zipfile,shutil
P=Path(__file__).resolve().parent
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def safe(s):
 p=Path(s)
 if p.is_absolute() or '..' in p.parts:raise ValueError('Unsafe patch path')
 return p
def main():
 if len(sys.argv)!=3:raise SystemExit(__doc__)
 base=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve();assert base.is_dir() and not out.exists();assert base not in out.parents and out not in base.parents
 r=json.loads((P/'CHECKPOINT_RECEIPT.json').read_text());patch=P/r['archive'];assert sha(patch)==r['sha256']
 with zipfile.ZipFile(patch) as z:
  rows=json.loads(z.read('PATCH_MANIFEST.json'))['files']
  for row in rows:
   target=base/safe(row['file'])
   if row['baseline_sha256'] is None:assert not target.exists(),str(target)+' already exists'
   else:assert target.is_file() and sha(target)==row['baseline_sha256'],str(target)+' differs from FIX03'
   assert hashlib.sha256(z.read(row['payload'])).hexdigest()==row['sha256']
  shutil.copytree(base,out,copy_function=shutil.copy2)
  for row in rows:
   target=out/safe(row['file']);target.parent.mkdir(parents=True,exist_ok=True)
   if target.exists():target.unlink()
   target.write_bytes(z.read(row['payload']));assert sha(target)==row['sha256']
  (out/'FIX04_CANDIDATE_WARNING.md').write_text('EXPERIMENTAL FEMALE BAND RIM SOURCE CANDIDATE. Not final visual/native acceptance. The inherited FILES_SHA256_FIX02.json describes the older FIX02, not this modified trial. No native compiler/GMod was run.\n')
 print('Separate experimental source candidate created:',out)
 print('Not compiled, not visually accepted, not a replacement of the approved history.')
if __name__=='__main__':main()
