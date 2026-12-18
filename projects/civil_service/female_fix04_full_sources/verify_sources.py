"""Offline full-file integrity verification; no compiler or network access."""
from pathlib import Path
import json,hashlib,sys
R=Path(__file__).resolve().parent
def main():
 manifest=json.loads((R/'FILES_SHA256.json').read_text());errors=[]
 for row in manifest['files']:
  rel=Path(row['file'])
  if rel.is_absolute() or '..' in rel.parts:raise SystemExit('Unsafe manifest path')
  p=R/rel
  if not p.is_file():errors.append(str(rel)+': missing');continue
  with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  if p.stat().st_size!=row['bytes'] or h!=row['sha256']:errors.append(str(rel)+': hash/size mismatch')
 print('Verified files:',len(manifest['files']),'Errors:',len(errors))
 for error in errors:print(error)
 print('Integrity check only; no native compiler or game test.')
 return 1 if errors else 0
if __name__=='__main__':sys.exit(main())
