from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];m=json.loads((R/'originals_manifest.json').read_text());errors=[]
for x in m['files']:
 p=R/x['path']
 if not p.is_file() or p.stat().st_size!=x['bytes'] or hashlib.sha256(p.read_bytes()).hexdigest()!=x['sha256']:errors.append(x['path'])
compiled=list((R/'originals/models').rglob('*.mdl'));assert all(p.stem.startswith('female_') for p in compiled)
assert not errors,errors
print('PASS:',len(m['files']),'original files byte-verified;',len(compiled),'female MDL; no male models')
