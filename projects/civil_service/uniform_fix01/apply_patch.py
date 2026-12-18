"""Apply the partial source checkpoint to an exact baseline, into a NEW directory.
Usage: python apply_patch.py /path/to/extracted_v04_baseline /path/to/new_candidate
This is not a model compiler or a finished game release.
"""
from pathlib import Path
import sys,json,zipfile,hashlib,shutil,os
P=Path(__file__).resolve().parent

def main():
 if len(sys.argv)!=3:raise SystemExit(__doc__)
 baseline=Path(sys.argv[1]).resolve();out=Path(sys.argv[2]).resolve()
 assert baseline.is_dir(),'Baseline directory is missing'
 assert not out.exists(),'Output must be a NEW directory; existing releases are never overwritten'
 assert baseline not in out.parents and out not in baseline.parents,'Directories must be separate'
 receipt=json.loads((P/'CHECKPOINT_RECEIPT.json').read_text());archive=P/receipt['archive']
 assert hashlib.file_digest(archive.open('rb'),'sha256').hexdigest()==receipt['sha256'],'Patch archive SHA mismatch'
 with zipfile.ZipFile(archive) as z:
  validation=json.loads(z.read('VALIDATION.json'));manifest=json.loads(z.read('PATCH_MANIFEST.json'));rows=validation['changed_files'];assert len(rows)==159
  assert {r['file'] for r in rows}=={r['path'] for r in manifest}
  for r in rows:
   rel=Path(r['file']);assert not rel.is_absolute() and '..' not in rel.parts
   src=baseline/rel;assert src.is_file(),str(rel)
   assert hashlib.file_digest(src.open('rb'),'sha256').hexdigest()==r['baseline_sha256'],f'Baseline differs: {rel}'
   assert hashlib.sha256(z.read('patch/'+r['file'])).hexdigest()==r['sha256']
  shutil.copytree(baseline,out,copy_function=shutil.copy2)
  for r in rows:
   dest=out/r['file'];dest.write_bytes(z.read('patch/'+r['file']))
  (out/'PARTIAL_FIX01_STATUS_RU.md').write_bytes(z.read('STATUS_RU.md'))
 print('Partial checkpoint applied to',out)
 print('NOT a finished release: band fitting, female project epaulettes and female army remain unfinished. No native GMod test.')
if __name__=='__main__':main()
