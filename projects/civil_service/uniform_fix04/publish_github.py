from pathlib import Path
import subprocess,os,json,hashlib,shutil,urllib.request
P=Path(__file__).resolve().parent;W=Path('/var/tmp/gr_uniform_fix04_github');G=W/'repo';REPO='DrStrasse/GroennerlandBackUpRepo';BR='characters/civil-service-uniform-fix04-band-rim';BASEBR='characters/civil-service-uniform-fix03-female-print';BASE='012f28de040edce26f77319bd85e8fd361a4c1e3';PREFIX='projects/civil_service/uniform_fix04'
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
 receipt=json.loads((P/'CHECKPOINT_RECEIPT.json').read_text());assert receipt['all_payload_hashes_verified'];assert sha(P/receipt['archive'])==receipt['sha256'];assert not W.exists();W.mkdir()
 run('git','clone','--filter=blob:none','--no-checkout','--single-branch','--branch',BASEBR,'ssh://git@ssh.github.com:443/'+REPO+'.git',str(G),cwd=W)
 assert git('rev-parse','HEAD')==BASE
 refs=git('ls-remote','--heads','origin').splitlines();assert not any(x.endswith('refs/heads/'+BR) for x in refs)
 git('sparse-checkout','init','--cone');git('sparse-checkout','set',PREFIX);git('checkout','-b',BR,BASE);git('config','user.name','Arena Agent');git('config','user.email','arena-agent@users.noreply.github.com');run('git-lfs','install','--local');assert not git('status','--porcelain')
 dest=G/PREFIX;assert not dest.exists();dest.mkdir(parents=True)
 names=['README.md','USER_REQUIREMENT.md','CHECKPOINT_RECEIPT.json','FIX04_FEMALE_BAND_RIM_SOURCE_CANDIDATE.zip','FIX04_RIM_FIRST_COMPARISON.jpg','FIX04_ALL_DEPARTMENTS_REVIEW.jpg','VALIDATION.json','VISUAL_REVIEW.json','RIM_BUILD.json','TEXTURE_LAYOUT.json','RIM_POSE_WEIGHT_FIT.json','GOVERNMENT_WEIGHT_REUSE.json','POSE_CLEARANCE.json','RENDER_RUN.json','RENDER_FILES.json','APPLY_CANDIDATE_TEST.json']
 names += [p.name for p in P.glob('*.py')]
 names += [p.relative_to(P).as_posix() for p in sorted((P/'review').glob('*.jpg'))]
 names += [p.relative_to(P).as_posix() for p in sorted((P/'artwork').glob('*.png'))]
 for name in names:
  source=P/name;target=dest/name;target.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(source,target)
 diag=dest/'diagnostics';diag.mkdir()
 (diag/'README.md').write_text('SOURCE WIP, NOT NATIVE ACCEPTANCE. Actual female band rim geometry replacement. Static textile print still undergoes pose-dependent curvature/proportion change. See VISUAL_REVIEW.json and POSE_CLEARANCE.json.\n')
 (dest/'.gitattributes').write_text('*.blend filter=lfs diff=lfs merge=lfs -text\n*.zip filter=lfs diff=lfs merge=lfs -text\n*.jpg filter=lfs diff=lfs merge=lfs -text\n*.png filter=lfs diff=lfs merge=lfs -text\n*.npz filter=lfs diff=lfs merge=lfs -text\n')
 artifacts=[]
 for p in dest.rglob('*'):
  if not p.is_file():continue
  if p.suffix.lower() in ['.zip','.blend','.jpg','.png','.npz']:
   h=sha(p);obj=G/'.git/lfs/objects'/h[:2]/h[2:4]/h;obj.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,obj);artifacts.append((p,h))
 git('add','--sparse','--',PREFIX);changed=git('diff','--cached','--name-only').splitlines();assert changed and all(n.startswith(PREFIX+'/') for n in changed)
 for p,h in artifacts:assert 'oid sha256:'+h in git('show',':'+PREFIX+'/'+p.relative_to(dest).as_posix()),p.name
 git('commit','-m','Checkpoint FIX04 female band upper-rim geometry: 55 closed strip meshes, continuous female print charts, fitted skin weights, 165 diagnostic poses; source WIP, not native acceptance')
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
