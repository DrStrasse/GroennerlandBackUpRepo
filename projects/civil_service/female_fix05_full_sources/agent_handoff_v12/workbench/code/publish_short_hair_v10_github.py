"""Non-destructive GitHub/LFS publication of full V10 WORKING women sources.
Adds a new directory and updates latest-source navigation only. No force push.
Binary objects are independently streamed back from GitHub and SHA-verified.
"""
from pathlib import Path
import os,subprocess,json,hashlib,shutil,urllib.request
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');W=Path('/var/tmp/gr_female_fix05_v10_github_retry1');G=W/'repo';O=R/'publication_short_hair_v10';K=R/'candidate';REPO='DrStrasse/GroennerlandBackUpRepo';BR='characters/civil-service-women-full-fix05';BASE='9db453fe8fd081ba97299338f5aee3564ca919cd';PREFIX='projects/civil_service/female_fix05_full_sources';SUB='rework_short_hair_v10';DEST=PREFIX+'/'+SUB;OLD=PREFIX+'/rework_dual_headwear_scalps_v8c';BIN_SUFFIX={'.zip','.jpg','.jpeg','.pdf','.png','.xz'}
SSH=['ssh','-i','__SET_AUTHORIZED_SSH_KEY_PATH__','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=__SET_KNOWN_HOSTS_PATH__','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=25','-p','443'];env=os.environ.copy();env.update(PATH='/home/user/.local/bin:'+env.get('PATH',''),GIT_SSH_COMMAND=' '.join(SSH),GIT_LFS_SKIP_SMUDGE='1',GIT_TERMINAL_PROMPT='0');state={'published':False,'branch':BR,'source_parent_commit':BASE,'label':'FULL_WORKING_SOURCES_NOT_FINAL','prefix':DEST}
def run(*args,cwd=None):
 x=subprocess.run(list(args),cwd=cwd or (G if G.exists() else P),env=env,capture_output=True,text=True)
 if x.returncode:raise RuntimeError(' '.join(args[:2])+': '+x.stderr[-2200:])
 return x.stdout.strip()
def git(*args):return run('git',*args)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(**kw):
 state.update(kw);(P/'GITHUB_PUBLICATION_SHORT_HAIR_V10.json').write_text(json.dumps(state,indent=2));print(json.dumps(kw),flush=True)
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
 receipt=json.loads((P/'DELIVERY_RECEIPT_SHORT_HAIR_V10.json').read_text());full=Path(receipt['transient_archive_path']);assert receipt['all_source_member_hashes_verified'] and receipt['complete_standalone_editable_sources'] and not receipt['native_acceptance'];assert full.is_file() and sha(full)==receipt['sha256'];assert not W.exists();W.mkdir()
 run('git','clone','--filter=blob:none','--no-checkout','--single-branch','--branch',BR,'ssh://git@ssh.github.com:443/'+REPO+'.git',str(G),cwd=W);assert git('rev-parse','HEAD')==BASE,'Remote advanced; inspect rather than overwrite';before=refs();assert before['refs/heads/'+BR]==BASE
 git('sparse-checkout','init','--cone');git('sparse-checkout','set',PREFIX);git('checkout',BR);git('config','user.name','Arena Agent');git('config','user.email','arena-agent@users.noreply.github.com');run('git-lfs','install','--local');assert not git('status','--porcelain');old_tree=git('rev-parse','HEAD:'+OLD)
 dest=G/DEST;assert not dest.exists();dest.mkdir(parents=True)
 for name in [receipt['archive'],'README.md','KNOWN_LIMITATIONS.md','NATIVE_ACCEPTANCE.json','FILES_SHA256.json','PACKAGE_PREFLIGHT.json','verify_sources.py']:cp(O/name,dest/name)
 public_delivery={k:v for k,v in receipt.items() if k!='transient_archive_path'};(dest/'DELIVERY_RECEIPT_SHORT_HAIR_V10.json').write_text(json.dumps(public_delivery,indent=2))
 # Full source ZIP is primary. These extracts and tools improve browser navigation.
 for root,target in [(K/'review/short_hair_v10',dest/'review'),(K/'qa_reports/short_hair_v10',dest/'qa'),(K/'tools/short_hair_v10',dest/'tools/short_hair_v10'),(K/'tools/short_hair_v10_reference',dest/'tools/short_hair_v10_reference'),(K/'review/history_local_v9_before_v10',dest/'history_local_v9')]:
  for src in sorted(root.rglob('*')):
   if src.is_file():cp(src,target/src.relative_to(root))
 for ident in ['female_hawke','female_wraith']:
  rel=Path('modelsrc')/ident/'common/fix05_bare_scalp.smd';cp(K/rel,dest/'editable_short_hair_extract'/rel)
  for suffix in ['diffuse','normal']:
   rel=Path('texture_sources')/ident/f'short_base_v10_{suffix}.png';cp(K/rel,dest/'editable_short_hair_extract'/rel)
  rel=Path('addon/materials/models/gr/female_fix05/short_base_v10')/(ident+'_v10_short_base.vmt');cp(K/rel,dest/'editable_short_hair_extract'/rel)
 (dest/'editable_short_hair_extract/README.md').write_text('# Browser-friendly focused extract\nOnly the two new editable base SMDs, PNG masters and VMT definitions are repeated here for inspection. This subset is NOT a standalone model package. The complete ZIP at the parent directory contains all66 models, all SMD/QC/VTA/VMT/VTF, the36 previous local two-owner native-role hat fits, the unchanged external-hair copies and all metadata. No previous archive is required.\n')
 cp(P/'SHORT_BASE_V10_PERSISTENT_INPUTS.tar.xz',dest/'FOCUSED_EDITABLE_INPUTS_SHORT_HAIR_V10.tar.xz');(dest/'.gitattributes').write_text('*.zip filter=lfs diff=lfs merge=lfs -text\n*.jpg filter=lfs diff=lfs merge=lfs -text\n*.jpeg filter=lfs diff=lfs merge=lfs -text\n*.pdf filter=lfs diff=lfs merge=lfs -text\n*.png filter=lfs diff=lfs merge=lfs -text\n*.xz filter=lfs diff=lfs merge=lfs -text\n')
 root=G/PREFIX/'README.md';root.write_text('# Women FIX05 — full editable sources\n\n## Latest: short-hair refinement V10\n\n[Open the latest complete source archive, review and status](./'+SUB+'/README.md).\n\n**FULL WORKING SOURCE SNAPSHOT — NOT FINAL VISUAL OR GAME ACCEPTANCE.** All66 independent QC and their SMD/VTA/VMT/VTF inputs, editable PNG texture masters, new Hawke/Wraith short bases, inherited V9 native-role hat seating,11-page review and42 individual review views are in the new standalone full-source ZIP. It is not a patch or a compiled addon.\n\nHawke6076 and Wraith6114 triangles including underlayer; one material per base. Native faces/heads, original hairstyles, separate external-hair hat copies,66 accepted belts and owner holsters preserved. References01/02/04/06/07 unchanged.\n\nRemaining per-owner headwear/Party/all-pose checks and rank-motion FAILED status remain disclosed. StudioMDL/GMod NOT RUN;48 material slots, old compiler limit compatibility unverified. V10 does not change numeric state counts/multipliers since9db453f.\n\n## Preserved history\n- [Previous published V8c snapshot](./rework_dual_headwear_scalps_v8c/README.md): old smooth Hawke/Wraith caps later rejected; not current short-hair evidence.\n- Earlier ZIP/PDF at this parent directory are retained unchanged as pre-dual history.\n\nNo FIX04, male models, unrelated branches or old archive files were overwritten.\n')
 # Seed LFS objects by hardlink: the1.5GB source archive must not be duplicated on disk.
 artifacts=[]
 for p in sorted(dest.rglob('*')):
  if p.is_file() and p.suffix.lower() in BIN_SUFFIX:
   h=sha(p);obj=G/'.git/lfs/objects'/h[:2]/h[2:4]/h;obj.parent.mkdir(parents=True,exist_ok=True)
   if not obj.exists():os.link(p,obj)
   artifacts.append((p,h))
 git('add','--sparse','--',DEST,PREFIX+'/README.md');changed=git('diff','--cached','--name-only').splitlines();assert changed and all(n.startswith(DEST+'/') or n==PREFIX+'/README.md' for n in changed)
 for p,h in artifacts:assert 'oid sha256:'+h in git('show',':'+p.relative_to(G).as_posix())
 git('commit','-m','Publish complete women FIX05 V10 WORKING sources: refined short-hair mesh and UV, editable textures, protected originals unchanged; native NOT RUN')
 source_commit=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==BASE;assert refs()['refs/heads/'+BR]==BASE;save(status='pushing_sources',source_snapshot_commit=source_commit,changed_files=len(changed),lfs_artifacts=len(artifacts),archive_sha256=receipt['sha256'],archive_bytes=receipt['bytes']);git('push','origin','HEAD:refs/heads/'+BR)
 after=refs();assert_branch_only(before,after,source_commit);assert git('rev-parse','HEAD:'+OLD)==old_tree;save(status='verifying_remote_contents_and_downloads',published=True,old_V8c_tree_unchanged=True)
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
 pubfile=dest/'GITHUB_PUBLICATION_SHORT_HAIR_V10.json';pubfile.write_text(json.dumps(public,indent=2));git('add','--sparse','--',pubfile.relative_to(G).as_posix());assert git('diff','--cached','--name-only')==pubfile.relative_to(G).as_posix();git('commit','-m','Record independently verified GitHub V10 source and LFS download receipt');commit=git('rev-parse','HEAD');assert git('rev-parse','HEAD^')==source_commit;assert refs()['refs/heads/'+BR]==source_commit;save(status='pushing_verified_receipt',commit=commit,all_remote_binary_downloads_sha256_verified=True,verified_downloads=verified);git('push','origin','HEAD:refs/heads/'+BR)
 finalrefs=refs();assert_branch_only(before,finalrefs,commit);assert git('rev-parse','HEAD:'+OLD)==old_tree;git('fetch','--no-tags','origin',BR);assert git('rev-parse','FETCH_HEAD')==commit;assert git('show','FETCH_HEAD:'+pubfile.relative_to(G).as_posix())==pubfile.read_text().strip()
 save(status='complete',published=True,commit=commit,source_snapshot_commit=source_commit,all_remote_binary_downloads_sha256_verified=True,unique_binary_objects_verified=len(verified),unrelated_branches_unchanged=True,old_commit_and_archives_preserved=True,folder_url=baseurl+'/tree/'+commit+'/'+DEST,archive_url=baseurl+'/blob/'+commit+'/'+DEST+'/'+receipt['archive'],archive_direct_url='https://media.githubusercontent.com/media/'+REPO+'/'+commit+'/'+DEST+'/'+receipt['archive'],review_pdf_url=baseurl+'/blob/'+commit+'/'+DEST+'/review/HAWKE_WRAITH_SHORT_HAIR_V10_REVIEW.pdf',public_verification_receipt_url=baseurl+'/blob/'+commit+'/'+DEST+'/GITHUB_PUBLICATION_SHORT_HAIR_V10.json')
except Exception as e:save(status='failed',error=type(e).__name__+' '+str(e)[:1800]);raise
