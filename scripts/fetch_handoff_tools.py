from pathlib import Path
import urllib.request,hashlib,json,tarfile
R=Path('/home/user');P=R/'tools/packages';records=[]
items=[('blender','https://download.blender.org/release/Blender4.5/blender-4.5.9-linux-x64.tar.xz'),('blender','https://download.blender.org/release/Blender4.5/blender-4.5.9.sha256'),('git_lfs','https://github.com/git-lfs/git-lfs/releases/download/v3.8.1/git-lfs-linux-amd64-v3.8.1.tar.gz')]
for folder,url in items:
 p=P/folder/url.rsplit('/',1)[1]
 if not p.exists():urllib.request.urlretrieve(url,p)
 h=hashlib.sha256(p.read_bytes()).hexdigest();records.append({'path':str(p.relative_to(R)),'url':url,'bytes':p.stat().st_size,'sha256':h});print('TOOL_CACHED',p.name,p.stat().st_size,h,flush=True)
checks=(P/'blender/blender-4.5.9.sha256').read_text();archive=P/'blender/blender-4.5.9-linux-x64.tar.xz';actual=hashlib.sha256(archive.read_bytes()).hexdigest();line=next(l for l in checks.splitlines() if archive.name in l);assert line.split()[0]==actual
lfs=P/'git_lfs/git-lfs-linux-amd64-v3.8.1.tar.gz';assert hashlib.sha256(lfs.read_bytes()).hexdigest()=='e72cf723a4a660438862282e8aecf3885fc8123e88bfcad534cf6b941a354b75'
for folder in ['SourceIO','BlenderSourceTools']:
 dest=P/'addons'/(folder+'.tar.gz')
 with tarfile.open(dest,'w:gz') as tf:tf.add(R/'tools'/folder,arcname=folder,filter=lambda i:None if any(x in {'.git','__pycache__'} for x in Path(i.name).parts) else i)
 records.append({'path':str(dest.relative_to(R)),'bytes':dest.stat().st_size,'sha256':hashlib.sha256(dest.read_bytes()).hexdigest(),'source':'Existing verified pinned vendored source; includes upstream license'})
(R/'toolchain/ARCHIVES.json').write_text(json.dumps(records,indent=2));print('HANDOFF_TOOL_ARCHIVES_COMPLETE',flush=True)
