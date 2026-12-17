from pathlib import Path
import zipfile,gzip,json,hashlib
from PIL import Image
R=Path(__file__).resolve().parent
assert len(list((R/'scenes').glob('*.blend')))==16
assert len(json.loads((R/'BUILD.json').read_text()))==16
assert len(json.loads((R/'SOURCE_QA.json').read_text()))==16
for p in (R/'visuals').glob('*.png'):
 with Image.open(p) as im:im.convert('RGB').save(p.with_suffix('.jpg'),quality=91,optimize=True)
rows=[]
for p in sorted((R/'visuals').glob('*.jpg')):rows.append({'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(R/'VISUAL_MANIFEST.json').write_text(json.dumps(rows,indent=2))
include=['README.md','README_RU.md','BUILD.json','SOURCE_QA.json','CAP_PATCH_QA.json','CAP_SCOPE_QA.json','VISUAL_REVIEW.json','VISUAL_MANIFEST.json','build_uniforms.py','check_and_render.py','check_cap_scope.py','patch_cap.py','preview_helpers.py','smd_io_v26.py','package.py','material_map.json','holster_components.json']
files=[R/n for n in include]
for d in ['scenes','cap','assets','decoded','references','visuals']:
 files += [p for p in (R/d).rglob('*') if p.is_file() and p.suffix!='.blend1' and (d!='visuals' or p.suffix=='.jpg')]
files += list((R/'draft').glob('*.smd.gz'))
p=R/'civil_service_uniform_v01_first_3d_pass.zip'
with zipfile.ZipFile(p,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for src in sorted(files):
  rel=src.relative_to(R).as_posix()
  if src.suffix=='.gz' and rel.endswith('.smd.gz'):
   with gzip.open(src,'rb') as inp,z.open(rel[:-3],'w',force_zip64=True) as out:
    import shutil;shutil.copyfileobj(inp,out)
  else:z.write(src,rel)
with zipfile.ZipFile(p) as z:
 assert z.testzip() is None
 smds=[n for n in z.namelist() if n.endswith('.smd')]
 assert len([n for n in smds if n.startswith('draft/')])==16
 members=len(z.namelist())
receipt={'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'zip_crc_test':'PASS','members':members,'blender_character_scenes':16,'blender_cap_scenes':4,'raw_smd_character_exports':16,'raw_smd_cap_exports':4,'individual_jpeg_views':len(rows),'status':'FIRST_3D_PASS_NOT_COMPILED'}
(R/'PACKAGE_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True)
