#!/usr/bin/env python3
"""Verify preserved packages and optionally restore disposable installs. Python 3.13 Linux x86_64 baseline."""
from pathlib import Path
import argparse,json,hashlib,subprocess,tarfile,os
R=Path(__file__).resolve().parents[1];p=argparse.ArgumentParser();p.add_argument('--verify',action='store_true');p.add_argument('--blender',action='store_true');p.add_argument('--wine-files',action='store_true');p.add_argument('--python-env',action='store_true');a=p.parse_args()
lock=json.loads((R/'toolchain/LOCK.json').read_text());checked=0
for row in lock['files']:
 f=R/row['path']
 if not f.is_file() or f.stat().st_size!=row['bytes']:raise SystemExit('Missing package or LFS pointer (run git lfs pull): '+str(f))
 h=hashlib.sha256()
 with f.open('rb') as s:
  for b in iter(lambda:s.read(1048576),b''):h.update(b)
 if h.hexdigest()!=row['sha256']:raise SystemExit('Package hash mismatch: '+str(f))
 checked+=1
print('PACKAGES_VERIFIED',checked)
if a.blender:
 dest=R/'.local/opt';dest.mkdir(parents=True,exist_ok=True)
 if not (dest/'blender-4.5.9-linux-x64/blender').is_file():
  with tarfile.open(R/'tools/packages/blender/blender-4.5.9-linux-x64.tar.xz') as tf:tf.extractall(dest,filter='data')
 subprocess.run([str(dest/'blender-4.5.9-linux-x64/blender'),'--version'],check=True)
if a.wine_files:
 dest=R/'.local/wine';dest.mkdir(parents=True,exist_ok=True)
 for f in sorted((R/'tools/packages/wine').glob('*.deb')):subprocess.run(['dpkg-deb','-x',str(f),str(dest)],check=True)
 env=os.environ.copy();env['LD_LIBRARY_PATH']=str(dest/'usr/lib/x86_64-linux-gnu');subprocess.run([str(dest/'usr/lib/wine/wine64'),'--version'],env=env,check=True)
 print('Wine files extracted. Version check only; rootless Crowbar GUI is NOT validated. Use native Windows or the documented container recipe.')
if a.python_env:
 dest=R/'.venv';subprocess.run([__import__('sys').executable,'-m','venv',str(dest)],check=True);subprocess.run([str(dest/'bin/python'),'-m','pip','install','--no-index','--find-links',str(R/'tools/packages/python'),'-r',str(R/'toolchain/requirements.txt')],check=True)
