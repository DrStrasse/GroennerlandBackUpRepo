from pathlib import Path
import subprocess,os,json,hashlib,shutil,urllib.request
P=Path(__file__).resolve().parent;W=Path('/var/tmp/gr_uniform_fix02_github');G=W/'repo';REPO='DrStrasse/GroennerlandBackUpRepo';BR='characters/civil-service-uniform-fix02';BASEBR='characters/civil-service-uniform-fix01';BASE='4e3f349343d4ad34b47027a17ea03870f010cedd';PREFIX='projects/civil_service/uniform_fix02'
SSH=['ssh','-i','/home/user/.gr-github-auth/female_band_ed25519','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=/home/user/.gr-github-auth/known_hosts','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=25','-p','443'];env=os.environ.copy();env.update(PATH='/home/user/.local/bin:'+env.get('PATH',''),GIT_SSH_COMMAND=' '.join(SSH),GIT_LFS_SKIP_SMUDGE='1',GIT_TERMINAL_PROMPT='0');state={'published':False,'branch':BR}
def run(*args,cwd=None):
 p=subprocess.run(list(args),cwd=cwd or (G if G.exists() else P),env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError(' '.join(args[:2])+': '+p.stderr[-1600:])
 return p.stdout.strip()
def git(*args):return run('git',*args)
def sha(path):
 with path.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(**kwargs):
 state.update(kwargs);(P/'GITHUB_PUBLICATION.json').write_text(json.dumps(state,indent=2));print(json.dumps(kwargs),flush=True)
try:
 receipt=json.loads((P/'DELIVERY_RECEIPT.json').read_text());full=Path(receipt['transient_archive_path']);assert receipt['all_source_member_hashes_verified'];assert sha(full)==receipt['sha256'];assert not W.exists();W.mkdir()
 run('git','clone','--filter=blob:none','--no-checkout','--single-branch','--branch',BASEBR,'ssh://git@ssh.github.com:443/'+REPO+'.git',str(G),cwd=W)
 assert git('rev-parse','HEAD')==BASE
 refs=git('ls-remote','--heads','origin').splitlines();assert not any(x.endswith('refs/heads/'+BR) for x in refs)
 git('sparse-checkout','init','--cone');git('sparse-checkout','set',PREFIX);git('checkout','-b',BR,BASE);git('config','user.name','Arena Agent');git('config','user.email','arena-agent@users.noreply.github.com');run('git-lfs','install','--local');assert not git('status','--porcelain')
 dest=G/PREFIX;assert not dest.exists();dest.mkdir(parents=True)
 names=['README.md','QA_NOTES.md','DELIVERY_RECEIPT.json','FIX02_CUMULATIVE_SOURCE_PATCH.zip','FIX02_REVIEW.jpg','FILES_SHA256_FIX02.json','apply_patch.py','verify_sources_fix02.py','publish_github.py','package_fix02.py']
 names += [p.name for p in P.glob('*.py') if p.name not in names]
 names += [p.name for p in P.glob('*.json') if p.name not in names and p.name!='GITHUB_PUBLICATION.json']
 names += [p.relative_to(P).as_posix() for p in sorted((P/'QA').glob('*')) if p.suffix.lower() in ['.png','.jpg']]
 names += ['BODYGROUPS_FIX02.csv']
 for name in names:
  source=P/name;target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
 os.link(full,dest/full.name)
 shutil.copy2(P.parent/'USER_ERROR_REPORT.md',dest/'USER_ERROR_REPORT.md')
 diag=dest/'diagnostics';diag.mkdir()
 (diag/'README.md').write_text('Ранние экспериментальные поверхности не установлены в FIX02. Принята только отдельная WIP-производная с дополнительной подгонкой весов, без заявления об окончательной игровой приёмке. Исходные отчёты BAND_* указывают статус диагностической проверки. Два первых обзорных рендера 11 моделей упирались в память; контроль завершён последовательными одиночными рендерами.\n')
 (dest/'.gitattributes').write_text('*.blend filter=lfs diff=lfs merge=lfs -text\n*.zip filter=lfs diff=lfs merge=lfs -text\n*.jpg filter=lfs diff=lfs merge=lfs -text\n*.png filter=lfs diff=lfs merge=lfs -text\n*.npz filter=lfs diff=lfs merge=lfs -text\n')
 artifacts=[]
 for p in dest.rglob('*'):
  if not p.is_file():continue
  if p.suffix.lower() in ['.zip','.blend','.jpg','.png','.npz']:
   h=sha(p);obj=G/'.git/lfs/objects'/h[:2]/h[2:4]/h;obj.parent.mkdir(parents=True,exist_ok=True);os.link(p,obj) if not obj.exists() else None;artifacts.append((p,h))
 git('add','--sparse','--',PREFIX);changed=git('diff','--cached','--name-only').splitlines();assert changed and all(n.startswith(PREFIX+'/') for n in changed)
 for p,h in artifacts:assert 'oid sha256:'+h in git('show',':'+PREFIX+'/'+p.relative_to(dest).as_posix()),p.name
 git('commit','-m','Publish FIX02 WIP: 81 separate departmental source modules, own female epaulettes, 11 female army modules and pose-fitted bands; no native acceptance')
 commit=git('rev-parse','HEAD');save(status='pushing',commit=commit,files=len(changed),lfs_artifacts=len(artifacts));git('push','origin','HEAD:refs/heads/'+BR)
 after=git('ls-remote','--heads','origin').splitlines();assert set(refs).issubset(after) and commit+'\trefs/heads/'+BR in after;save(status='verifying_remote',published=True,existing_branches_unchanged=True)
 for p in dest.rglob('*'):
  if not p.is_file():continue
  text=git('show','HEAD:'+PREFIX+'/'+p.relative_to(dest).as_posix())
  if p.suffix.lower() in ['.zip','.blend','.jpg','.png','.npz']:assert 'oid sha256:'+sha(p) in text
  else:assert text==p.read_text().strip(),p.name
 objects={h:p.stat().st_size for p,h in artifacts};auth=json.loads(run(*(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'])));href=auth['href'].rstrip('/');assert href in ['https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'];headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});payload={'operation':'download','transfers':['basic'],'objects':[{'oid':h,'size':sz} for h,sz in objects.items()]}
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=json.dumps(payload).encode(),headers=headers),timeout=90) as response:downloads=json.load(response)['objects']
 assert {o['oid'] for o in downloads}==set(objects);verified=[]
 for o in downloads:
  assert not o.get('error');a=o['actions']['download'];h=hashlib.sha256();size=0
  with urllib.request.urlopen(urllib.request.Request(a['href'],headers=a.get('header',{})),timeout=120) as response:
   while c:=response.read(1048576):h.update(c);size+=len(c)
  assert h.hexdigest()==o['oid'] and size==objects[o['oid']];verified.append({'sha256':o['oid'],'bytes':size})
 save(status='complete',verified_downloads=verified,all_remote_binaries_sha256_verified=True,archive_url='https://github.com/'+REPO+'/blob/'+commit+'/'+PREFIX+'/'+receipt['archive'],gallery_url='https://github.com/'+REPO+'/tree/'+commit+'/'+PREFIX)
except Exception as e:save(status='failed',error=type(e).__name__+' '+str(e)[:1500]);raise
