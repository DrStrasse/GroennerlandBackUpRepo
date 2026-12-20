"""Restore immutable published current60 source inputs for an expanded agent handoff.
No model edits. Authentication stays outside the export and is never logged.
"""
from pathlib import Path
import json,hashlib,subprocess,urllib.request,zipfile
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');R.mkdir(exist_ok=True);K=R/'handoff_source_current_v12';r=json.loads((P/'PUBLISHED_CURRENT_WITHOUT_WRAITH_V12.json').read_text());assert not K.exists();repo='DrStrasse/GroennerlandBackUpRepo';ssh=['ssh','-i','__SET_AUTHORIZED_SSH_KEY_PATH__','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=__SET_KNOWN_HOSTS_PATH__','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=25','-p','443'];a=R/'archives/current_without_wraith_v12.zip';a.parent.mkdir(exist_ok=True)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
if not a.exists():
 auth=json.loads(subprocess.check_output(ssh+['git@ssh.github.com','git-lfs-authenticate',repo+'.git','download'],text=True));href=auth['href'].rstrip('/');assert href in ['https://lfs.github.com/'+repo,'https://github.com/'+repo+'.git/info/lfs'];headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});payload={'operation':'download','transfers':['basic'],'objects':[{'oid':r['archive_sha256'],'size':r['archive_bytes']}]}
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=json.dumps(payload).encode(),headers=headers),timeout=90) as response:o=json.load(response)['objects'][0]
 assert not o.get('error');act=o['actions']['download'];tmp=a.with_suffix('.partial')
 with urllib.request.urlopen(urllib.request.Request(act['href'],headers=act.get('header',{})),timeout=180) as response,tmp.open('wb') as f:
  while b:=response.read(1048576):f.write(b)
 assert tmp.stat().st_size==r['archive_bytes'] and sha(tmp)==r['archive_sha256'];tmp.rename(a)
assert a.stat().st_size==r['archive_bytes'] and sha(a)==r['archive_sha256'];print('CURRENT_V12_ARCHIVE_SHA_PASS',flush=True);K.mkdir()
with zipfile.ZipFile(a) as z:
 for n in z.namelist():assert not Path(n).is_absolute() and '..' not in Path(n).parts
 z.extractall(K)
manifest=json.loads((K/'FILES_SHA256.json').read_text())
for row in manifest['files']:assert sha(K/row['file'])==row['sha256'],row['file']
models=json.loads((K/'MODELS.json').read_text());assert len(models)==60 and all(m['model']!='female_wraith' for m in models);print('CURRENT_V12_EXPANDED_SOURCE_READY',len(manifest['files']),'manifest files',len(models),'QC',flush=True)
