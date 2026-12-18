from pathlib import Path
import hashlib,json,zipfile
P=Path(__file__).resolve().parent;out=Path('/var/tmp/cw_v08_package');out.mkdir(exist_ok=True)
files=[P/n for n in ['README_RU.md','STATUS.md','build_v08.py','render_neck.py','validate_v08.py','make_review.py','package_v08.py']]
files+=list((P/'tools').glob('*.txt'))+list((P/'QA').glob('*.png'))
files += [P/'delivery'/n for n in ['Christoph_Waltz_Landa_HEAD_WIP_v08.blend','CW_HEAD_v08_NECK_COMPARISON.jpg','CW_HEAD_v08_NECK_PROFILE.jpg']]
files += [P/'work'/n for n in ['V08_NECK_DELTA.npz','BUILD_VALIDATION.json','REOPEN_AND_ANIMATION.json','VISUAL_REVIEW.json']]
archive=out/'CW_WALTZ_HEAD_WIP_v08.zip';hashes={str(p.relative_to(P)):hashlib.sha256(p.read_bytes()).hexdigest() for p in files}
with zipfile.ZipFile(archive,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in files:z.write(p,p.relative_to(P))
 z.writestr('MANIFEST_SHA256.json',json.dumps(hashes,indent=2))
with zipfile.ZipFile(archive) as z:
 assert z.testzip() is None
 for name,h in hashes.items():assert hashlib.sha256(z.read(name)).hexdigest()==h
report={'archive':archive.name,'bytes':archive.stat().st_size,'sha256':hashlib.sha256(archive.read_bytes()).hexdigest(),'members':len(hashes)+1,'member_sha256_verified':True,'status':'WIP_NOT_FINAL_LIKENESS_NO_NATIVE_GMOD','master_self_contained':True,'rebuild_requires_v07_v05_mask_v04_neck_source':True,'files':list(hashes)}
(P/'delivery/PACKAGE_RECEIPT.json').write_text(json.dumps(report,indent=2));print(json.dumps(report,indent=2))
