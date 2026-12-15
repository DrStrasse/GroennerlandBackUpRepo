"""Stdlib-only, hash-guarded additive patch installer for an UNPACKED V30 RC1.
Default is read-only preflight. Explicit --apply saves old input and atomically
replaces one SMD. Does not edit QC/materials, model namespace or base manifest.
"""
from pathlib import Path
import argparse,json,hashlib,shutil,os,tempfile

def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('v30_folder',type=Path);p.add_argument('--apply',action='store_true');a=p.parse_args();here=Path(__file__).resolve().parent;manifest=json.loads((here/'PATCH_MANIFEST.json').read_text());root=a.v30_folder.resolve();checks=[]
 for r in manifest['replacements']:
  rel=Path(r['path']);assert not rel.is_absolute() and '..' not in rel.parts,'Unsafe relative path';src=here/'replacement'/rel;dst=root/rel;assert dst.resolve().is_relative_to(root),'Destination escapes target tree';assert src.is_file() and digest(src)==r['sha256'],'Patch payload corrupted';assert dst.is_file(),'Missing V30 input '+str(rel);old=digest(dst);assert old in [r['base_sha256'],r['sha256']],'Target is not the expected V30 input; refusing overwrite: '+str(rel);checks.append((r,src,dst,old))
 if not a.apply:
  print('PREFLIGHT PASS: payload and base hashes match. Add --apply to install.');return
 receipts=[]
 for r,src,dst,old in checks:
  if old==r['sha256']:receipts.append({'path':r['path'],'status':'already_applied','sha256':old});continue
  backup=root/'_patch_backups/v31_patch1'/r['path'];backup.parent.mkdir(parents=True,exist_ok=True)
  if backup.exists():assert digest(backup)==r['base_sha256'],'Unexpected previous backup'
  else:shutil.copy2(dst,backup)
  fd,tmp=tempfile.mkstemp(prefix='.v31_patch_',dir=dst.parent);os.close(fd)
  try:
   shutil.copyfile(src,tmp);assert digest(Path(tmp))==r['sha256'];os.replace(tmp,dst)
  finally:
   if Path(tmp).exists():Path(tmp).unlink()
  receipts.append({'path':r['path'],'status':'applied','sha256':digest(dst),'backup':str(backup.relative_to(root))})
 receipt={'patch':manifest['patch'],'base_version':'v30_rc1','replacements':receipts,'base_manifest_unchanged':True,'note':'Base manifest intentionally describes original V30; this receipt and PATCH_MANIFEST describe the single changed file. Compiler/game not run.'};(root/'PATCH_V31_RECEIPT.json').write_text(json.dumps(receipt,indent=2));print('PATCH APPLIED. Recompile the unified cyborg model. Original input saved under _patch_backups/v31_patch1/.')
if __name__=='__main__':main()
