#!/usr/bin/env python3
"""Workspace -> existing private GitHub backup. SSH only; never stores tokens.
The private deploy key and trusted known_hosts must already be in /tmp.
Run as a background process; progress is in backup/github_backup_status.json.
"""
from pathlib import Path
import os,sys,json,subprocess,hashlib,time,shutil,re,urllib.request,traceback
ROOT=Path('/home/user');STAGE=ROOT/'.cache/groennerland-github-stage'
STATUS=ROOT/'backup/github_backup_status.json'
REPO='DrStrasse/GroennerlandBackUpRepo';REMOTE='git@github.com:'+REPO+'.git'
SSH=['ssh','-i','/tmp/groennerland-github-backup-key','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=/tmp/groennerland-github-known-hosts','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=15','-p','443']
ENV=os.environ.copy();ENV['PATH']=str(ROOT/'.local/bin')+':'+ENV.get('PATH','');ENV['GIT_SSH_COMMAND']=' '.join(SSH+['-o','Hostname=ssh.github.com']);ENV['GIT_TERMINAL_PROMPT']='0'
SCOPE=['audit_output','decompiled','design','forces_output','forces_source','google_drive','groenner_output','groenner_source','models_source','output','project_notes','scripts','tools','uploads','backup']
SKIP_DIRS={'.git','__pycache__','.cache','.venv','node_modules','.ssh'}
SKIP_NAMES={'.env','.netrc','.git-credentials','credentials','id_rsa','id_ed25519','github_backup_status.json'}
BINARY=['*.blend','*.blend1','*.zip','*.7z','*.rar','*.png','*.jpg','*.jpeg','*.webp','*.vtf','*.vvd','*.vtx','*.mdl','*.phy','*.tga','*.dds','*.pdf','*.mp4','*.dll','*.so','*.a','*.exe','*.pyd','*.woff','*.ttf']
state={'repository':REPO,'remote':REMOTE,'started_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'phase':'starting','complete':False,'copied_files':0,'copied_bytes':0,'notes_checkpoint':None,'assets_commit':None,'skipped':[]}
def status(phase=None,**kw):
 if phase:state['phase']=phase
 state.update(kw);state['updated_at']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime());tmp=STATUS.with_suffix('.tmp');tmp.write_text(json.dumps(state,ensure_ascii=False,indent=2));tmp.replace(STATUS)
def log(message):print(message,flush=True)
def git(*args,capture=False):
 p=subprocess.run(['git',*args],cwd=STAGE,env=ENV,text=True,stdout=subprocess.PIPE if capture else None,stderr=subprocess.PIPE if capture else None)
 if p.returncode:raise RuntimeError('Git operation failed: '+args[0]+' (exit '+str(p.returncode)+')')
 return p.stdout.strip() if capture else None
def allowed(p):
 return not p.is_symlink() and p.name not in SKIP_NAMES and not p.name.startswith('.env.') and not p.name.endswith(('.pem','.key','.p12','.pfx'))
def enumerate_files():
 out=[ROOT/'GROENNERLAND_MEMORY.md']
 for name in SCOPE:
  for d,ds,fs in os.walk(ROOT/name):
   ds[:]=sorted(x for x in ds if x not in SKIP_DIRS)
   for fn in sorted(fs):
    p=Path(d)/fn
    if allowed(p):out.append(p)
    else:state['skipped'].append(p.relative_to(ROOT).as_posix())
 return out
def copy_and_hash(p):
 rel=p.relative_to(ROOT);dest=STAGE/rel;dest.parent.mkdir(parents=True,exist_ok=True);h=hashlib.sha256();size=0
 # Streaming copy and hash in ONE source pass; no private keys or hidden credential directories enumerated.
 with p.open('rb') as src,dest.open('wb') as out:
  for chunk in iter(lambda:src.read(1024*1024),b''):
   out.write(chunk);h.update(chunk);size+=len(chunk)
   if size%(8*1024*1024)==0:status(current_file=rel.as_posix(),current_file_bytes=size)
 shutil.copystat(p,dest);state['copied_files']+=1;state['copied_bytes']+=size
 return {'path':rel.as_posix(),'bytes':size,'sha256':h.hexdigest()}
def no_secrets_text_check(paths):
 pat=re.compile(rb'(github_pat_[A-Za-z0-9_]{40,}|gh[pousr]_[A-Za-z0-9]{30,}|-----BEGIN (?:OPENSSH |RSA |EC |DSA )?PRIVATE KEY-----)')
 hits=[]
 for p in paths:
  if p.suffix.lower() in {'.py','.md','.txt','.json','.html','.sh','.cfg','.ini','.yml','.yaml','.pub'} and p.stat().st_size<32*1024*1024:
   if pat.search(p.read_bytes()):hits.append(str(p.relative_to(ROOT)))
 if hits:raise RuntimeError('Potential secret material detected in files (not uploaded): '+', '.join(hits))
def add_commit(message):
 git('add','--all')
 if git('status','--porcelain',capture=True):git('commit','-m',message)
 return git('rev-parse','HEAD',capture=True)
def push_and_check(commit):
 git('push','origin','main');remote=git('ls-remote','origin','refs/heads/main',capture=True).split()[0]
 if remote!=commit:raise RuntimeError('Remote main does not match expected commit')
 return remote
def verify_remote_lfs():
 pointers=[]
 data=json.loads(git('lfs','ls-files','--json',capture=True));objects={}
 for r in data.get('files',[]):objects[r['oid']]=r['size']
 auth=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=ENV,capture_output=True,text=True,check=True)
 a=json.loads(auth.stdout);href=a['href'];expected='https://github.com/'+REPO+'.git/info/lfs'
 if href.rstrip('/') not in {expected,'https://lfs.github.com/'+REPO}:raise RuntimeError('Unexpected LFS authentication endpoint; refusing credential forwarding')
 headers=dict(a.get('header',{}));headers['Content-Type']='application/vnd.git-lfs+json';headers['Accept']='application/vnd.git-lfs+json'
 pairs=list(objects.items());checked=0
 for start in range(0,len(pairs),100):
  batch=pairs[start:start+100];body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':size} for oid,size in batch]}).encode()
  req=urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST')
  response=json.load(urllib.request.urlopen(req,timeout=60));found={r['oid']:r for r in response.get('objects',[])}
  for oid,size in batch:
   r=found.get(oid)
   if not r or r.get('error') or r.get('size')!=size or not r.get('actions',{}).get('download'):raise RuntimeError('A remote LFS object is not downloadable: '+oid)
  checked+=len(batch);status(remote_lfs_objects_verified=checked)
 return checked,sum(objects.values())
def main():
 status('preflight')
 if not (STAGE/'.git').exists():raise RuntimeError('Expected existing clone to preserve original remote history')
 if git('remote','get-url','origin',capture=True)!=REMOTE:raise RuntimeError('Wrong repository in staging clone')
 git('config','user.name','Groennerland Project Backup');git('config','user.email','backup@localhost');git('lfs','install','--local')
 # Do not install billing plans or change repository visibility/settings.
 (STAGE/'.gitignore').write_text('.env\n.env.*\n.netrc\n.git-credentials\n.ssh/\n__pycache__/\n*.pem\n*.key\n*.p12\n*.pfx\n')
 git('lfs','track',*BINARY)
 # Preserve initial repository README under backup/, as well as in its original Git history.
 existing=STAGE/'README.md'
 if existing.exists():
  (STAGE/'backup').mkdir(exist_ok=True);shutil.copy2(existing,STAGE/'backup/INITIAL_REPOSITORY_README.md')
 (STAGE/'README.md').write_text('# Groennerland — project backup\n\nStart with `GROENNERLAND_MEMORY.md`. Notes/scripts are saved first; the full asset copy is complete only when `BACKUP_VERIFICATION.json` confirms the asset commit and remote LFS availability.\n\nLarge binary assets use Git LFS. Restore with Git LFS installed: `git clone <repository>` then `git lfs pull`. Compare hashes against `BACKUP_MANIFEST.json`.\n\nCredentials, cache, installed Blender and nested tool Git metadata are excluded. Third-party tool sources retain their licenses. Working Blender scenes are not all Source/GMod-validated releases.\n')
 first=[ROOT/'GROENNERLAND_MEMORY.md']
 for name in ['scripts','project_notes','backup']:
  for d,ds,fs in os.walk(ROOT/name):
   ds[:]=sorted(x for x in ds if x not in SKIP_DIRS)
   first.extend(Path(d)/f for f in sorted(fs) if allowed(Path(d)/f))
 no_secrets_text_check(first)
 for p in first:
  dest=STAGE/p.relative_to(ROOT);dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest)
 status('notes_checkpoint_commit');commit=add_commit('Back up project memory, notes and development scripts through V06');push_and_check(commit);status('copying_full_project',notes_checkpoint=commit);log('NOTES_CHECKPOINT_PUSHED '+commit)
 files=enumerate_files();status(total_files=len(files),total_bytes=sum(p.stat().st_size for p in files));records=[]
 for count,p in enumerate(files,1):
  status(current_file=p.relative_to(ROOT).as_posix(),current_file_bytes=0)
  records.append(copy_and_hash(p))
  if count%25==0:log(f'COPIED {count}/{len(files)} files; {state["copied_bytes"]} bytes')
 # At most 40 MiB per ordinary Git blob; use LFS for any unexpected large extension as well.
 for r in records:
  if r['bytes']>=40*1024*1024:git('lfs','track','--filename',r['path'])
 status('secret_scan');no_secrets_text_check(files)
 manifest={'date':'2026-12-14','repository':REPO,'file_count':len(records),'bytes_total':sum(r['bytes'] for r in records),'files':records,'excluded':['Private keys, credentials and conversation history','Caches and installed programs under .local; see tool version/reinstallation notes','Nested .git metadata from SourceIO/Blender Source Tools; tool sources and licenses included','Symbolic links'],'original_remote_parent':'12f41fdccc0f4c0ee8bbd634501d408cc97d898b'}
 (STAGE/'BACKUP_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));(ROOT/'backup/FULL_BACKUP_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
 status('full_project_git_add');commit=add_commit('Back up all project sources, models, textures, renders and tools using Git LFS');status('uploading_assets',assets_commit=commit);log('ASSETS_COMMIT_READY '+commit)
 push_and_check(commit);status('verifying_remote_lfs');log('ASSET_PUSH_FINISHED '+commit)
 count,total=verify_remote_lfs();status('local_git_integrity_check');git('fsck','--full');git('lfs','fsck')
 tracked=set(git('ls-tree','-r','--name-only','HEAD',capture=True).splitlines());missing=[r['path'] for r in records if r['path'] not in tracked]
 if missing:raise RuntimeError('Source inventory paths absent from committed tree: '+', '.join(missing))
 verification={'repository':REPO,'asset_commit':commit,'notes_checkpoint':state['notes_checkpoint'],'file_count':len(records),'source_bytes':manifest['bytes_total'],'remote_lfs_objects_available':count,'remote_lfs_unique_bytes':total,'checks':['Remote main matches uploaded asset commit','All inventory paths exist in the committed tree','Every current LFS object was reported downloadable by the authenticated remote download batch API','Local git fsck and git lfs fsck passed'],'limitations':['Full remote LFS payloads were not all downloaded a second time; upload success plus authenticated availability metadata verified','Installed Blender, caches and credentials excluded; tool sources/versions retained'],'completed_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
 (STAGE/'BACKUP_VERIFICATION.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2));(ROOT/'backup/BACKUP_VERIFICATION.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2))
 # Record final verified state in the ONE canonical project memory, then sync that single changed file.
 memory=ROOT/'GROENNERLAND_MEMORY.md';text=memory.read_text();text+='\n\n## GitHub backup — verified completion\nFull project backup uploaded to `'+REPO+'`. Asset commit `'+commit+'`; notes checkpoint `'+state['notes_checkpoint']+'`. '+str(len(records))+' source files / '+str(manifest['bytes_total'])+' bytes inventoried with SHA256. '+str(count)+' unique LFS objects confirmed downloadable via authenticated remote batch API. Local Git/LFS integrity checks passed; all manifest paths are committed. Full LFS payload redownload was not performed. See `backup/BACKUP_VERIFICATION.json` and root repository `BACKUP_MANIFEST.json`. Installed Blender, cache, credentials and nested tool Git metadata are excluded. Third-party tool sources/licenses included. Original remote history preserved; no force-push and no paid plans/settings changes. The exposed PAT was never used; revoke it. Remove the temporary Deploy key when ongoing backup is no longer needed.\n';memory.write_text(text);shutil.copy2(memory,STAGE/'GROENNERLAND_MEMORY.md')
 # The final receipt changes the canonical memory. Refresh its hash so a restore does not report a false mismatch.
 for r in manifest['files']:
  if r['path']=='GROENNERLAND_MEMORY.md':
   r['bytes']=memory.stat().st_size;r['sha256']=hashlib.sha256(memory.read_bytes()).hexdigest()
 manifest['bytes_total']=sum(r['bytes'] for r in manifest['files'])
 verification['source_bytes']=manifest['bytes_total']
 (STAGE/'BACKUP_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));(ROOT/'backup/FULL_BACKUP_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
 for dest in [STAGE/'BACKUP_VERIFICATION.json',STAGE/'backup/BACKUP_VERIFICATION.json',ROOT/'backup/BACKUP_VERIFICATION.json']:dest.write_text(json.dumps(verification,ensure_ascii=False,indent=2))
 status('publishing_verification',remote_lfs_objects_verified=count)
 final=add_commit('Record verified remote backup and integrity results');push_and_check(final)
 status('complete',complete=True,final_commit=final,remote_lfs_objects_verified=count,completed_at=verification['completed_at'],current_file=None);log('FULL_BACKUP_VERIFIED '+final)

def resume_verification():
 global state
 state=json.loads(STATUS.read_text())
 if not state.get('assets_commit'):raise RuntimeError('No uploaded asset commit to verify')
 commit=state['assets_commit']
 if git('ls-remote','origin','refs/heads/main',capture=True).split()[0]!=commit:raise RuntimeError('Remote changed; inspect before resuming')
 manifest=json.loads((STAGE/'BACKUP_MANIFEST.json').read_text());records=manifest['files']
 status('verifying_remote_lfs',error=None)
 count,total=verify_remote_lfs();status('local_git_integrity_check');git('fsck','--full');git('lfs','fsck')
 tracked=set(git('ls-tree','-r','--name-only','HEAD',capture=True).splitlines());missing=[r['path'] for r in records if r['path'] not in tracked]
 if missing:raise RuntimeError('Source inventory paths absent from committed tree: '+', '.join(missing))
 verification={'repository':REPO,'asset_commit':commit,'notes_checkpoint':state['notes_checkpoint'],'file_count':len(records),'source_bytes':manifest['bytes_total'],'remote_lfs_objects_available':count,'remote_lfs_unique_bytes':total,'checks':['Remote main matches uploaded asset commit','All inventory paths exist in the committed tree','Every current LFS object was reported downloadable by the authenticated remote download batch API','Local git fsck and git lfs fsck passed'],'limitations':['Full remote LFS payloads were not all downloaded a second time; upload success plus authenticated availability metadata verified','Installed Blender, caches and credentials excluded; tool sources/versions retained'],'completed_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
 (STAGE/'BACKUP_VERIFICATION.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2));(ROOT/'backup/BACKUP_VERIFICATION.json').write_text(json.dumps(verification,ensure_ascii=False,indent=2))
 # Record final verified state in the ONE canonical project memory, then sync that single changed file.
 memory=ROOT/'GROENNERLAND_MEMORY.md';text=memory.read_text();text+='\n\n## GitHub backup — verified completion\nFull project backup uploaded to `'+REPO+'`. Asset commit `'+commit+'`; notes checkpoint `'+state['notes_checkpoint']+'`. '+str(len(records))+' source files / '+str(manifest['bytes_total'])+' bytes inventoried with SHA256. '+str(count)+' unique LFS objects confirmed downloadable via authenticated remote batch API. Local Git/LFS integrity checks passed; all manifest paths are committed. Full LFS payload redownload was not performed. See `backup/BACKUP_VERIFICATION.json` and root repository `BACKUP_MANIFEST.json`. Installed Blender, cache, credentials and nested tool Git metadata are excluded. Third-party tool sources/licenses included. Original remote history preserved; no force-push and no paid plans/settings changes. The exposed PAT was never used; revoke it. Remove the temporary Deploy key when ongoing backup is no longer needed.\n';memory.write_text(text);shutil.copy2(memory,STAGE/'GROENNERLAND_MEMORY.md')
 # The final receipt changes the canonical memory. Refresh its hash so a restore does not report a false mismatch.
 for r in manifest['files']:
  if r['path']=='GROENNERLAND_MEMORY.md':
   r['bytes']=memory.stat().st_size;r['sha256']=hashlib.sha256(memory.read_bytes()).hexdigest()
 manifest['bytes_total']=sum(r['bytes'] for r in manifest['files'])
 verification['source_bytes']=manifest['bytes_total']
 (STAGE/'BACKUP_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2));(ROOT/'backup/FULL_BACKUP_MANIFEST.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2))
 for dest in [STAGE/'BACKUP_VERIFICATION.json',STAGE/'backup/BACKUP_VERIFICATION.json',ROOT/'backup/BACKUP_VERIFICATION.json']:dest.write_text(json.dumps(verification,ensure_ascii=False,indent=2))
 status('publishing_verification',remote_lfs_objects_verified=count)
 final=add_commit('Record verified remote backup and integrity results');push_and_check(final)
 status('complete',complete=True,final_commit=final,remote_lfs_objects_verified=count,completed_at=verification['completed_at'],current_file=None);log('FULL_BACKUP_VERIFIED '+final)
if __name__=='__main__':
 try:main()
 except Exception as exc:
  # Never print captured authentication responses or headers. Standard failure status contains no token.
  status('failed',error=type(exc).__name__+': '+str(exc),complete=False);log('BACKUP_FAILED '+type(exc).__name__+': '+str(exc));sys.exit(1)
