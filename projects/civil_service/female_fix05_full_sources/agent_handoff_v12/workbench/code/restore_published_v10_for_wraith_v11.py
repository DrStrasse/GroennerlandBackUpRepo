"""Restore exact published V10 as immutable source; hardlink candidate separately.
No overwrite. No auth data is logged or persisted in the output package.
"""
from pathlib import Path
import os,json,hashlib,subprocess,urllib.request,zipfile,shutil
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');R.mkdir(exist_ok=True);B=R/'published_V10';K=R/'candidate';assert not B.exists() and not K.exists()
r=json.loads((P/'PUBLISHED_CURRENT_V10.json').read_text());repo='DrStrasse/GroennerlandBackUpRepo';ssh=['ssh','-i','__SET_AUTHORIZED_SSH_KEY_PATH__','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=__SET_KNOWN_HOSTS_PATH__','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=25','-p','443'];a=R/'archives/women_FIX05_short_hair_v10.zip';a.parent.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
if not a.exists():
 auth=json.loads(subprocess.check_output(ssh+['git@ssh.github.com','git-lfs-authenticate',repo+'.git','download'],text=True));headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body={'operation':'download','transfers':['basic'],'objects':[{'oid':r['archive_sha256'],'size':r['archive_bytes']}]}
 with urllib.request.urlopen(urllib.request.Request(auth['href'].rstrip('/')+'/objects/batch',data=json.dumps(body).encode(),headers=headers),timeout=90) as response:obj=json.load(response)['objects'][0]
 assert not obj.get('error');act=obj['actions']['download'];tmp=a.with_suffix('.partial')
 with urllib.request.urlopen(urllib.request.Request(act['href'],headers=act.get('header',{})),timeout=180) as response,tmp.open('wb') as f:
  while chunk:=response.read(1048576):f.write(chunk)
 assert tmp.stat().st_size==r['archive_bytes'] and sha(tmp)==r['archive_sha256'];tmp.rename(a)
assert a.stat().st_size==r['archive_bytes'] and sha(a)==r['archive_sha256'];print('PUBLISHED_V10_ARCHIVE_SHA_VERIFIED',flush=True);B.mkdir()
with zipfile.ZipFile(a) as z:
 for n in z.namelist():assert not Path(n).is_absolute() and '..' not in Path(n).parts
 z.extractall(B)
manifest=json.loads((B/'FILES_SHA256.json').read_text())
for row in manifest['files']:assert sha(B/row['file'])==row['sha256'],row['file']
shutil.copytree(B,K,copy_function=os.link);print('LATEST_PUBLISHED_V10_RESTORED',len(manifest['files']),'files; candidate hardlinks created; unlink before any write',flush=True)
