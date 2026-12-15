"""Publish existing named SMD archives and ordinary source paths, no geometry changes.
One-shot. Uses existing authorized Git SSH. Never stores/prints authentication data.
"""
from pathlib import Path
import os,sys,json,hashlib,zipfile,subprocess,shutil,urllib.request,urllib.parse
R=Path('/home/user');S=R/'.cache/groennerland-github-v10-stage';STATUS=R/'backup/NAMED_SMD_V32_V33_PUBLICATION.json';REPO='DrStrasse/GroennerlandBackUpRepo'
SSH=['ssh','-i','/tmp/groennerland-v24-github-key','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=/tmp/groennerland-v24-known-hosts','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443'];env=os.environ.copy();env.update(GIT_SSH_COMMAND=' '.join(SSH+['-o','Hostname=ssh.github.com']),GIT_TERMINAL_PROMPT='0',GIT_LFS_SKIP_SMUDGE='1',PATH=str(R/'.local/bin')+':'+env.get('PATH',''))
state={'scope':'Ordinary named V32 changed SMD + separate V33 experimental SMD/QC/VRD and existing download ZIPs. No geometry changes or native compile.','published':False,'remote_archives_verified':False}
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def save(phase,**kw):state.update(phase=phase,**kw);STATUS.write_text(json.dumps(state,ensure_ascii=False,indent=2));print('NAMED_SMD_PUBLICATION',phase,flush=True)
def git(*args):
 p=subprocess.run(['git','-c','gc.auto=0',*args],cwd=S,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('Git '+str(args[:2])+' failed: '+p.stderr[-2400:])
 return p.stdout.strip()
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
def link(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);assert not dst.exists();os.link(src,dst)
def lfs(src,rel):
 oid=sha(src);cache=S/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True)
 if not cache.exists():os.link(src,cache)
 out=S/rel;out.parent.mkdir(parents=True,exist_ok=True);assert not out.exists();out.write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(src.stat().st_size)+'\n');return {'path':rel,'oid':oid,'size':src.stat().st_size}
def safe_rel(name):assert not Path(name).is_absolute() and '..' not in Path(name).parts and '\\' not in name;return Path(name)
try:
 assert not STATUS.exists(),'Publication already has receipt: inspect state, do not rerun blindly';assert not git('status','--porcelain'),'Git staging tree not clean';before=git('rev-parse','HEAD');assert before=='4e703bc6b52c73b22698e422721f156d50fbc355';assert git('ls-remote','origin','refs/heads/main').split()[0]==before;save('preflight',previous_commit=before)
 rows=json.loads((R/'compile/v32_patch1/PATCH_MANIFEST.json').read_text())['replacements'];source_hashes=[];unique={}
 assert not (S/'sources/v32').exists() and not (S/'sources/v33_experimental').exists()
 for row in rows:
  src=R/'compile/v32_patch1'/row['payload'];assert sha(src)==row['sha256'];rel='sources/v32/'+row['path'];link(src,S/rel);source_hashes.append({'path':rel,'sha256':row['sha256']});unique.setdefault(row['sha256'],rel)
 direct=R/'compile/direct_smd_sources'
 with zipfile.ZipFile(direct/'V32_CHANGED_SMD_named_paths.zip') as z:
  text=z.read('V32_CHANGED_SMD/README_RU.txt').decode();(S/'sources/v32/README.md').write_text('# V32 — обычные именованные SMD\n\n'+text);(S/'sources/v32/SMD_SHA256.json').write_bytes(z.read('V32_CHANGED_SMD/SMD_SHA256.json'))
 with zipfile.ZipFile(direct/'V33_EXPERIMENT_SMD_QC_VRD.zip') as z:
  for name in z.namelist():
   if not name.startswith('V33_EXPERIMENT/modelsrc/'):continue
   rel='sources/v33_experimental/'+name.removeprefix('V33_EXPERIMENT/');out=S/safe_rel(rel);out.parent.mkdir(parents=True,exist_ok=True)
   if name.endswith('.smd'):
    src=R/'staging/v33_knees_procedural'/Path(name).name;assert hashlib.sha256(z.read(name)).hexdigest()==sha(src);link(src,out)
   else:out.write_bytes(z.read(name))
   digest=sha(out);source_hashes.append({'path':rel,'sha256':digest});unique.setdefault(digest,rel)
  (S/'sources/v33_experimental/README.md').write_text('# V33 — экспериментальные SMD, QC и VRD\n\n'+z.read('V33_EXPERIMENT/README_RU.txt').decode())
 (S/'sources/v33_experimental/FILES_SHA256.json').write_text(json.dumps([r for r in source_hashes if r['path'].startswith('sources/v33_experimental/')],indent=2))
 archives=[]
 for name in ['V32_CHANGED_SMD_named_paths.zip','V33_EXPERIMENT_SMD_QC_VRD.zip']:archives.append(lfs(direct/name,'compile/direct_smd_sources/'+name))
 for name in ['SHA256SUMS.txt','FILES_VERIFIED.json']:copy(direct/name,S/'compile/direct_smd_sources'/name)
 archives.append(lfs(R/'compile/user_compile_kit_v1_bundle/groennerland_user_compile_kit_v1.zip','compile/user_compile_kit_v1_bundle/groennerland_user_compile_kit_v1.zip'))
 for name in ['README_RU.md','SHA256SUMS.txt','PACKAGE_VERIFICATION.json']:copy(R/'compile/user_compile_kit_v1_bundle'/name,S/'compile/user_compile_kit_v1_bundle'/name)
 for src,rel in [(R/'reports/v33/REPAIR_STATUS.md','reports/v33/REPAIR_STATUS.md'),(R/'reports/v33/procedural/KNEE_TESTS.json','reports/v33/procedural/KNEE_TESTS.json'),(R/'reports/v33/procedural/RIGIDITY_AND_VRD_TEST.json','reports/v33/procedural/RIGIDITY_AND_VRD_TEST.json'),(R/'scripts/publish_named_sources_v32_v33.py','scripts/publish_named_sources_v32_v33.py')]:copy(src,S/rel)
 banner='''# V32 / V33 — SMD по обычным путям и готовые ZIP исходников

| Версия | Открыть SMD в репозитории | Скачать ZIP |
|---|---|---|
| V32: 72 служебных низа + шлем с антенной V31 | [sources/v32/modelsrc](sources/v32/modelsrc) | [V32_CHANGED_SMD_named_paths.zip](compile/direct_smd_sources/V32_CHANGED_SMD_named_paths.zip) |
| V33: 3 экспериментальных наколенника + QC/VRD | [sources/v33_experimental/modelsrc/humans/male_04/army/field](sources/v33_experimental/modelsrc/humans/male_04/army/field) | [V33_EXPERIMENT_SMD_QC_VRD.zip](compile/direct_smd_sources/V33_EXPERIMENT_SMD_QC_VRD.zip) |

SMD лежат с нормальными именами (`lower_jackboots_plain.smd`, `part_knee_shoes.smd` и т. д.), без поиска по хешам. ZIP открываются обычным архиватором; установщик для получения SMD не нужен. Для ZIP на GitHub используйте **Download raw file**, а не скачивание Git LFS pointer.

Это **изменённые части**, а не полные персонажи: остальные исходники/материалы берутся из [неизменённой базы V30 RC1](compile/v30_rc1/compile_test_v30_rc1.zip). [Инструкция V32](sources/v32/README.md), [инструкция V33](sources/v33_experimental/README.md), [SHA256 двух архивов](compile/direct_smd_sources/SHA256SUMS.txt).

Для самостоятельной компиляции также сохранён уже подготовленный [комплект V32 + отдельный V33](compile/user_compile_kit_v1_bundle/groennerland_user_compile_kit_v1.zip) и [его инструкция](compile/user_compile_kit_v1_bundle/README_RU.md).

**V33 — эксперимент, не принятый ремонт:** подкладка и ремни имеют известные дефекты. QC использует отдельное имя `groennerland/v33_experimental/...`; стабильные QC не заменены. **StudioMDL и игра здесь не запускались.** Старые V30/V31/V32 архивы и история сохранены без изменений. [Текущие ограничения](reports/v33/REPAIR_STATUS.md).

---

'''
 (S/'README.md').write_text(banner+(S/'README.md').read_text());state.update(archives=archives,ordinary_source_files=len(source_hashes));git('add','README.md','sources/v32','sources/v33_experimental','compile/direct_smd_sources','compile/user_compile_kit_v1_bundle','reports/v33','scripts/publish_named_sources_v32_v33.py')
 # Ensure SMD blobs are actual text in Git, not pointers, and exact content-addressed objects.
 for r in source_hashes:
  if not r['path'].endswith('.smd'):continue
  typ=git('check-attr','filter','--',r['path']);assert typ.endswith(': unspecified'),typ
 for digest,rel in unique.items():
  p=subprocess.run(['git','show',':'+rel],cwd=S,env=env,capture_output=True,check=True);assert hashlib.sha256(p.stdout).hexdigest()==digest
 save('committing');git('commit','-m','Publish ordinary named V32 SMD and separate experimental V33 QC/VRD with direct source ZIPs');commit=git('rev-parse','HEAD');save('pushing',commit=commit);git('push','origin','main');assert git('ls-remote','origin','refs/heads/main').split()[0]==commit;save('verifying_remote',published=True)
 # Verify LFS bytes from authorized download endpoints, streaming without another disk copy.
 authproc=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':r['oid'],'size':r['size']} for r in archives]}).encode()
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
 verified=[]
 for obj in batch['objects']:
  assert not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();size=0
  with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=180) as f:
   for block in iter(lambda:f.read(1024*1024),b''):h.update(block);size+=len(block)
  expected=next(r for r in archives if r['oid']==obj['oid']);assert h.hexdigest()==obj['oid'] and size==expected['size'];verified.append({'path':expected['path'],'bytes':size,'sha256':h.hexdigest()});print('REMOTE_ARCHIVE_VERIFIED',expected['path'],flush=True)
 assert len(verified)==len(archives)
 # Verify every distinct ordinary source object through GitHub's HTTPS raw endpoint.
 raw_verified=[]
 for digest,rel in unique.items():
  url='https://raw.githubusercontent.com/'+REPO+'/'+commit+'/'+rel
  with urllib.request.urlopen(url,timeout=90) as f:data=f.read()
  assert hashlib.sha256(data).hexdigest()==digest;raw_verified.append(rel)
 assert not git('status','--porcelain');save('complete',remote_archives_verified=True,verified_archives=verified,distinct_raw_source_objects_verified=len(raw_verified),commit_url='https://github.com/'+REPO+'/commit/'+commit,v32_url='https://github.com/'+REPO+'/tree/'+commit+'/sources/v32/modelsrc',v33_url='https://github.com/'+REPO+'/tree/'+commit+'/sources/v33_experimental/modelsrc/humans/male_04/army/field');print('NAMED_SMD_GITHUB_PUBLICATION_COMPLETE',commit,flush=True)
except Exception as e:save('failed',error=str(e));raise
