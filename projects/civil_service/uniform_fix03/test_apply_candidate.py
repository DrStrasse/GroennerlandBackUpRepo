from pathlib import Path
import sys,json,os,shutil,zipfile
import apply_candidate as app
P=Path(__file__).resolve().parent;B=Path('/var/tmp/gr_uniform_fix02/kit');O=Path('/var/tmp/gr_uniform_fix03/apply_test');assert not O.exists();copytree=shutil.copytree

def links(src,dst,symlinks=False,ignore=None,copy_function=None,ignore_dangling_symlinks=False,dirs_exist_ok=False):return copytree(src,dst,symlinks,ignore,os.link,ignore_dangling_symlinks,dirs_exist_ok)
app.shutil.copytree=links;sys.argv=['apply_candidate.py',str(B),str(O)];app.main();count=0
with zipfile.ZipFile(P/'FIX03_FEMALE_PRINT_SOURCE_CANDIDATE.zip') as z:
 for r in json.loads(z.read('PATCH_MANIFEST.json'))['files']:
  assert app.sha(O/r['file'])==r['sha256'];count+=1
  if r['baseline_sha256']:assert app.sha(B/r['file'])==r['baseline_sha256']
(P/'APPLY_CANDIDATE_TEST.json').write_text(json.dumps({'status':'PASS','changed_and_added_output_hashes_verified':count,'original_fix02_unchanged':True,'native_tested':False,'copy_test_uses_space_saving_hardlinks_with_unlink_before_output_writes':True},indent=2));print('FIX03_CANDIDATE_APPLICATION_PASS',count,flush=True)
