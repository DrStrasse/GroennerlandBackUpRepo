from pathlib import Path
from PIL import Image
import json,zipfile,hashlib,struct
R=Path(__file__).resolve().parent;S=R/'source';packs=json.loads((R/'PACKS.json').read_text());qa=json.loads((R/'FINAL_QA.json').read_text());assert len(packs)==14 and sum(p['variant_count'] for p in packs)==200 and qa['status']=='PASS_SOURCE_CHECKS_NOT_GAME_ACCEPTANCE';assert (R/'VISUAL_REVIEW.json').exists()
for p in (R/'visuals').glob('*.png'):
 with Image.open(p) as im:im.convert('RGB').save(p.with_suffix('.jpg'),quality=94,optimize=True)
 p.unlink()
images=[{'file':p.name,'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted((R/'visuals').glob('*.jpg'))];(R/'VISUAL_MANIFEST.json').write_text(json.dumps(images,indent=2))
for layoutfile in (R/'textures').glob('*.json'):
 item=json.loads(layoutfile.read_text());name=item['name'];im=Image.open(R/'textures'/(name+'.png')).convert('RGBA');raw=(R/'materials/models/gr/uniform_v04'/(name+'.vtf')).read_bytes();assert raw[:4]==b'VTF\0' and struct.unpack_from('<III',raw,4)==(7,2,80);assert raw[80:]==im.tobytes() and all(a==255 for a in im.getchannel('A').getdata())
files=[R/n for n in ['README.md','USER_REMARKS_MEMORY.md','RECOVERY.json','CAP_MOUNT_QA.json','PACKS.json','FINAL_QA.json','VISUAL_MANIFEST.json','VISUAL_REVIEW.json','patch_models.py','paint_band_texture.py','fit_cap_mount.py','verify_one.py','qa_worker.py','package_v04.py']]
for n in ['README_SOURCE.md','ROSTER.json','PACKS.json','HEAD_MATERIALS.json','HEAD_PROVENANCE.json','CAP_EMBLEM_QA.json','BAND_PROVENANCE.json','HEM_EDIT.json','smd_io_v26.py','material_map.json','holster_components.json']:
 files.append(S/n)
for d in ['source/assets','source/decoded','source/references','source/cap/scenes','source/sources','source/original_government_bands','textures','materials']:
 files.extend(p for p in (R/d).rglob('*') if p.is_file())
archive=R/'uniform_v04_shared_sources.zip'
with zipfile.ZipFile(archive,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in files:z.write(p,p.relative_to(R).as_posix())
with zipfile.ZipFile(archive) as z:assert z.testzip() is None;members=len(z.namelist())
for pack in packs:
 p=R/'modelpacks'/pack['archive'];assert hashlib.sha256(p.read_bytes()).hexdigest()==pack['sha256']
 with zipfile.ZipFile(p) as z:assert z.testzip() is None
receipt={'status':'PACKAGED_SOURCE_REVISION_NOT_GAME_ACCEPTED','models':14,'configurations':200,'per_model_archives':14,'total_model_bytes':sum(p['bytes'] for p in packs),'control_jpegs':len(images),'new_print_textures':28,'shared_archive':{'file':archive.name,'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'members':members,'crc':'PASS'},'all_archives_crc_sha256_verified':True,'all_source_checks':'PASS','PNG_VTF_pixels_and_opaque_alpha':'IDENTICAL_VERIFIED'};(R/'PACKAGE_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print(json.dumps(receipt),flush=True)
