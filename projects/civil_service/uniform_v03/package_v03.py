from pathlib import Path
from PIL import Image
import json,zipfile,hashlib
R=Path(__file__).resolve().parent;packs=json.loads((R/'PACKS.json').read_text());build=json.loads((R/'BUILD.json').read_text());qa=json.loads((R/'FINAL_QA.json').read_text());assert len(packs)==14 and len(build)==200 and qa['status']=='PASS_SOURCE_CHECKS_NOT_GAME_ACCEPTANCE';assert (R/'VISUAL_REVIEW.json').exists()
for p in (R/'visuals').glob('*.png'):
 with Image.open(p) as im:im.convert('RGB').save(p.with_suffix('.jpg'),quality=93,optimize=True)
 p.unlink()
qa['delivered_bundle_renders']=[Path(n).with_suffix('.jpg').name for n in qa['delivered_bundle_renders']];(R/'FINAL_QA.json').write_text(json.dumps(qa,indent=2))
detail=json.loads((R/'DETAIL_PROOFS.json').read_text());detail['renders']=[Path(n).with_suffix('.jpg').name for n in detail['renders']];(R/'DETAIL_PROOFS.json').write_text(json.dumps(detail,indent=2))
images=[{'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted((R/'visuals').glob('*.jpg'))];(R/'VISUAL_MANIFEST.json').write_text(json.dumps(images,indent=2))
include=['README.md','USER_REMARKS_MEMORY.md','build_uniforms.py','build_roster.py','final_qa.py','fix_cap_emblems.py','extract_bands.py','detail_proofs.py','qa_worker.py','package_v03.py','preview_helpers.py','smd_io_v26.py','material_map.json','holster_components.json','ROSTER.json','HEAD_MATERIALS.json','HEAD_PROVENANCE.json','HEM_EDIT.json','PACKS.json','BUILD.json','FINAL_QA.json','CAP_EMBLEM_QA.json','BAND_PROVENANCE.json','DETAIL_PROOFS.json','VISUAL_MANIFEST.json','VISUAL_REVIEW.json']
files=[R/n for n in include]
for name in ['assets','decoded','references','cap/scenes','sources','original_government_bands']:
 files.extend(p for p in (R/name).rglob('*') if p.is_file())
archive=R/'uniform_v03_shared_sources.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(files):z.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as z:assert z.testzip() is None;members=len(z.namelist())
for pack in packs:
 p=R/'modelpacks'/pack['archive'];assert p.stat().st_size==pack['bytes'] and hashlib.sha256(p.read_bytes()).hexdigest()==pack['sha256']
 with zipfile.ZipFile(p) as z:assert z.testzip() is None
receipt={'status':'PACKAGED_NOT_GAME_COMPILED','models':14,'configurations':200,'male_configurations':24,'female_configurations':176,'blender_scenes':14,'per_model_archives':len(packs),'model_archives_total_bytes':sum(p['bytes'] for p in packs),'control_jpegs':len(images),'shared_archive':{'file':archive.name,'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'members':members,'crc':'PASS'},'all_model_archives_crc_verified':True,'all_source_checks':'PASS'};(R/'PACKAGE_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True)
