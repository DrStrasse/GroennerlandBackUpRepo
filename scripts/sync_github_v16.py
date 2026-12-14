#!/usr/bin/env python3
"""Incremental full-project sync onto verified backup; never copies credentials."""
import os,sys,json,time,hashlib,shutil,subprocess,re,urllib.request,traceback
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];STAGE=ROOT/'.cache/groennerland-github-v10-stage';REPO='DrStrasse/GroennerlandBackUpRepo';KEY=os.environ.get('GROENNERLAND_SSH_KEY','/tmp/groennerland-github-backup-v09-key');KNOWN='/tmp/groennerland-github-known-hosts'
STATUS=ROOT/'backup/V16_SYNC_STATUS.json';RECEIPT=ROOT/'backup/V16_SYNC_VERIFICATION.json'
SSH=['ssh','-i',KEY,'-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+KNOWN,'-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443']
ENV=os.environ.copy();ENV['PATH']=str(ROOT/'.local/bin')+':'+ENV.get('PATH','');ENV['GIT_SSH_COMMAND']=' '.join(SSH+['-o','Hostname=ssh.github.com']);ENV['GIT_TERMINAL_PROMPT']='0'
SCOPE=['compile','toolchain','source','sources','release','reports','audit_output','decompiled','design','forces_output','forces_source','google_drive','groenner_output','groenner_source','models_source','output','project_notes','scripts','tools','uploads','backup']
SKIP_DIR={'.git','__pycache__','.cache','.venv','node_modules','.ssh'}
SKIP_NAMES={'.env','.netrc','.git-credentials','credentials','id_rsa','id_ed25519','github_backup_status.json','V16_SYNC_STATUS.json','V16_SYNC_VERIFICATION.json','V16_SYNC_RUN.log','V09_SYNC_STATUS.json','V09_SYNC_RUN.log','V08_SYNC_STATUS.json','V08_SYNC_RUN.log','FULL_BACKUP_MANIFEST.json'}
state={'repository':REPO,'phase':'starting','complete':False,'started_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'hashed_files':0,'copied_files':0,'copied_bytes':0}
def status(phase=None,**kw):
 if phase:state['phase']=phase
 state.update(kw);state['updated_at']=time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime());STATUS.write_text(json.dumps(state,ensure_ascii=False,indent=2))
def log(t):print(t,flush=True)
def run(args,capture=False):
 p=subprocess.run(args,cwd=STAGE,env=ENV,stdout=subprocess.PIPE if capture else None,stderr=subprocess.PIPE if capture else None,text=True)
 if p.returncode:raise RuntimeError('Operation failed: '+args[0]+' '+args[1]+' (exit '+str(p.returncode)+')')
 return p.stdout.strip() if capture else None
def git(*args,capture=False):return run(['git',*args],capture)
def sha(p):
 h=hashlib.sha256()
 with p.open('rb') as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
def allowed(p):return not p.is_symlink() and p.name not in SKIP_NAMES and not p.name.startswith('.env.') and not p.name.endswith(('.pem','.key','.p12','.pfx'))
def files():
 yield ROOT/'GROENNERLAND_MEMORY.md'
 for scope in SCOPE:
  for d,ds,fs in os.walk(ROOT/scope):
   ds[:]=sorted(n for n in ds if n not in SKIP_DIR)
   for fn in sorted(fs):
    p=Path(d)/fn
    if allowed(p):yield p
secret=re.compile(rb'(github_pat_[A-Za-z0-9_]{40,}|gh[pousr]_[A-Za-z0-9]{30,}|-----BEGIN (?:OPENSSH |RSA |EC |DSA )?PRIVATE KEY-----)')
def scan(p):
 if p.suffix.lower() in {'.py','.md','.txt','.json','.html','.sh','.cfg','.ini','.yml','.yaml','.pub','.log'} and p.stat().st_size<32*1024*1024:
  if secret.search(p.read_bytes()):raise RuntimeError('Potential secret detected, refusing upload: '+p.relative_to(ROOT).as_posix())
def commit(msg):
 git('add','--all')
 if git('status','--porcelain',capture=True):git('commit','-m',msg)
 return git('rev-parse','HEAD',capture=True)
def push(c):
 git('push','origin','main')
 if git('ls-remote','origin','refs/heads/main',capture=True).split()[0]!=c:raise RuntimeError('Remote HEAD mismatch')
def verify_lfs():
 data=json.loads(git('lfs','ls-files','--json',capture=True));objects={r['oid']:r['size'] for r in data.get('files',[])}
 # SSH authentication is captured only in memory; authorization headers are never logged or saved.
 p=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=ENV,capture_output=True,text=True,check=True)
 auth=json.loads(p.stdout);href=auth['href'].rstrip('/')
 if href not in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'}:raise RuntimeError('Unexpected LFS endpoint')
 headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'})
 pairs=list(objects.items());checked=0
 for start in range(0,len(pairs),100):
  batch=pairs[start:start+100];body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':size} for oid,size in batch]}).encode()
  req=urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST')
  with urllib.request.urlopen(req,timeout=90) as resp:result=json.load(resp)
  found={r['oid']:r for r in result.get('objects',[])}
  for oid,size in batch:
   r=found.get(oid)
   if not r or r.get('error') or r.get('size')!=size or not r.get('actions',{}).get('download'):raise RuntimeError('Remote LFS object unavailable: '+oid)
  checked+=len(batch);status(remote_lfs_verified=checked);log('REMOTE_LFS_AVAILABLE '+str(checked)+'/'+str(len(pairs)))
 return len(objects),sum(objects.values())
def main():
 status('preflight')
 if not Path(KEY).exists():raise RuntimeError('Temporary authorized key is missing; renewed authorization needed')
 if git('status','--porcelain',capture=True):raise RuntimeError('Staging clone not clean; inspect before updating')
 before=git('rev-parse','HEAD',capture=True);remote=git('ls-remote','origin','refs/heads/main',capture=True).split()[0]
 if before!=remote:raise RuntimeError('Remote changed; refusing overwrite')
 state['previous_commit']=before
 old=json.loads((STAGE/'BACKUP_MANIFEST.json').read_text());oldindex={r['path']:r for r in old['files']}
 old_lfs=json.loads(git('lfs','ls-files','--json',capture=True));old_oids={r['oid'] for r in old_lfs.get('files',[])}
 git('lfs','track','*.deb','*.msi','*.whl','*.tar.gz','*.tar.xz');git('config','user.name','Groennerland Project Backup');git('config','user.email','backup@localhost');git('lfs','install','--local')
 allfiles=list(files());records=[];changes=[];status('hashing_and_incremental_copy',total_files=len(allfiles))
 for count,p in enumerate(allfiles,1):
  rel=p.relative_to(ROOT).as_posix();prior=oldindex.get(rel);oldcopies=[STAGE/rel,ROOT/'.cache/groennerland-github-v09-stage'/rel,ROOT/'.cache/groennerland-github-v08-stage'/rel,ROOT/'.cache/groennerland-github-stage'/rel]
  oldcopy=next((q for q in oldcopies if q.exists() and q.stat().st_size==p.stat().st_size and q.stat().st_mtime_ns==p.stat().st_mtime_ns),oldcopies[0])
  metadata_unchanged=bool(prior and oldcopy.exists() and p.stat().st_size==prior['bytes'] and p.stat().st_mtime_ns==oldcopy.stat().st_mtime_ns)
  if metadata_unchanged:
   r=dict(prior);state['unchanged_hashes_reused']=state.get('unchanged_hashes_reused',0)+1
  else:
   scan(p);r={'path':rel,'bytes':p.stat().st_size,'sha256':sha(p)}
  dest=STAGE/rel
  # The prior manifest was itself checked against committed pointers/blobs. Unchanged assets need no recopy.
  if r!=oldindex.get(rel) or not dest.exists():
   dest.parent.mkdir(parents=True,exist_ok=True);shutil.copy2(p,dest);state['copied_files']+=1;state['copied_bytes']+=r['bytes'];changes.append(rel)
  records.append(r)
  if count%100==0:status(hashed_files=count,current_file=rel);log('HASHED '+str(count)+'/'+str(len(allfiles))+' COPIED '+str(state['copied_files']))
 manifest={'date':'2026-12-14','repository':REPO,'file_count':len(records),'bytes_total':sum(r['bytes'] for r in records),'files':records,'previous_commit':before,'excluded':['Credentials/private keys, caches/installed programs, nested Git metadata and symbolic links','Generated manifests/this sync receipt and live status/log excluded from their own inventory; manifests and receipt committed separately'],'scope':'Full current project inventory, incrementally copied; prior history and files retained'}
 def save_manifest():
  text=json.dumps(manifest,ensure_ascii=False,indent=2);(STAGE/'BACKUP_MANIFEST.json').write_text(text);(ROOT/'backup/FULL_BACKUP_MANIFEST.json').write_text(text);(STAGE/'backup/FULL_BACKUP_MANIFEST.json').write_text(text)
 save_manifest()
 for r in records:
  if r['bytes']>=40*1024*1024:git('lfs','track','--filename',r['path'])
 (STAGE/'README.md').write_text('# Groennerland — V16 clean model inputs and painted/equipped cyborgs\n\nStart with [canonical memory](GROENNERLAND_MEMORY.md) and [current instructions](compile/v16/README.md).\n\n- [Clean compiler archive](compile/v16/clean_sources_v16.zip): 15 QC folders, all local SMD/VTA/animations/physics together; 11 humans and four cyborgs. Includes runtime materials, editable texture extractions and compiler/collection helpers. **Not compiled or game-accepted.**\n- [Actual cyborg masters, renders and gallery](design/v16/) — woodland/urban/winter/parade. Equipment is weighted geometry; gameplay behavior and full NPC locomotion remain unfinished.\n- [Gathered Drive originals](sources/v16/) — 20 project files and 16 original QC sets, kept separate from current model inputs. Three large private archives remain unavailable above connector 100MiB limit. This is not a complete Drive mirror.\n- [Static/import QA](reports/v16/) — 15 local sets passed, all SMD/physics roundtrip, complete human VTA direct-coordinate verification, 115 VTF decoded. One BST shrinkwrap reference warning retained and independently checked.\n- [Recovery/toolchain](toolchain/) and [tool packages](tools/packages/) — use Git LFS pull. Installed caches/private credentials are excluded.\n- [Earlier versions](design/v15/) remain preserved. Accepted cap-diamond front and V13/V14 constructions were not intentionally changed.\n\nNo matching studiomdl/runtime test has run here. Base-game include models are external dependencies. New MDL/VVD/VTX/PHY are not fabricated. Full backup inventory: BACKUP_MANIFEST.json; sync verification: backup/V16_SYNC_VERIFICATION.json.\n')
 status('committing_incremental_assets',hashed_files=len(records),changed_paths=changes)
 asset=commit('Back up V16 clean self-contained local model inputs, complete human VTA, physics, painted cyborg equipment and gathered Drive originals');status('uploading_assets',asset_commit=asset);log('V16_ASSET_COMMIT '+asset);push(asset)
 status('verifying_remote_lfs');count,total=verify_lfs();newdata=json.loads(git('lfs','ls-files','--json',capture=True));new_oids={r['oid'] for r in newdata.get('files',[])}-old_oids
 status('checking_integrity');git('fsck','--full');git('lfs','fsck','--pointers')
 for oid in new_oids:
  payload=STAGE/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid
  if not payload.exists() or sha(payload)!=oid:raise RuntimeError('New local LFS payload failed SHA256: '+oid)
 run([sys.executable,str(ROOT/'scripts/check_backup_manifest_git.py'),str(STAGE)])
 receipt={'repository':REPO,'asset_commit':asset,'previous_commit':before,'file_count':len(records),'source_bytes':manifest['bytes_total'],'changed_files_copied':state['copied_files'],'changed_bytes_copied':state['copied_bytes'],'new_unique_lfs_objects':len(new_oids),'all_current_lfs_objects_available':count,'all_current_lfs_bytes':total,'checks':['Remote main matched uploaded asset commit','All current LFS objects reported downloadable by authenticated remote batch API','Local git fsck and all canonical LFS pointer checks passed; every new local LFS payload SHA256 verified','Every inventory SHA256 matches committed Git content or its LFS pointer'],'limitations':['Full LFS payloads not all downloaded a second time','Unchanged source hashes reused from previous verified inventory after source size and nanosecond mtime matched prior preserved staging copy','Source/GMod runtime acceptance not part of backup','V16 has 15 locally complete source sets verified by static checks and SMD/VTA import, not compiled/game-accepted; cyborg locomotion remains unfinished','Rank16 emblem remains a provisional reconstruction','Historical construction adapted to author canon; not an exact historical reproduction','Crowbar cached; rootless Wine GUI initialization not validated; no matching studiomdl compilation','Current clean human QC folders include native VTA; older V10/V11 Blendermasters remain unchanged. Three large private Drive archives not downloaded due to connector limit'],'verified_at':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime())}
 memory=ROOT/'GROENNERLAND_MEMORY.md';memory.write_text(memory.read_text()+'\n\n### V16 GitHub sync — verified uploaded assets\nUser authorized replacement SSH deploykey. All current project changes through V16 uploaded incrementally, preserving prior history. Asset commit `'+asset+'`; '+str(state['copied_files'])+' new/changed files copied, '+str(count)+' current unique LFS objects confirmed remotely downloadable, '+str(len(new_oids))+' new unique objects. Full inventory hashes checked against Git blobs/LFS pointers; local Git fsck, canonical LFS pointers and new LFS payload SHA256 checks passed. Unchanged source hashes reused from verified inventory after size/mtime comparison. Final receipt commit follows this asset commit; exact final SHA is in local `backup/V16_SYNC_STATUS.json` and user reply. See `backup/V16_SYNC_VERIFICATION.json`. Full remote payload redownload not performed. No game/runtime acceptance implied. Private deploykey remains temporary under /tmp and is NOT backed up.\n')
 shutil.copy2(memory,STAGE/'GROENNERLAND_MEMORY.md')
 for r in records:
  if r['path']=='GROENNERLAND_MEMORY.md':r['bytes']=memory.stat().st_size;r['sha256']=sha(memory)
 manifest['bytes_total']=sum(r['bytes'] for r in records);receipt['source_bytes']=manifest['bytes_total'];save_manifest()
 for p in [RECEIPT,STAGE/'backup/V16_SYNC_VERIFICATION.json',STAGE/'BACKUP_VERIFICATION.json']:p.write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
 final=commit('Record verified V16 remote backup, full inventory and sync receipt');status('publishing_verification',final_commit=final);push(final)
 run([sys.executable,str(ROOT/'scripts/check_backup_manifest_git.py'),str(STAGE)])
 if git('status','--porcelain',capture=True):raise RuntimeError('Staging clone not clean after sync')
 status('complete',complete=True,current_file=None,final_commit=final,remote_lfs_verified=count,new_unique_lfs_objects=len(new_oids));log('V16_GITHUB_SYNC_VERIFIED '+final)
if __name__=='__main__':
 try:main()
 except Exception as e:
  # Exception messages deliberately exclude captured authentication output/HTTP headers.
  status('failed',error=type(e).__name__+': '+str(e),complete=False);log('V16_SYNC_FAILED '+type(e).__name__+': '+str(e));sys.exit(1)
