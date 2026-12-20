"""Restore exact approved FIX05 inputs into transient storage; never overwrite FIX04."""
from pathlib import Path
import subprocess,json,urllib.request,hashlib,zipfile,re,shutil,os
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');A=R/'archives';A.mkdir(parents=True,exist_ok=True)
SSH=['ssh','-i','__SET_AUTHORIZED_SSH_KEY_PATH__','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=__SET_KNOWN_HOSTS_PATH__','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=25','-p','443']
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def archive(name,h,size):
 p=A/name
 if not p.exists():
  auth=json.loads(subprocess.check_output(SSH+['git@ssh.github.com','git-lfs-authenticate','DrStrasse/GroennerlandBackUpRepo.git','download'],text=True));endpoint=auth['href'].rstrip('/');assert endpoint in ['https://lfs.github.com/DrStrasse/GroennerlandBackUpRepo','https://github.com/DrStrasse/GroennerlandBackUpRepo.git/info/lfs'];headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'})
  req=urllib.request.Request(endpoint+'/objects/batch',data=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':h,'size':size}]}).encode(),headers=headers)
  with urllib.request.urlopen(req,timeout=90) as res:obj=json.load(res)['objects'][0]
  assert not obj.get('error');action=obj['actions']['download'];temp=p.with_suffix('.part')
  with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=180) as res,temp.open('wb') as f:
   while b:=res.read(4*1024*1024):f.write(b)
  assert temp.stat().st_size==size and sha(temp)==h;temp.rename(p)
 assert p.stat().st_size==size and sha(p)==h;print('INPUT_ARCHIVE_SHA_PASS',name,flush=True);return p
women=archive('women_FIX04.zip','3394460f3b04fb9f081ef1b31d875e38283a198b5bc8aaf0b54b88a0e5838404',754611213);B=R/'baseline_FIX04'
if not B.exists():
 with zipfile.ZipFile(women) as z:
  for name in z.namelist():assert not Path(name).is_absolute() and '..' not in Path(name).parts
  z.extractall(B)
rows=json.loads((B/'FILES_SHA256.json').read_text())['files']
for row in rows:assert sha(B/row['file'])==row['sha256'],row['file']
print('WOMEN_BASELINE_ALL_FILES_VERIFIED',len(rows),flush=True)

K=R/'candidate'
if not K.exists():shutil.copytree(B,K,copy_function=os.link)
print('BASELINE_CANDIDATE_READY',flush=True)
