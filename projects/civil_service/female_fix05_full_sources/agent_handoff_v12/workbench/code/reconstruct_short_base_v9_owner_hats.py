"""Blender-Python: reconstruct and verify exact 36 hat sources from sparse V9 patches.
Extract SHORT_BASE_V9_PERSISTENT_INPUTS.tar.xz to R/short_base_v9 first.
Requires immutable published women_FIX05_dual_v8c.zip and restored baseline tools.
"""
from pathlib import Path
import sys,json,zipfile,copy,hashlib
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');B=R/'baseline_FIX04';O=R/'short_base_v9';sys.path.insert(0,str(B/'tools'));from smd_io_v26 import read_smd,write_smd
ns={'__file__':str(P/'fit_headwear_dual.py')};exec((P/'fit_headwear_dual.py').read_text().split('mods=')[0],ns);remake=ns['remake_normals']
patch=O/'native_hat_sparse_point_patches.json'
if not patch.exists():patch=R/'short_base_v9_persistent/native_hat_sparse_point_patches.json'
with zipfile.ZipFile(R/'archives/women_FIX05_dual_v8c.zip') as z:
 for row in json.loads(patch.read_text()):
  raw=z.read(row['file']);assert hashlib.sha256(raw).hexdigest()==row['source_sha256'];temp=O/'hat_reconstruction_temp.smd';temp.write_bytes(raw);d=read_smd(temp);old=copy.deepcopy(d)
  for ma,tr in d['triangles']:
   for v in tr:
    xyz=row['positions'].get(' '.join(v[1:4]),v[1:4]);v[1:4]=[f'{float(x):.7f}' for x in xyz]
  remake(d,old);dst=O/row['file'];dst.parent.mkdir(parents=True,exist_ok=True);write_smd(dst,d);assert hashlib.sha256(dst.read_bytes()).hexdigest()==row['output_sha256'],row['file'];print('EXACT_V9_OWNER_HAT_RESTORED',row['file'],flush=True)
temp.unlink(missing_ok=True)
