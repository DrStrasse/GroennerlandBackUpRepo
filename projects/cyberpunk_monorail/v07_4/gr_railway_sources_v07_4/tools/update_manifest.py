"""Run ONLY after intentional source edits, then rerun collision/source audits. Not a QA waiver."""
from pathlib import Path
import json,hashlib
R=Path(__file__).resolve().parents[1];files=[]
for p in sorted(R.rglob('*')):
 if p.is_file() and p.name!='source_manifest.json' and '__pycache__' not in p.parts and 'compile_logs' not in p.parts and 'addon' not in p.parts:
  files.append({'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(R/'source_manifest.json').write_text(json.dumps({'release':'V07.4','native_compiler_executed':False,'game_executed':False,'files':files},indent=2));print('Manifest updated; now rerun build_railway.py --dry-run and geometry audits')
