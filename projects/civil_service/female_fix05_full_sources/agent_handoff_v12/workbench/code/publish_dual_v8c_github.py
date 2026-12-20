"""Publish new full WORKING source archive as a non-destructive child of existing FIX05.
Does not replace old archive, edit FIX04, men, or any unrelated branch. No force push.
"""
from pathlib import Path
import os,subprocess,json,hashlib,shutil,urllib.request
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');W=Path('/var/tmp/gr_female_fix05_v8c_github');G=W/'repo';O=R/'publication_dual_v8c';REPO='DrStrasse/GroennerlandBackUpRepo';BR='characters/civil-service-women-full-fix05';BASE='88e526936eefaeaa80762a15493addb528401e80';PREFIX='projects/civil_service/female_fix05_full_sources';SUB='rework_dual_headwear_scalps_v8c';DEST=PREFIX+'/'+SUB
SSH=['ssh','-i','__SET_AUTHORIZED_SSH_KEY_PATH__','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=__SET_KNOWN_HOSTS_PATH__','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=25','-p','443'];env=os.environ.copy();env.update(PATH='/home/user/.local/bin:'+env.get('PATH',''),GIT_SSH_COMMAND=' '.join(SSH),GIT_LFS_SKIP_SMUDGE='1',GIT_TERMINAL_PROMPT='0');state={'published':False,'branch':BR,'source_parent_commit':BASE,'label':'WORKING_SOURCE_NOT_FINAL','prefix':DEST}
def run(*args,cwd=None):
 x=subprocess.run(list(args),cwd=cwd or (G if G.exists() else P),env=env,capture_output=True,text=True)
 if x.returncode:raise RuntimeError(' '.join(args[:2])+': '+x.stderr[-2000:])
 return x.stdout.strip()
def git(*args):return run('git',*args)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(**kw):
 state.update(kw);(P/'GITHUB_PUBLICATION_DUAL_V8C.json').write_text(json.dumps(state,indent=2));print(json.dumps(kw),flush=True)
def refs():return {b:a for a,b in (line.split('\t') for line in git('ls-remote','--heads','origin').splitlines())}
try:
 receipt=json.loads((P/'DELIVERY_RECEIPT_DUAL_V8C.json').read_text());full=Path(receipt['transient_archive_path']);assert receipt['all_source_member_hashes_verified'] and not receipt['native_acceptance'];assert full.is_file() and sha(full)==receipt['sha256'];assert not W.exists();W.mkdir()
 run('git','clone','--filter=blob:none','--no-checkout','--single-branch','--branch',BR,'ssh://git@ssh.github.com:443/'+REPO+'.git',str(G),cwd=W);assert git('rev-parse','HEAD')==BASE,'Remote branch has changed: inspect instead of overwriting'
 before=refs();assert before['refs/heads/'+BR]==BASE;git('sparse-checkout','init','--cone');git('sparse-checkout','set',PREFIX);git('checkout',BR);git('config','user.name','Arena Agent');git('config','user.email','arena-agent@users.noreply.github.com');run('git-lfs','install','--local');assert not git('status','--porcelain')
 dest=G/DEST;assert not dest.exists();dest.mkdir(parents=True)
 for src in O.iterdir():
  if not src.is_file():continue
  target=dest/src.name
  if src.suffix.lower()=='.zip':os.link(src,target)
  else:shutil.copy2(src,target)
 # Current source previews as small individually viewable JPEGs, never an obsolete PDF.
 review=dest/'scalp_source_previews';review.mkdir()
 for src in sorted((R/'candidate/review/dual_headwear_scalps_v8c').glob('*.jpg')):shutil.copy2(src,review/src.name)
 shutil.copy2(R/'candidate/review/dual_headwear_scalps_v8c/README.md',review/'README.md')
 (dest/'.gitattributes').write_text('*.zip filter=lfs diff=lfs merge=lfs -text\n*.jpg filter=lfs diff=lfs merge=lfs -text\n')
 root=G/PREFIX/'README.md';root.write_text('# Women-only FIX05 full editable sources\n\n## Latest: dual headwear + removable Hawke/Wraith scalps, V8c\n\n[Open the new complete source archive and current status](./'+SUB+'/README.md).\n\n**WORKING SOURCE SNAPSHOT, NOT FINAL VISUAL/NATIVE ACCEPTANCE.** Remaining03 beret contact,04/Hawke hair-rim details, Party/pose checks and rank-motion failures are explicitly documented. StudioMDL/GMod NOT RUN. Accepted66 waist belts and original owner holsters/heads/hairstyles unchanged.\n\nThis update adds a separate standalone full-source ZIP; it does not replace or rewrite the earlier archived ZIP/PDF. The ZIP and91-page PDF at this parent directory are the OLDER pre-dual FIX05 publication from88e526936eefaeaa80762a15493addb528401e80 and are retained as history, not current headwear evidence. FIX04 and men unchanged.\n')
 artifacts=[]
 for p in dest.rglob('*'):
  if p.is_file() and p.suffix.lower() in ['.zip','.jpg']:
   h=sha(p);obj=G/'.git/lfs/objects'/h[:2]/h[2:4]/h;obj.parent.mkdir(parents=True,exist_ok=True)
   if not obj.exists():os.link(p,obj)
   artifacts.append((p,h))
 git('add','--sparse','--',DEST,PREFIX+'/README.md');changed=git('diff','--cached','--name-only').splitlines();assert changed and all(n.startswith(DEST+'/') or n==PREFIX+'/README.md' for n in changed)
 for p,h in artifacts:assert 'oid sha256:'+h in git('show',':'+p.relative_to(G).as_posix())
 git('commit','-m','Publish full women FIX05 V8c WORKING sources: dual actual hats, removable Hawke/Wraith scalps, accepted belts unchanged; fit issues open, rank motion FAILED, native NOT RUN')
 commit=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==BASE;save(status='pushing',commit=commit,changed_files=len(changed),lfs_artifacts=len(artifacts),archive_sha256=receipt['sha256'],archive_bytes=receipt['bytes']);git('push','origin','HEAD:refs/heads/'+BR)
 after=refs();assert after['refs/heads/'+BR]==commit;assert {k:v for k,v in after.items() if k!='refs/heads/'+BR}=={k:v for k,v in before.items() if k!='refs/heads/'+BR};git('fetch','--no-tags','origin',BR);assert git('rev-parse','FETCH_HEAD')==commit
 for p in dest.rglob('*'):
  if not p.is_file():continue
  txt=git('show','FETCH_HEAD:'+p.relative_to(G).as_posix())
  if p.suffix.lower() in ['.zip','.jpg']:assert 'oid sha256:'+sha(p) in txt
  else:assert txt==p.read_text().strip(),p.name
 save(status='verifying_remote_downloads',published=True,unrelated_branches_unchanged=True,old_commit_and_archive_preserved=True)
 objects={h:p.stat().st_size for p,h in artifacts};auth=json.loads(run(*(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'])));href=auth['href'].rstrip('/');assert href in ['https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'];headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});payload={'operation':'download','transfers':['basic'],'objects':[{'oid':h,'size':size} for h,size in objects.items()]}
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=json.dumps(payload).encode(),headers=headers),timeout=90) as res:downloads=json.load(res)['objects']
 assert {o['oid'] for o in downloads}==set(objects);verified=[]
 for o in downloads:
  assert not o.get('error');action=o['actions']['download'];h=hashlib.sha256();size=0
  with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=180) as res:
   while c:=res.read(1048576):h.update(c);size+=len(c)
  assert h.hexdigest()==o['oid'] and size==objects[o['oid']];verified.append({'sha256':o['oid'],'bytes':size})
 baseurl='https://github.com/'+REPO;save(status='complete',published=True,all_remote_binary_downloads_sha256_verified=True,verified_downloads=verified,folder_url=baseurl+'/tree/'+commit+'/'+DEST,archive_url=baseurl+'/blob/'+commit+'/'+DEST+'/'+receipt['archive'],readme_url=baseurl+'/blob/'+commit+'/'+DEST+'/README.md')
except Exception as e:save(status='failed',error=type(e).__name__+' '+str(e)[:1800]);raise
