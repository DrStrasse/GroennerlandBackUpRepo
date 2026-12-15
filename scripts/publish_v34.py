"""Publish one complete V34 source ZIP. Keep all previous archives/history.
Transient LFS storage on /tmp avoids copying a 227 MB archive into full workspace.
No compiler or game execution, no credentials in package or status output.
"""
from pathlib import Path
import os,json,hashlib,shutil,subprocess,urllib.request,urllib.parse
R=Path('/home/user');S=R/'.cache/groennerland-github-v10-stage';D=R/'compile/v34';P=R/'backup/V34_PUBLICATION.json';L=Path('/tmp/groennerland-v34-lfs');REPO='DrStrasse/GroennerlandBackUpRepo'
SSH=['ssh','-i','/tmp/groennerland-v24-github-key','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=/tmp/groennerland-v24-known-hosts','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443'];env=os.environ.copy();env.update(GIT_SSH_COMMAND=' '.join(SSH+['-o','Hostname=ssh.github.com']),GIT_TERMINAL_PROMPT='0',GIT_LFS_SKIP_SMUDGE='1',PATH=str(R/'.local/bin')+':'+env.get('PATH',''));state={'version':'v34','scope':'Single complete consolidated source/material ZIP; no older archive required. V33 defects remain integrated and documented.','published':False,'remote_archive_verified':False,'compiler_executed':False,'runtime_accepted':False}
def save(phase,**kw):state.update(phase=phase,**kw);P.write_text(json.dumps(state,ensure_ascii=False,indent=2));print('V34_PUBLICATION',phase,flush=True)
def git(*args):
 p=subprocess.run(['git','-c','gc.auto=0','-c','lfs.storage='+str(L),*args],cwd=S,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('Git '+str(args[:2])+' failed: '+p.stderr[-2600:])
 return p.stdout.strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
try:
 assert not P.exists(),'One-shot publisher has receipt; inspect/resume, do not repeat';assert not git('status','--porcelain');before=git('rev-parse','HEAD');assert before=='87066ccb5d1588df43211f639b734921287de2bd';assert git('ls-remote','origin','refs/heads/main').split()[0]==before
 receipt=json.loads((D/'PACKAGE_VERIFICATION.json').read_text());assert receipt['all_members_hash_verified'] and receipt['local_dependency_sets_passed']==16 and not receipt['requires_older_package'];archive=Path(receipt['archive_temporary_path']);assert archive.is_file() and sha(archive)==receipt['sha256'];oid=receipt['sha256'];save('preflight',previous_commit=before,archive={k:v for k,v in receipt.items() if k!='archive_temporary_path'})
 cache=L/'objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True);assert not cache.exists();os.link(archive,cache)
 out=S/'compile/v34';assert not out.exists();out.mkdir(parents=True)
 for name in ['README.md','KNOWN_ISSUES.md','index.json','manifest.json','paths.csv','SHA256SUMS.txt','validate_inputs.py','compile_all.py','install_materials.py','check_compiled_set.py','collect_compiled.py']:copy(D/name,out/name)
 publicreceipt={k:v for k,v in receipt.items() if k!='archive_temporary_path'};(out/'PACKAGE_VERIFICATION.json').write_text(json.dumps(publicreceipt,indent=2)+'\n')
 for name in ['INPUT_VALIDATION.json','INTEGRATION.json','INTEGRATION_TESTS.json']:copy(D/'qa'/name,out/'qa'/name)
 (out/'compile_sources_v34.zip').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(receipt['bytes'])+'\n')
 for name in ['assemble_v34.py','test_v34_integrity.py','package_v34.py','publish_v34.py']:copy(R/'scripts'/name,S/'scripts'/name)
 banner='''# V34 — один полный архив для компиляции

## [Скачать полный V34 — compile_sources_v34.zip](compile/v34/compile_sources_v34.zip)

На странице архива нажмите **Download raw file**. Размер — 226 911 952 байта (~227 МБ).

**V30/V32/V33 отдельно скачивать и накладывать больше не нужно.** В одном архиве лежат обычные папки `v34/modelsrc/`, `v34/addon/materials/`, все SMD/VTA/VRD и 16 QC. Текущие изменения уже внесены в стандартные файлы. Отдельной папки экспериментального QC, вложенных патчей или обязательного установщика нет.

1. Распаковать ZIP.
2. Скопировать `v34/addon/materials/` в `garrysmod/materials/`.
3. В Crowbar выбрать нужный `model.qc` из `v34/modelsrc/` и компилировать своим подходящим StudioMDL.

[Инструкция](compile/v34/README.md) · [Список моделей](compile/v34/paths.csv) · [SHA256](compile/v34/SHA256SUMS.txt) · [Известные ограничения](compile/v34/KNOWN_ISSUES.md).

Модели и материалы используют единый namespace **groennerland/v34/**. Исходники/материалы полные; StudioMDL и установленная игра с её стандартными анимациями нужны отдельно. Проверены зависимости 16/16 QC и хеши всего архива. **Реальная компиляция и игра здесь не запускались.** Номер V34 не устраняет оставшиеся дефекты наколенников/других частей — они перечислены в ограничениях.

---

<details>
<summary>Архив предыдущих версий и история поставок</summary>

'''
 old=(S/'README.md').read_text();(S/'README.md').write_text(banner+old+'\n</details>\n');git('add','README.md','compile/v34',*['scripts/'+n for n in ['assemble_v34.py','test_v34_integrity.py','package_v34.py','publish_v34.py']]);save('committing');git('commit','-m','V34: one complete conventional source/material archive, integrate V32 and current knee work; no patch layering');commit=git('rev-parse','HEAD');assert 'oid sha256:'+oid in git('show','HEAD:compile/v34/compile_sources_v34.zip');save('pushing',commit=commit);git('push','origin','main');assert git('ls-remote','origin','refs/heads/main').split()[0]==commit;save('verifying_remote',published=True)
 authproc=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':receipt['bytes']}]}).encode()
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
 obj=batch['objects'][0];assert obj['oid']==oid and not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();size=0
 with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=240) as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b);size+=len(b)
 assert h.hexdigest()==oid and size==receipt['bytes'];assert not git('status','--porcelain');save('complete',remote_archive_verified=True,remote_bytes=size,remote_sha256=h.hexdigest(),commit_url='https://github.com/'+REPO+'/commit/'+commit,archive_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v34/compile_sources_v34.zip',readme_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v34/README.md');print('V34_COMPLETE_ARCHIVE_PUBLISHED_AND_VERIFIED',commit,flush=True)
except Exception as e:save('failed',error=str(e));raise
