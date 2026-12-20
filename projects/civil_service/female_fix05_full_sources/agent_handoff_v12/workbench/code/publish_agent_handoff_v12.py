"""Publish prepared expanded sources and sanitized project history in folder-sized commits.
No edits to current model assets, existing source ZIPs or unrelated branches. No force push.
"""
from pathlib import Path
import os,sys,json,hashlib,subprocess,shutil,collections,urllib.request,concurrent.futures,time
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');PREP=R/'agent_handoff_v12_prepared';W=R/'agent_handoff_git_stage';G=W/'repo';BASE='d1944f63636362816458529856bae7c17002a046';BR='characters/civil-service-women-full-fix05';REPO='DrStrasse/GroennerlandBackUpRepo';PREFIX='projects/civil_service/female_fix05_full_sources';DEST=PREFIX+'/agent_handoff_v12';BIN={'.vtf','.png','.jpg','.jpeg','.pdf','.zip','.xz','.7z','.webp','.npz','.blend','.tga','.dds','.mdl','.vvd','.vtx','.wav','.mp3','.ttf'}
SSH=['ssh','-i','__SET_AUTHORIZED_SSH_KEY_PATH__','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=__SET_KNOWN_HOSTS_PATH__','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=25','-p','443'];env=os.environ.copy();env.update(PATH='/home/user/.local/bin:'+env.get('PATH',''),GIT_SSH_COMMAND=' '.join(SSH),GIT_LFS_SKIP_SMUDGE='1',GIT_TERMINAL_PROMPT='0');state={'status':'starting','published':False,'branch':BR,'base_commit':BASE,'destination':DEST}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def run(*args,cwd=None):
 x=subprocess.run(list(args),cwd=cwd or G,env=env,capture_output=True,text=True)
 if x.returncode:raise RuntimeError(' '.join(args[:2])+': '+x.stderr[-1800:])
 return x.stdout.strip()
def git(*args):return run('git',*args)
def save(**kw):
 state.update(kw);(P/'GITHUB_AGENT_HANDOFF_PUBLICATION.json').write_text(json.dumps(state,indent=2));print(json.dumps(kw),flush=True)
def refs():return {b:a for a,b in (line.split('\t') for line in git('ls-remote','--heads','origin').splitlines())}
def cp(a,b):
 b.parent.mkdir(parents=True,exist_ok=True)
 try:os.link(a,b)
 except OSError as e:
  if e.errno!=18:raise
  shutil.copy2(a,b)
def is_binary(p):
 if p.suffix.lower() in BIN or p.stat().st_size>50*1024**2:return True
 with p.open('rb') as f:return b'\0' in f.read(8192)
try:
 prep=json.loads((P/'HANDOFF_PREPARATION_RECEIPT.json').read_text());assert prep['current_source_sha_preserved'] and PREP.is_dir();assert not W.exists();W.mkdir();run('git','clone','--filter=blob:none','--no-checkout','--single-branch','--branch',BR,'ssh://git@ssh.github.com:443/'+REPO+'.git',str(G),cwd=W);assert git('rev-parse','HEAD')==BASE,'Remote advanced: inspect rather than overwrite';before=refs();assert before['refs/heads/'+BR]==BASE
 git('sparse-checkout','init','--cone');git('sparse-checkout','set',PREFIX);git('checkout',BR);git('config','user.name','Arena Agent');git('config','user.email','arena-agent@users.noreply.github.com')
 for k,v in [('core.autocrlf','false'),('gc.auto','0'),('pack.threads','1'),('pack.windowMemory','64m'),('pack.deltaCacheSize','16m'),('core.bigFileThreshold','16m')]:git('config',k,v)
 run('git-lfs','install','--local');assert not git('status','--porcelain');oldtree=git('rev-parse','HEAD:'+PREFIX+'/without_wraith_v12');D=G/DEST;assert not D.exists();D.mkdir(parents=True)
 for a in PREP.rglob('*'):
  if a.is_file():cp(a,D/a.relative_to(PREP))
 files=sorted(p for p in D.rglob('*') if p.is_file());assert not any('\n' in p.relative_to(D).as_posix() for p in files);allrows=[];binary_rows=[]
 for p in files:
  row={'path':p.relative_to(D).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p),'lfs':is_binary(p)};allrows.append(row)
  if row['lfs']:binary_rows.append(row)
 attrs=['* -text']+[f'*{e} filter=lfs diff=lfs merge=lfs -text' for e in sorted(BIN)]
 for row in binary_rows:
  if Path(row['path']).suffix.lower() not in BIN:attrs.append('"'+row['path'].replace('\\','\\\\').replace('"','\\"')+'" filter=lfs diff=lfs merge=lfs -text')
 (D/'.gitattributes').write_text('\n'.join(attrs)+'\n');allrows.append({'path':'.gitattributes','bytes':(D/'.gitattributes').stat().st_size,'sha256':sha(D/'.gitattributes'),'lfs':False});(D/'PUBLICATION_FILE_MANIFEST.json').write_text(json.dumps({'scope':'All prepared data and docs except publication manifests/receipt themselves','files':allrows},indent=2));allrows.append({'path':'PUBLICATION_FILE_MANIFEST.json','bytes':(D/'PUBLICATION_FILE_MANIFEST.json').stat().st_size,'sha256':sha(D/'PUBLICATION_FILE_MANIFEST.json'),'lfs':False})
 # Pre-seed LFS by hardlink so textures/archives do not consume duplicate disk copies.
 for row in binary_rows:
  p=D/row['path'];h=row['sha256'];obj=G/'.git/lfs/objects'/h[:2]/h[2:4]/h;obj.parent.mkdir(parents=True,exist_ok=True)
  if not obj.exists():os.link(p,obj)
 root=G/PREFIX/'README.md';root.write_text('# Women FIX05 — current pack and agent handoff\n\n## Current model pack: V12,10 characters /60 QC, WITHOUT Wraith\n\n[Current complete pack and status](./without_wraith_v12/README.md). Existing V12 source archive is unchanged.\n\n## Expanded source and saved work for future agents\n\n[START HERE — Markdown handoff](./agent_handoff_v12/00_START_HERE.md) · [AGENTS.md](./agent_handoff_v12/AGENTS.md) · [Current state](./agent_handoff_v12/CURRENT_STATE.md) · [Known issues](./agent_handoff_v12/KNOWN_ISSUES.md).\n\nsource_current contains the exact expanded V12 files, grouped by character/common/department and shared resources. workbench contains sanitized scripts, reports, notes, logs, all saved reviews/checkpoints and safely expanded historical editable inputs. **History is not the active pack. Wraith stays excluded.** Check PUBLICATION_VERIFICATION.json for completed upload, PUBLICATION_CHUNKS.md for folder-sized commits.\n\nNo new model edits, no native/game acceptance.60 accepted belts and retained original models remain unchanged. Rank motion FAILED, StudioMDL/GMod/flex NOT_RUN; old material-limit compatibility unverified. Older V11/V10/V8c releases remain history only.\n')
 # Disjoint folder-sized commit plan; all files must belong to exactly one chunk.
 remaining={r['path'] for r in allrows};plan=[]
 def add(label,paths):
  chosen=sorted(set(paths)&remaining)
  if chosen:plan.append({'label':label,'paths':chosen,'bytes':sum((D/p).stat().st_size for p in chosen)});remaining.difference_update(chosen)
 def take_tree(label,path,limit=96*1024**2):
  f=D/path
  if not f.exists():return
  paths=[p.relative_to(D).as_posix() for p in f.rglob('*') if p.is_file()] if f.is_dir() else [path];total=sum((D/p).stat().st_size for p in paths if p in remaining)
  if total<=limit or f.is_file():add(label,paths);return
  for child in sorted(f.iterdir()):take_tree(label+'/'+child.name,child.relative_to(D).as_posix(),limit)
 add('00_markdown_handoff_and_inventory',[p for p in remaining if '/' not in p])
 add('01_current_roster_metadata',[p for p in remaining if p.startswith('source_current/') and p.count('/')==1])
 for owner in sorted((D/'source_current/modelsrc').iterdir()):
  if not owner.is_dir():continue
  for child in sorted(owner.iterdir(),key=lambda p:(p.name!='common',p.name)):
   take_tree('02_current_model/'+owner.name+'/'+child.name,child.relative_to(D).as_posix(),192*1024**2)
 for name in ['addon','texture_sources','textures','accessories','tools','qa_reports','review','reference']:
  take_tree('03_current_shared/'+name,'source_current/'+name)
 for name in ['code','notes','reports','logs','uniform_fix02','uniform_v04_modular','approval_v06','history']:
  take_tree('04_saved_work/'+name,'workbench/'+name)
 for path in sorted(remaining):take_tree('05_remaining/'+path,path)
 assert not remaining;assert len({p for c in plan for p in c['paths']})==len(allrows)
 chunks=[];last_pushed=BASE;pending_bytes=0;pending_count=0
 for ci,c in enumerate(plan):
  paths=[DEST+'/'+p for p in c['paths']]
  git('add','--sparse','--',*paths)
  if ci==0:git('add','--sparse','--',PREFIX+'/README.md')
  staged=git('diff','--cached','--name-only').splitlines();assert staged and all(p.startswith(DEST+'/') or p==PREFIX+'/README.md' for p in staged)
  git('commit','-m',f'Handoff chunk {ci+1:03d}/{len(plan):03d}: '+c['label'][:160]);commit=git('rev-parse','HEAD');chunks.append({'number':ci+1,'label':c['label'],'files':len(c['paths']),'bytes':c['bytes'],'commit':commit,'paths':c['paths']});pending_bytes+=c['bytes'];pending_count+=1;print('HANDOFF_CHUNK_COMMITTED',ci+1,'of',len(plan),c['label'],len(c['paths']),c['bytes'],flush=True)
  if pending_bytes>=192*1024**2 or pending_count>=6 or ci==len(plan)-1:
   assert refs()['refs/heads/'+BR]==last_pushed,'Concurrent remote update; stop, never force';save(status='pushing_chunks',committed_chunks=len(chunks),total_chunks=len(plan),pending_bytes=pending_bytes,latest_local_commit=commit);git('push','origin','HEAD:refs/heads/'+BR);after=refs();assert after['refs/heads/'+BR]==commit;last_pushed=commit;pending_bytes=0;pending_count=0
   save(status='upload_in_progress',published=True,pushed_chunks=len(chunks),total_chunks=len(plan),latest_pushed_commit=commit)
 data_commit=git('rev-parse','HEAD');git('fetch','--no-tags','origin',BR);assert git('rev-parse','FETCH_HEAD')==data_commit;assert git('rev-parse','HEAD:'+PREFIX+'/without_wraith_v12')==oldtree
 # Stream every fetched Git blob through cat-file; compare text bytes or exact LFS OID/size.
 proc=subprocess.Popen(['git','cat-file','--batch'],cwd=G,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
 for row in allrows:
  path=DEST+'/'+row['path'];proc.stdin.write((data_commit+':'+path+'\n').encode());proc.stdin.flush();header=proc.stdout.readline().decode().strip().split();assert len(header)==3 and header[1]=='blob',(row['path'],header);n=int(header[2]);h=hashlib.sha256();data=b''
  while n:
   b=proc.stdout.read(min(n,1048576));assert b;n-=len(b);h.update(b)
   if row['lfs']:data+=b
  assert proc.stdout.read(1)==b'\n'
  if row['lfs']:assert ('oid sha256:'+row['sha256']).encode() in data and ('size '+str(row['bytes'])).encode() in data,row['path']
  else:assert h.hexdigest()==row['sha256'],('GIT_BLOB_SHA_MISMATCH',row['path'])
 proc.stdin.close();assert proc.wait()==0;save(status='verifying_remote_lfs_downloads',git_blob_or_pointer_SHA_verified=len(allrows),data_commit=data_commit)
 objects={r['sha256']:r['bytes'] for r in binary_rows};auth=json.loads(run(*(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'])));href=auth['href'].rstrip('/');assert href in ['https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'];headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});downloads=[];entries=list(objects.items())
 for start in range(0,len(entries),100):
  part=entries[start:start+100];payload={'operation':'download','transfers':['basic'],'objects':[{'oid':h,'size':sz} for h,sz in part]}
  with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=json.dumps(payload).encode(),headers=headers),timeout=90) as response:out=json.load(response)['objects']
  for obj in out:assert not obj.get('error'),obj.get('oid')
  downloads+=out
 assert {o['oid'] for o in downloads}==set(objects)
 def verify_object(o):
  act=o['actions']['download']
  for attempt in range(3):
   try:
    h=hashlib.sha256();size=0
    with urllib.request.urlopen(urllib.request.Request(act['href'],headers=act.get('header',{})),timeout=180) as response:
     while b:=response.read(1048576):h.update(b);size+=len(b)
    assert h.hexdigest()==o['oid'] and size==objects[o['oid']];return {'sha256':o['oid'],'bytes':size}
   except Exception:
    if attempt==2:raise
    time.sleep(attempt+1)
 verified=[]
 with concurrent.futures.ThreadPoolExecutor(max_workers=6) as pool:
  for result in pool.map(verify_object,downloads):
   verified.append(result)
   if len(verified)%25==0 or len(verified)==len(downloads):print('HANDOFF_REMOTE_BINARY_VERIFIED',len(verified),'of',len(downloads),flush=True)
 chunk_public=[{k:v for k,v in c.items() if k!='paths'} for c in chunks];(D/'PUBLICATION_CHUNKS.json').write_text(json.dumps({'source_data_commit':data_commit,'chunks':chunks},indent=2));(D/'PUBLICATION_CHUNKS.md').write_text('# Части публикации / folder-sized commits\n\nТекущие модельные данные не менялись. История публикуется отдельно от активного source_current.\n\n|№|Часть|Файлов|Байт|Коммит|\n|---:|---|---:|---:|---|\n'+'\n'.join(f"|{c['number']}|{c['label']}|{c['files']}|{c['bytes']}|[`{c['commit'][:8]}`](https://github.com/{REPO}/commit/{c['commit']})|" for c in chunks)+'\n')
 finalrefs=refs();assert finalrefs['refs/heads/'+BR]==data_commit;assert {k:v for k,v in finalrefs.items() if k!='refs/heads/'+BR}=={k:v for k,v in before.items() if k!='refs/heads/'+BR}
 verification={'status':'COMPLETE_SOURCE_AND_WORKBENCH_PUBLICATION_VERIFIED','current_pack_base_commit':BASE,'source_data_commit':data_commit,'expanded_current_source_files':prep['current_source_files'],'current_characters':10,'current_QC':60,'Wraith_active':False,'prepared_files_git_blob_or_LFS_pointer_SHA_verified':len(allrows),'folder_chunks_committed':len(chunks),'unique_remote_binary_objects_independently_downloaded_SHA_verified':len(verified),'verified_binary_bytes':sum(r['bytes'] for r in verified),'current_pack_tree_and_old_archives_unchanged':True,'unrelated_branches_unchanged':True,'private_auth_files_included':False,'historical_redactions_documented':'SANITIZATION_REPORT.json','chunk_index':'PUBLICATION_CHUNKS.md','native_or_visual_acceptance':False,'rank_motion':'FAILED_UNCHANGED','StudioMDL_GMod_flex':'NOT_RUN'};(D/'PUBLICATION_VERIFICATION.json').write_text(json.dumps(verification,indent=2))
 git('add','--sparse','--',DEST+'/PUBLICATION_CHUNKS.json',DEST+'/PUBLICATION_CHUNKS.md',DEST+'/PUBLICATION_VERIFICATION.json');git('commit','-m','Finalize verified Markdown agent handoff and chunk index; current60 model sources unchanged');final=git('rev-parse','HEAD');git('push','origin','HEAD:refs/heads/'+BR);after=refs();assert after['refs/heads/'+BR]==final;assert {k:v for k,v in after.items() if k!='refs/heads/'+BR}=={k:v for k,v in before.items() if k!='refs/heads/'+BR};assert git('rev-parse','HEAD:'+PREFIX+'/without_wraith_v12')==oldtree;git('fetch','--no-tags','origin',BR);assert git('rev-parse','FETCH_HEAD')==final;assert json.loads(git('show','FETCH_HEAD:'+DEST+'/PUBLICATION_VERIFICATION.json'))==verification
 save(status='complete',published=True,commit=final,source_data_commit=data_commit,folder_chunks=len(chunks),git_verified_files=len(allrows),unique_remote_binary_downloads_verified=len(verified),verified_binary_bytes=sum(r['bytes'] for r in verified),current_source_files=prep['current_source_files'],current_pack_unchanged=True,old_archives_and_unrelated_branches_preserved=True,folder_url='https://github.com/'+REPO+'/tree/'+final+'/'+DEST,start_here_url='https://github.com/'+REPO+'/blob/'+final+'/'+DEST+'/00_START_HERE.md',agents_url='https://github.com/'+REPO+'/blob/'+final+'/'+DEST+'/AGENTS.md',source_url='https://github.com/'+REPO+'/tree/'+final+'/'+DEST+'/source_current',workbench_url='https://github.com/'+REPO+'/tree/'+final+'/'+DEST+'/workbench',chunks_url='https://github.com/'+REPO+'/blob/'+final+'/'+DEST+'/PUBLICATION_CHUNKS.md')
except Exception as e:save(status='failed',error=type(e).__name__+' '+str(e)[:1600]);raise
