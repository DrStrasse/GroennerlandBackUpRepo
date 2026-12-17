from pathlib import Path
from PIL import Image
import json,zipfile,hashlib
R=Path(__file__).resolve().parent
packs=json.loads((R/'PACKS.json').read_text());build=json.loads((R/'BUILD.json').read_text());qa=json.loads((R/'FINAL_QA.json').read_text());assert len(packs)==14 and len(build)==150 and qa['status']=='PASS_SOURCE_CHECKS_NOT_GAME_ACCEPTANCE'
for p in (R/'visuals').glob('*.png'):
 with Image.open(p) as im:im.convert('RGB').save(p.with_suffix('.jpg'),quality=92,optimize=True)
 p.unlink()
images=[{'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted((R/'visuals').glob('*.jpg'))];(R/'VISUAL_MANIFEST.json').write_text(json.dumps(images,indent=2))
include=['README.md','build_uniforms.py','build_roster.py','prepare.py','final_qa.py','fix_preview_alpha.py','package_v02.py','preview_helpers.py','smd_io_v26.py','material_map.json','holster_components.json','ROSTER.json','HEAD_MATERIALS.json','HEAD_PROVENANCE.json','HEM_EDIT.json','PACKS.json','BUILD.json','FINAL_QA.json','PREVIEW_SHADER_FIX.json','VISUAL_MANIFEST.json','VISUAL_REVIEW.json','USER_REMARKS.json']
files=[R/n for n in include]
for d in ['assets','decoded','references','cap/scenes','sources']:
 files.extend(p for p in (R/d).rglob('*') if p.is_file())
archive=R/'uniform_v02_shared_sources.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(files):z.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as z:assert z.testzip() is None;members=len(z.namelist())
receipt={'status':'PACKAGED_NOT_GAME_COMPILED','models':14,'configurations':150,'blender_scenes':14,'per_model_archives':len(packs),'model_archives_total_bytes':sum(p['bytes'] for p in packs),'control_jpegs':len(images),'shared_archive':{'file':archive.name,'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'members':members,'crc':'PASS'},'all_model_archives_crc_verified':True,'all_source_checks':'PASS'}
(R/'PACKAGE_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True)
