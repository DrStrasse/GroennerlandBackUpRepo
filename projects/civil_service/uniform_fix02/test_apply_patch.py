"""Test the exact applicator using a space-saving hardlinked baseline copy.
The production applicator uses copy2; each replacement explicitly unlinks first.
"""
from pathlib import Path
import sys,shutil,os,json,hashlib,subprocess
import apply_patch as app
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_uniform_fix01/baseline');O=Path('/var/tmp/gr_uniform_fix02/apply_test');assert not O.exists()
original=shutil.copytree

def copy_link(src,dst,symlinks=False,ignore=None,copy_function=None,ignore_dangling_symlinks=False,dirs_exist_ok=False):
 return original(src,dst,symlinks,ignore,os.link,ignore_dangling_symlinks,dirs_exist_ok)
app.shutil.copytree=copy_link;sys.argv=['apply_patch.py',str(B),str(O)];app.main()
# Verifies all 4,455 delivered files; baseline source matches checked again afterward.
subprocess.run(['python',str(O/'verify_sources_fix02.py')],check=True,cwd=O)
import zipfile
with zipfile.ZipFile(P/'FIX02_CUMULATIVE_SOURCE_PATCH.zip') as z:
 rows=json.loads(z.read('PATCH_MANIFEST.json'))
 for r in rows:
  if r['baseline_sha256']:
   with (B/r['file']).open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==r['baseline_sha256']
(P/'APPLY_PATCH_TEST.json').write_text(json.dumps({'status':'PASS','all_delivered_source_hashes_verified_after_application':True,'original_baseline_unchanged':True,'test_copy_strategy':'hardlink originals, unlink every changed output before writing; production copy2','native_compiled':False},indent=2));print('APPLICATOR_AND_BASELINE_INTEGRITY_PASS',flush=True)
