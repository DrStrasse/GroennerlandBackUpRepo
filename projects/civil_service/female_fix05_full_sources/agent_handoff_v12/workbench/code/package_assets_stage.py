"""First half of standalone FULL source ZIP; immutable source assets only.
Documentation/QA/checksum index are appended only after the current checks finish.
"""
from pathlib import Path
import zipfile,hashlib,json,time
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';A=R/'CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_SOURCES.zip.part';rows=[]
assert not A.exists(),'Refuse duplicate packaging work; inspect existing stage first'
with zipfile.ZipFile(A,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for folder in ['accessories','addon','modelsrc','reference','textures']:
  for p in sorted((K/folder).rglob('*')):
   if not p.is_file() or '__pycache__' in p.parts:continue
   rel=p.relative_to(K).as_posix();h=hashlib.sha256();size=0;info=zipfile.ZipInfo.from_file(p,rel);info.compress_type=zipfile.ZIP_DEFLATED
   with p.open('rb') as src,z.open(info,'w',force_zip64=True) as dst:
    while b:=src.read(1024*1024):h.update(b);size+=len(b);dst.write(b)
   rows.append({'file':rel,'bytes':size,'sha256':h.hexdigest()})
   if len(rows)%200==0:print('FULL_SOURCE_ASSETS_PACKED',len(rows),A.stat().st_size,flush=True)
(P/'ASSET_PACKAGE_STAGE.json').write_text(json.dumps({'archive':str(A),'files':rows,'status':'ASSETS_ONLY_DO_NOT_PUBLISH_UNTIL_FINAL_APPEND_AND_VERIFY'},indent=2));print('FULL_SOURCE_ASSET_ZIP_STAGE_COMPLETE',len(rows),A.stat().st_size,flush=True)
