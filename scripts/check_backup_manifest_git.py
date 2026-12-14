#!/usr/bin/env python3
"""Check every manifest SHA256 against a committed Git blob or its LFS pointer.
Usage: python check_backup_manifest_git.py /path/to/repository
For a full restored-payload check, also run `git lfs pull` and `git lfs fsck`.
"""
import hashlib,json,re,subprocess,sys
from pathlib import Path
root=Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve();m=json.loads((root/'BACKUP_MANIFEST.json').read_text())
p=subprocess.Popen(['git','cat-file','--batch'],cwd=root,stdin=subprocess.PIPE,stdout=subprocess.PIPE);plain=lfs=0
try:
 for r in m['files']:
  p.stdin.write(('HEAD:'+r['path']+'\n').encode());p.stdin.flush();header=p.stdout.readline().split()
  if len(header)!=3 or header[1]!=b'blob':raise RuntimeError('Missing committed blob: '+r['path'])
  n=int(header[2]);left=n;h=hashlib.sha256();small=bytearray()
  while left:
   b=p.stdout.read(min(1024*1024,left))
   if not b:raise RuntimeError('Unexpected end of Git object stream')
   h.update(b);left-=len(b)
   if n<1024:small.extend(b)
  assert p.stdout.read(1)==b'\n'
  if small.startswith(b'version https://git-lfs.github.com/spec/v1\n'):
   oid=re.search(rb'^oid sha256:([0-9a-f]{64})$',small,re.M);size=re.search(rb'^size (\d+)$',small,re.M)
   assert oid and size and oid.group(1).decode()==r['sha256'] and int(size.group(1))==r['bytes'],r['path']+' LFS pointer differs from source inventory';lfs+=1
  else:
   assert n==r['bytes'] and h.hexdigest()==r['sha256'],r['path']+' committed Git content differs from source inventory';plain+=1
 p.stdin.close();assert p.wait()==0
 print('MANIFEST_COMMITTED_HASHES_OK',len(m['files']),'plain',plain,'lfs_paths',lfs,flush=True)
except BaseException:
 p.kill();raise
