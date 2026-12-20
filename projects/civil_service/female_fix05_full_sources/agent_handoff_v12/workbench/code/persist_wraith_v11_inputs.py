"""Lossless compact resume inputs for ONLY the new Wraith crop; not a model delivery.
Includes actual SMD, PNG masters, VMT, generated-material source and procedural support.
Derived VTFs have exact hashes and can be rebuilt from the PNG masters.
"""
from pathlib import Path
import json,hashlib,tarfile
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');O=R/'wraith_short_crop_v11'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
rels=['modelsrc/female_wraith/common/fix05_short_hair_base.smd','female_wraith_v11_short_crop_diffuse.png','female_wraith_v11_short_crop_normal.png','addon/materials/models/gr/female_fix05/wraith_short_crop_v11/female_wraith_v11_short_crop.vmt','crop_surface_v11.npz','crop_alpha_support_v11.npz','cranial_closure_v11.smd'];files=[(O/rel,rel) for rel in rels];files.append((R/'wraith_v11_art/short_blond_fibre_albedo.webp','art/short_blond_fibre_albedo.webp'));manifest={'status':'INTERNAL_EDITABLE_LOCAL_WRAITH_ONLY_NOT_FINAL_NOT_PUBLISHED','starting_publication':'0c44005207d101de1de6a559f5b7bbd6c4be337c','files':[{'file':rel,'bytes':p.stat().st_size,'sha256':sha(p)} for p,rel in files],'derived_VTFs':[],'material_source_note':'Art swatch is AI-generated; lossless WebP pixels verified identical to original generated PNG. The source face/head/eye assets are NOT generated or edited.','model_note':'Only additive Wraith Hair7 changed; all Hawke files and accepted belts/holsters preserved.'}
for p in sorted((O/'addon').rglob('*.vtf')):manifest['derived_VTFs'].append({'file':p.relative_to(O).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
(O/'WRAITH_V11_EDITABLE_MANIFEST.json').write_text(json.dumps(manifest,indent=2));a=P/'WRAITH_V11_EDITABLE_INPUTS.tar.xz'
with tarfile.open(a,'w:xz',preset=6) as tf:
 for p,rel in files:tf.add(p,arcname=rel)
 tf.add(O/'WRAITH_V11_EDITABLE_MANIFEST.json',arcname='WRAITH_V11_EDITABLE_MANIFEST.json')
with tarfile.open(a) as tf:
 for p,rel in files:assert hashlib.sha256(tf.extractfile(rel).read()).hexdigest()==sha(p)
r={'file':a.name,'bytes':a.stat().st_size,'sha256':sha(a),'members':len(files)+1,'purpose':'Exact editable local working inputs, not final model-file handoff; VTFs derived and verified separately'};(P/'WRAITH_V11_EDITABLE_INPUTS.json').write_text(json.dumps(r,indent=2));print('WRAITH_V11_EDITABLE_INPUTS_PERSISTED',r,flush=True)
