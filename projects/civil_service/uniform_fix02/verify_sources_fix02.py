"""Verify delivered source files against their bundled hashes. No network, no writes,
no compiler invocation. Run from the extracted FIX02 source directory.
"""
from pathlib import Path
import hashlib,json,sys
R=Path(__file__).resolve().parent

def digest(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 manifest=R/'FILES_SHA256_FIX02.json'
 if not manifest.is_file():raise SystemExit('Run the copy bundled at the root of the FULL source archive.')
 rows=json.loads(manifest.read_text())['files'];errors=[]
 for i,r in enumerate(rows,1):
  rel=Path(r['file'])
  if rel.is_absolute() or '..' in rel.parts:raise SystemExit('Unsafe manifest path')
  p=R/rel
  if not p.is_file() or p.stat().st_size!=r['bytes'] or digest(p)!=r['sha256']:errors.append(r['file'])
  if i%500==0:print('Checked',i,'/',len(rows),flush=True)
 if errors:
  print('Missing or changed files:',*errors,sep='\n');raise SystemExit(1)
 models=json.loads((R/'MODELS.json').read_text());assert len(models)==81
 print('PASS:',len(rows),'source files match their delivered hashes; 81 departmental QC entries.')
 print('This verifies source integrity only, NOT native compilation or GMod runtime behaviour.')
if __name__=='__main__':main()
