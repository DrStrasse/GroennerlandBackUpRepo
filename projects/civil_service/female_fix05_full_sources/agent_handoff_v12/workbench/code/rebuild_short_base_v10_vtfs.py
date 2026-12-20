"""Host Python: reconstruct exact VTFs from the editable V10 PNG masters.
Extract SHORT_BASE_V10_PERSISTENT_INPUTS.tar.xz into /var/tmp/gr_female_fix05/short_base_v10c first.
Default verifies identity to the saved working sources. --edited skips historical SHA assertions after intentional artist edits.
"""
from pathlib import Path
import sys,json,hashlib,struct
import numpy as np
from PIL import Image
P=Path(__file__).resolve().parent;O=Path('/var/tmp/gr_female_fix05/short_base_v10c');s=(P/'refine_short_base_v10_textures.py').read_text();exec(s[s.index('def vtf('):s.index('from short_base_v10_texture_seams')]);manifest=json.loads((O/'EDITABLE_V10_INPUT_MANIFEST.json').read_text());expected={r['file']:r['sha256'] for r in manifest['derived_VTF_files']}
for ident in manifest['approved_models']:
 for suffix,source,isnormal in [('', '_diffuse.png',False),('_n','_normal.png',True)]:
  rel=f'addon/materials/models/gr/female_fix05/short_base_v10/{ident}_v10_short_base{suffix}.vtf';p=O/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(vtf(Image.open(O/(ident+'_v10_short_base'+source)),isnormal));digest=hashlib.sha256(p.read_bytes()).hexdigest()
  if '--edited' not in sys.argv:assert digest==expected[rel],('REBUILT_VTF_MISMATCH',rel)
  print('EDITABLE_PNG_TO_VTF_VERIFIED',rel,digest,flush=True)
