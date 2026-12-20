"""Non-destructive GitHub/LFS publication of full10-character V12 sources with Wraith excluded.
Adds a new directory and updates latest-source navigation only. No force push.
Binary objects are independently streamed back from GitHub and SHA-verified.
"""
from pathlib import Path
import os,subprocess,json,hashlib,shutil,urllib.request
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');W=Path('/var/tmp/gr_female_fix05_without_wraith_v12_github');G=W/'repo';O=R/'publication_without_wraith_v12';K=R/'candidate';REPO='DrStrasse/GroennerlandBackUpRepo';BR='characters/civil-service-women-full-fix05';BASE='027415a1fb2cdf765831f13e3f505f2519c48504';PREFIX='projects/civil_service/female_fix05_full_sources';SUB='without_wraith_v12';DEST=PREFIX+'/'+SUB;OLD=PREFIX+'/rework_wraith_short_crop_v11';BIN_SUFFIX={'.zip','.jpg','.jpeg','.pdf','.png','.xz','.webp','.npz'}
SSH=['ssh','-i','__SET_AUTHORIZED_SSH_KEY_PATH__','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=__SET_KNOWN_HOSTS_PATH__','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=25','-p','443'];env=os.environ.copy();env.update(PATH='/home/user/.local/bin:'+env.get('PATH',''),GIT_SSH_COMMAND=' '.join(SSH),GIT_LFS_SKIP_SMUDGE='1',GIT_TERMINAL_PROMPT='0');state={'published':False,'branch':BR,'source_parent_commit':BASE,'label':'FULL_WORKING_SOURCES_NOT_FINAL','prefix':DEST}
def run(*args,cwd=None):
 x=subprocess.run(list(args),cwd=cwd or (G if G.exists() else P),env=env,capture_output=True,text=True)
 if x.returncode:raise RuntimeError(' '.join(args[:2])+': '+x.stderr[-2200:])
 return x.stdout.strip()
def git(*args):return run('git',*args)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(**kw):
 state.update(kw);(P/'GITHUB_PUBLICATION_WITHOUT_WRAITH_V12.json').write_text(json.dumps(state,indent=2));print(json.dumps(kw),flush=True)
def refs():return {b:a for a,b in (line.split('\t') for line in git('ls-remote','--heads','origin').splitlines())}
def cp(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if src.suffix.lower() in BIN_SUFFIX:
  try:os.link(src,dst)
  except OSError as error:
   if error.errno!=18:raise
   shutil.copy2(src,dst)
 else:shutil.copy2(src,dst)
def assert_branch_only(before,after,commit):
 assert after['refs/heads/'+BR]==commit
 assert {k:v for k,v in before.items() if k!='refs/heads/'+BR}=={k:v for k,v in after.items() if k!='refs/heads/'+BR},'Unrelated remote ref changed during publication; inspect without reverting other work'
try:
 receipt=json.loads((P/'DELIVERY_RECEIPT_WITHOUT_WRAITH_V12.json').read_text());full=Path(receipt['transient_archive_path']);assert receipt['all_source_member_hashes_verified'] and receipt['complete_standalone_editable_sources'] and not receipt['native_acceptance'];assert full.is_file() and sha(full)==receipt['sha256'];assert not W.exists();W.mkdir()
 run('git','clone','--filter=blob:none','--no-checkout','--single-branch','--branch',BR,'ssh://git@ssh.github.com:443/'+REPO+'.git',str(G),cwd=W);assert git('rev-parse','HEAD')==BASE,'Remote advanced; inspect rather than overwrite';before=refs();assert before['refs/heads/'+BR]==BASE
 git('sparse-checkout','init','--cone');git('sparse-checkout','set',PREFIX);git('checkout',BR);git('config','user.name','Arena Agent');git('config','user.email','arena-agent@users.noreply.github.com');run('git-lfs','install','--local');assert not git('status','--porcelain');old_tree=git('rev-parse','HEAD:'+OLD)
 dest=G/DEST;assert not dest.exists();dest.mkdir(parents=True)
 for name in [receipt['archive'],'README.md','KNOWN_LIMITATIONS.md','NATIVE_ACCEPTANCE.json','FILES_SHA256.json','PACKAGE_PREFLIGHT.json','verify_sources.py','CURRENT_ROSTER.csv','INDEX.md','REMOVAL_MIGRATION.md']:cp(O/name,dest/name)
 public_delivery={k:v for k,v in receipt.items() if k!='transient_archive_path'};(dest/'DELIVERY_RECEIPT_WITHOUT_WRAITH_V12.json').write_text(json.dumps(public_delivery,indent=2))
 for root,target in [(K/'qa_reports/without_removed_character_v12',dest/'qa'),(K/'tools/short_hair_v10',dest/'tools/retained_Hawke_texture_export')]:
  for src in sorted(root.rglob('*')):
   if src.is_file():cp(src,target/src.relative_to(root))
 for name in ['MODELS.json','BODYGROUPS_ALL.csv','FIX05_PRESETS.json','FIX05_BODY_MIGRATION.json','FIX05_PUBLISHED_CANDIDATE_BODY_MIGRATION.json','FIX05_HAIR_HAT_COMPATIBILITY.json','FIX05_FULL_SOURCE_ASSEMBLY.json','HEADWEAR_DUAL_INSTALL.json','compile_all.py']:cp(K/name,dest/'active_catalogs_and_build_list'/name)
 cp(K/'tools/smd_io_v26.py',dest/'tools/smd_io_v26.py');cp(K/'review/README.md',dest/'review/README.md');cp(K/'review/CURRENT_ROSTER.csv',dest/'review/CURRENT_ROSTER.csv')
 (dest/'active_catalogs_and_build_list/README.md').write_text('# Browser-friendly active catalogs\nThese are exact current catalog/build-list copies.60 character QC,10 characters, six departments each; excluded owner has no active row. For compilation use the FULL ZIP source root; this browsing extract is not a standalone model package. Historical retained-owner images are inside the full ZIP, not re-uploaded as a misleading new visual acceptance gallery.\n')
 (dest/'.gitattributes').write_text('*.zip filter=lfs diff=lfs merge=lfs -text\n*.jpg filter=lfs diff=lfs merge=lfs -text\n*.jpeg filter=lfs diff=lfs merge=lfs -text\n*.pdf filter=lfs diff=lfs merge=lfs -text\n*.png filter=lfs diff=lfs merge=lfs -text\n*.xz filter=lfs diff=lfs merge=lfs -text\n*.webp filter=lfs diff=lfs merge=lfs -text\n*.npz filter=lfs diff=lfs merge=lfs -text\n')
 root=G/PREFIX/'README.md';root.write_text('# Women FIX05 — current full editable sources\n\n## Latest: V12,10 characters /60 QC — Wraith excluded\n\n[Open the current COMPLETE source archive and status](./'+SUB+'/README.md). [Current roster](./'+SUB+'/CURRENT_ROSTER.csv).\n\nAt the user explicit request Wraith is completely removed from the ACTIVE pack across all six departments: model QC/meshes/animations, unique materials/textures, editable art, active catalogs/presets/migrations and default compile list. Mixed old reviews and owner-specific generators are not part of this distribution.\n\nRetained: female01/02/03/04/06/07,Fang,Hawke,Rochelle,Zoey — ten characters, six departments each. Their geometry, UVs, weights, materials, textures, original hairstyles, hats,60 accepted belts, owner holsters and bands are unchanged. No retained body counts/multipliers or IDs were renumbered. Full ZIP is standalone, not a patch or compiled addon.\n\n**WORKING SOURCE SNAPSHOT, NOT FINAL VISUAL/GAME ACCEPTANCE.** Existing headwear/Party/pose limitations and rank-motion FAILED status remain open. StudioMDL/GMod/native flex NOT_RUN; compiler old32-material compatibility unverified. Removing a character does not uninstall old game files; see migration notes.\n\n## Previous complete publications — HISTORY ONLY\n- [V11 with the now-excluded character](./rework_wraith_short_crop_v11/README.md): preserved unchanged for history, NOT current pack membership.\n- [V10](./rework_short_hair_v10/README.md) and [V8c](./rework_dual_headwear_scalps_v8c/README.md) remain historical.\n- Earlier archived ZIP/PDF files are not current roster evidence.\n\nNo Git history rewrite, no forced push, no FIX04/men/cyborg edits or unrelated branch changes.\n')
 # Seed LFS objects by hardlink: the1.5GB source archive must not be duplicated on disk.
 artifacts=[]
 for p in sorted(dest.rglob('*')):
  if p.is_file() and p.suffix.lower() in BIN_SUFFIX:
   h=sha(p);obj=G/'.git/lfs/objects'/h[:2]/h[2:4]/h;obj.parent.mkdir(parents=True,exist_ok=True)
   if not obj.exists():os.link(p,obj)
   artifacts.append((p,h))
 git('add','--sparse','--',DEST,PREFIX+'/README.md');changed=git('diff','--cached','--name-only').splitlines();assert changed and all(n.startswith(DEST+'/') or n==PREFIX+'/README.md' for n in changed)
 for p,h in artifacts:assert 'oid sha256:'+h in git('show',':'+p.relative_to(G).as_posix())
 git('commit','-m','Publish full women FIX05 V12 sources without Wraith:10 characters,60 QC, retained assets unchanged; native NOT RUN')
 source_commit=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==BASE;assert refs()['refs/heads/'+BR]==BASE;save(status='pushing_sources',source_snapshot_commit=source_commit,changed_files=len(changed),lfs_artifacts=len(artifacts),archive_sha256=receipt['sha256'],archive_bytes=receipt['bytes']);git('push','origin','HEAD:refs/heads/'+BR)
 after=refs();assert_branch_only(before,after,source_commit);assert git('rev-parse','HEAD:'+OLD)==old_tree;save(status='verifying_remote_contents_and_downloads',published=True,old_V11_tree_unchanged=True)
 git('fetch','--no-tags','origin',BR);assert git('rev-parse','FETCH_HEAD')==source_commit
 for p in dest.rglob('*'):
  if not p.is_file():continue
  text=git('show','FETCH_HEAD:'+p.relative_to(G).as_posix())
  if p.suffix.lower() in BIN_SUFFIX:assert 'oid sha256:'+sha(p) in text
  else:assert text==p.read_text().strip(),p.relative_to(dest).as_posix()
 # Credentials returned by LFS auth are kept in memory and never logged or written.
 objects={h:p.stat().st_size for p,h in artifacts};auth=json.loads(run(*(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'])));href=auth['href'].rstrip('/');assert href in ['https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'];headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});payload={'operation':'download','transfers':['basic'],'objects':[{'oid':h,'size':size} for h,size in objects.items()]}
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=json.dumps(payload).encode(),headers=headers),timeout=90) as res:downloads=json.load(res)['objects']
 assert {o['oid'] for o in downloads}==set(objects);verified=[]
 for o in downloads:
  assert not o.get('error');action=o['actions']['download'];h=hashlib.sha256();size=0
  with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=180) as res:
   while chunk:=res.read(1048576):h.update(chunk);size+=len(chunk)
  assert h.hexdigest()==o['oid'] and size==objects[o['oid']];verified.append({'sha256':o['oid'],'bytes':size})
  print('REMOTE_BINARY_VERIFIED',len(verified),'of',len(downloads),size,flush=True)
 baseurl='https://github.com/'+REPO;public={'status':'SOURCE_COMMIT_AND_ALL_BINARY_DOWNLOADS_VERIFIED','branch':BR,'source_parent_commit':BASE,'source_snapshot_commit':source_commit,'source_folder_url':baseurl+'/tree/'+source_commit+'/'+DEST,'archive':public_delivery,'all_remote_binary_downloads_sha256_verified':True,'unique_binary_objects_verified':len(verified),'verified_downloads':verified,'old_publications_and_unrelated_branches_unchanged':True,'native_acceptance':False,'user_visual_acceptance':False,'rank_motion_status':'FAILED_UNCHANGED','note':'This receipt is committed after the verified source snapshot to avoid a self-referential commit hash. Its source_snapshot_commit is immutable.'}
 pubfile=dest/'GITHUB_PUBLICATION_WITHOUT_WRAITH_V12.json';pubfile.write_text(json.dumps(public,indent=2));git('add','--sparse','--',pubfile.relative_to(G).as_posix());assert git('diff','--cached','--name-only')==pubfile.relative_to(G).as_posix();git('commit','-m','Record independently verified GitHub V12 no-Wraith full-source download receipt');commit=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==source_commit;assert refs()['refs/heads/'+BR]==source_commit;save(status='pushing_verified_receipt',commit=commit,all_remote_binary_downloads_sha256_verified=True,verified_downloads=verified);git('push','origin','HEAD:refs/heads/'+BR)
 finalrefs=refs();assert_branch_only(before,finalrefs,commit);assert git('rev-parse','HEAD:'+OLD)==old_tree;git('fetch','--no-tags','origin',BR);assert git('rev-parse','FETCH_HEAD')==commit;assert git('show','FETCH_HEAD:'+pubfile.relative_to(G).as_posix())==pubfile.read_text().strip()
 save(status='complete',published=True,commit=commit,source_snapshot_commit=source_commit,all_remote_binary_downloads_sha256_verified=True,unique_binary_objects_verified=len(verified),unrelated_branches_unchanged=True,old_commit_and_archives_preserved=True,folder_url=baseurl+'/tree/'+commit+'/'+DEST,archive_url=baseurl+'/blob/'+commit+'/'+DEST+'/'+receipt['archive'],archive_direct_url='https://media.githubusercontent.com/media/'+REPO+'/'+commit+'/'+DEST+'/'+receipt['archive'],roster_url=baseurl+'/blob/'+commit+'/'+DEST+'/CURRENT_ROSTER.csv',public_verification_receipt_url=baseurl+'/blob/'+commit+'/'+DEST+'/GITHUB_PUBLICATION_WITHOUT_WRAITH_V12.json')
except Exception as e:save(status='failed',error=type(e).__name__+' '+str(e)[:1800]);raise
