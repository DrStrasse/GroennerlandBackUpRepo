"""Compact full editable focused inputs: SMDs, PNG texture masters, VMTs and hat point patches.
VTFs are reproducibly derived from PNG masters; hashes are stored and verified.
This is a resume checkpoint, not a final FIX05 addon delivery.
"""
from pathlib import Path
import json,tarfile,hashlib
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');O=R/'short_base_v10c';I=R/'short_base_v9'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
manifest={'status':'FOCUSED_EDITABLE_INPUTS_NOT_FINAL_USER_ADDON_DELIVERY','approved_models':['female_hawke','female_wraith'],'base_publication':'9db453fe8fd081ba97299338f5aee3564ca919cd','files':[],'derived_VTF_files':[],'source_geometry':'V10c continuous radial sheet + preserved weighted lower-density cranial closure','normal_bake':'Native strand normals transformed into the new spherical tangent frames; subtle micro-fibre finish','originals_belts_holsters_external_hair_unchanged':True};files=[]
for ident in manifest['approved_models']:
 for rel in [f'modelsrc/{ident}/common/fix05_short_hair_base.smd',ident+'_v10_short_base_diffuse.png',ident+'_v10_short_base_normal.png',f'addon/materials/models/gr/female_fix05/short_base_v10/{ident}_v10_short_base.vmt']:
  f=O/rel;assert f.is_file();files.append((f,rel));manifest['files'].append({'file':rel,'bytes':f.stat().st_size,'sha256':sha(f)})
 for suffix in ['', '_n']:
  rel=f'addon/materials/models/gr/female_fix05/short_base_v10/{ident}_v10_short_base{suffix}.vtf';manifest['derived_VTF_files'].append({'file':rel,'bytes':(O/rel).stat().st_size,'sha256':sha(O/rel)})
patch=I/'native_hat_sparse_point_patches.json';assert patch.is_file();files.append((patch,'native_hat_sparse_point_patches.json'));manifest['files'].append({'file':'native_hat_sparse_point_patches.json','sha256':sha(patch),'bytes':patch.stat().st_size})
mp=O/'EDITABLE_V10_INPUT_MANIFEST.json';mp.write_text(json.dumps(manifest,indent=2));out=P/'SHORT_BASE_V10_PERSISTENT_INPUTS.tar.xz'
with tarfile.open(out,'w:xz',preset=6) as tf:
 for f,rel in files:tf.add(f,arcname=rel)
 tf.add(mp,arcname=mp.name)
with tarfile.open(out) as tf:
 for f,rel in files:assert hashlib.sha256(tf.extractfile(rel).read()).hexdigest()==sha(f)
receipt={'file':out.name,'bytes':out.stat().st_size,'sha256':sha(out),'contains':'two editable SMDs, four PNG masters, two VMTs, exact V9 native-hat point patches and source/derived asset SHA manifest','runtime_VTFs':'rebuild_short_base_v10_vtfs.py derives and verifies them exactly','status':'INTERNAL_RESUME_INPUTS_NOT_FINAL_USER_DELIVERY'};(P/'SHORT_BASE_V10_PERSISTENT_INPUTS.json').write_text(json.dumps(receipt,indent=2));print('V10_PERSISTED_EDITABLE_INPUTS',receipt,flush=True)
