"""Rebuild exact VTFs from saved Wraith V11 PNG masters after a runtime reset.
Extract WRAITH_V11_EDITABLE_INPUTS.tar.xz to R/wraith_short_crop_v11 first.
--edited allows intentional artist changes rather than historical identity verification.
"""
from pathlib import Path
import sys,json,struct,hashlib
from PIL import Image
import numpy as np
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');O=R/'wraith_short_crop_v11';s=(P/'refine_short_base_v10_textures.py').read_text();exec(s[s.index('def vtf('):s.index('from short_base_v10_texture_seams')]);m=json.loads((O/'WRAITH_V11_EDITABLE_MANIFEST.json').read_text());expected={r['file']:r['sha256'] for r in m['derived_VTFs']}
for suffix,kind,isnormal in [('', 'diffuse',False),('_n','normal',True)]:
 rel='addon/materials/models/gr/female_fix05/wraith_short_crop_v11/female_wraith_v11_short_crop'+suffix+'.vtf';p=O/rel;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(vtf(Image.open(O/f'female_wraith_v11_short_crop_{kind}.png'),isnormal));digest=hashlib.sha256(p.read_bytes()).hexdigest()
 if '--edited' not in sys.argv:assert digest==expected[rel],rel
 print('WRAITH_V11_PNG_VTF_EXACT',rel,digest,flush=True)
art=O/'art/short_blond_fibre_albedo.webp'
if art.exists():
 import shutil
 dest=R/'wraith_v11_art/short_blond_fibre_albedo.webp';dest.parent.mkdir(exist_ok=True);shutil.copy2(art,dest)
