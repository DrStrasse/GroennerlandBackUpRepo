from pathlib import Path
import json,zipfile,hashlib
P=Path(__file__).resolve().parent
ns={'__file__':str(P/'restore_women_only.py')};exec((P/'restore_women_only.py').read_text().split('women=archive')[0],ns);archive=ns['archive'];R=ns['R'];sha=ns['sha']
for name,h,size,folder in [('women_FIX04.zip','3394460f3b04fb9f081ef1b31d875e38283a198b5bc8aaf0b54b88a0e5838404',754611213,'baseline_FIX04'),('women_FIX05_published.zip','8cd6441766ccc2f94898c0e02c3ac2c08a7d39a7d0cbdda09d47d9b637fb8bcb',1076165425,'candidate')]:
 a=archive(name,h,size);root=R/folder;root.mkdir(exist_ok=True)
 with zipfile.ZipFile(a) as z:
  for f in z.namelist():assert not Path(f).is_absolute() and '..' not in Path(f).parts
  z.extractall(root)
  manifest=json.loads(z.read('FILES_SHA256.json'))
 for row in manifest['files']:assert sha(root/row['file'])==row['sha256'],row['file']
 print('RESTORED_FULL_SOURCE_ALL_FILES_VERIFIED',folder,len(manifest['files']),flush=True)
print('RESTORED_PUBLISHED_CANDIDATE_NOT_DUAL_REWORK_YET',flush=True)
