from pathlib import Path
import hashlib,json,zipfile
P=Path(__file__).resolve().parent;out=Path('/var/tmp/cw_v07_package');out.mkdir(exist_ok=True)
files=[P/n for n in ['README_RU.md','STATUS.md','build_v07.py','make_hair_texture.py','render_sculpt.py','render_matched.py','validate_v07.py','make_review.py','make_reference_review.py','package_v07.py']]
files+=list((P/'tools').glob('*.txt'))+list((P/'QA').glob('*.png'))+list((P/'textures').glob('*.png'))
files += [P/'delivery'/n for n in ['Christoph_Waltz_Landa_HEAD_WIP_v07.blend','CW_HEAD_v07_COMPARISON.jpg','CW_HEAD_v07_HAIR_VIEWS.jpg','CW_HEAD_v07_REFERENCES.jpg']]
files += [P/'work'/n for n in ['V07_HEAD_DELTA.npz','BUILD_VALIDATION.json','REOPEN_AND_ANIMATION.json','VISUAL_REVIEW.json']]
files += list((P/'research').glob('*.json'))
archive=out/'CW_WALTZ_HEAD_WIP_v07.zip';hashes={str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in files:z.write(p,p.relative_to(P))
 z.writestr('MANIFEST_SHA256.json',json.dumps(hashes,indent=2))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for name,h in hashes.items():assert hashlib.sha256(z.read(name)).hexdigest()==h
report={'archive':archive.name,'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'members':len(hashes)+1,'member_sha256_verified':True,'status':'WIP_NOT_FINAL_LIKENESS_NO_NATIVE_GMOD','master_self_contained':True,'rebuild_requires_immutable_v06_and_v05_mask':True,'files':list(hashes)}
(P/'delivery/PACKAGE_RECEIPT.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
