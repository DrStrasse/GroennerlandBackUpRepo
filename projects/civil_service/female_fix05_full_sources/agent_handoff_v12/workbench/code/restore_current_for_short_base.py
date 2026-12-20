from pathlib import Path
import json,zipfile
P=Path(__file__).resolve().parent
ns={'__file__':str(P/'restore_women_only.py')};exec((P/'restore_women_only.py').read_text().split('women=archive')[0],ns);archive=ns['archive'];R=ns['R'];sha=ns['sha']
for name,h,size,folder in [('women_FIX04.zip','3394460f3b04fb9f081ef1b31d875e38283a198b5bc8aaf0b54b88a0e5838404',754611213,'baseline_FIX04'),('women_FIX05_dual_v8c.zip','e4d09c04df8e09a25c0917e45af1aa7ab5195c958a736e6ee5feedb4d4770c00',1469132631,'candidate')]:
 root=R/folder;assert not root.exists(),'Do not overwrite working sources';a=archive(name,h,size);root.mkdir()
 with zipfile.ZipFile(a) as z:
  for n in z.namelist():assert not Path(n).is_absolute() and '..' not in Path(n).parts
  z.extractall(root);manifest=json.loads(z.read('FILES_SHA256.json'))
 for row in manifest['files']:assert sha(root/row['file'])==row['sha256'],row['file']
 print('RESTORED_VERIFIED',folder,len(manifest['files']),flush=True)
print('LATEST_PUBLISHED_DUAL_V8C_READY_FOR_ONLY_HAWKE_WRAITH_SHORT_BASE_CORRECTION',flush=True)
