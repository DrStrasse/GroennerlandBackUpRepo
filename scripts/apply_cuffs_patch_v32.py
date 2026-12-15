"""Hash-guarded cumulative V32 source patch over unpacked V30 (V31 optional).
Default preflight is read-only. --apply backs up original inputs before atomic
replacement. --deduplicate-identical saves disk with hardlinks ONLY between newly
installed identical files; never hardlinks payload/ZIP files into the target.
If using deduplication, edit a file by atomic replacement to keep variants separate.
"""
from pathlib import Path
import argparse,json,hashlib,shutil,os,tempfile

def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def atomic_copy(src,dst,link_to=None):
 fd,tmp=tempfile.mkstemp(prefix='.v32_patch_',dir=dst.parent);os.close(fd);tmp=Path(tmp)
 try:
  if link_to is None:shutil.copyfile(src,tmp)
  else:tmp.unlink();os.link(link_to,tmp)
  os.replace(tmp,dst)
 finally:
  if tmp.exists():tmp.unlink()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('v30_folder',type=Path);p.add_argument('--apply',action='store_true');p.add_argument('--deduplicate-identical',action='store_true');a=p.parse_args();here=Path(__file__).resolve().parent;manifest=json.loads((here/'PATCH_MANIFEST.json').read_text());root=a.v30_folder.resolve();checks=[];seenpayload={}
 for row in manifest['replacements']:
  rel=Path(row['path']);assert not rel.is_absolute() and '..' not in rel.parts,'Unsafe target path';payload=Path(row['payload']);assert not payload.is_absolute() and '..' not in payload.parts,'Unsafe payload path';src=here/payload;dst=root/rel;assert dst.resolve().is_relative_to(root),'Target escapes source tree';assert src.is_file(),'Missing payload'
  if row['sha256'] not in seenpayload:assert digest(src)==row['sha256'],'Corrupt payload';seenpayload[row['sha256']]=True
  assert dst.is_file(),'Missing V30 input '+str(rel);old=digest(dst);assert old in [row['base_sha256'],row['sha256']],'Unexpected input hash; refusing overwrite: '+str(rel);checks.append((row,src,dst,old))
 print('PREFLIGHT PASS:',len(checks),'target inputs,',len(seenpayload),'unique payloads.')
 if not a.apply:return
 # Back up ALL original inputs before replacing any. Identical backup content
 # shares an independent backup inode, not any mutable source/payload inode.
 backups={}
 for row,src,dst,old in checks:
  if old==row['sha256']:continue
  backup=root/'_patch_backups/v32_patch1'/row['path'];backup.parent.mkdir(parents=True,exist_ok=True)
  if backup.exists():assert digest(backup)==old,'Unexpected existing backup'
  elif old in backups:os.link(backups[old],backup)
  else:shutil.copy2(dst,backup);backups[old]=backup
 installed={};receipts=[]
 for row,src,dst,old in checks:
  if old==row['sha256']:receipts.append({'path':row['path'],'status':'already_applied','sha256':old});continue
  link_to=installed.get(row['sha256']) if a.deduplicate_identical else None;atomic_copy(src,dst,link_to);assert digest(dst)==row['sha256'];installed[row['sha256']]=dst;receipts.append({'path':row['path'],'status':'applied','sha256':row['sha256'],'backup':'_patch_backups/v32_patch1/'+row['path']})
 receipt={'patch':manifest['patch'],'replacements':receipts,'base_manifest_unchanged':True,'deduplicated_installed_files':a.deduplicate_identical,'note':'Original V30 manifest describes the unpatched base; PATCH_MANIFEST and this receipt describe 73 replacements. Compiler/game not run.'};(root/'PATCH_V32_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print('V32 PATCH APPLIED. Recompile 12 human service QCs and the unified cyborg QC. Field QCs unchanged.')
if __name__=='__main__':main()
