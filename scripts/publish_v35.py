"""Publish checked V35 as one complete ordinary source archive, keeping history.
Requires source-only QA; never represents that QA as native StudioMDL success.
Temporary LFS storage uses a hardlink, avoiding another large archive copy.
"""
from pathlib import Path
import os,json,hashlib,shutil,subprocess,urllib.request,urllib.parse,zipfile
R=Path('/home/user');S=R/'.cache/groennerland-github-v10-stage';D=R/'compile/v35';P=R/'backup/V35_PUBLICATION.json';L=Path('/tmp/groennerland-v35-lfs');REPO='DrStrasse/GroennerlandBackUpRepo'
SSH=['ssh','-i','/tmp/groennerland-v24-github-key','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=/tmp/groennerland-v24-known-hosts','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443'];env=os.environ.copy();env.update(GIT_SSH_COMMAND=' '.join(SSH+['-o','Hostname=ssh.github.com']),GIT_TERMINAL_PROMPT='0',GIT_LFS_SKIP_SMUDGE='1',PATH=str(R/'.local/bin')+':'+env.get('PATH',''));state={'version':'v35','scope':'One complete short-name source/material archive; ordered QC sections; no patch layering','published':False,'remote_archive_verified':False,'compiler_executed':False,'runtime_accepted':False}
def save(phase,**kw):
 state.update(phase=phase,**kw);P.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n');print('V35_PUBLICATION',phase,flush=True)
def git(*args):
 p=subprocess.run(['git','-c','gc.auto=0','-c','lfs.storage='+str(L),*args],cwd=S,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('Git '+str(args[:2])+' failed: '+p.stderr[-2600:])
 return p.stdout.strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
try:
 assert not P.exists(),'One-shot publication has receipt; inspect/resume instead of repeating'
 assert not git('status','--porcelain');before=git('rev-parse','HEAD');assert before=='28115e28e03245abf3f7daac9390a1d43f6fac37';assert git('ls-remote','origin','refs/heads/main').split()[0]==before
 qa=json.loads((D/'QA_REPORT.json').read_text());build=json.loads((D/'BUILD_REPORT.json').read_text())
 assert qa['status']=='PASS_ARCHIVE_SOURCE_REFERENCES_AND_QC_LINT_ONLY' and qa['qc_sets']==16 and qa['qc_section_order_and_original_directive_content_checked']==16 and qa['material_resolution_identity_preserved'] and not qa['compiler_executed']
 assert 'LOCAL_INPUT_VALIDATION_PASSED 16' in (D/'DELIVERED_VALIDATOR.log').read_text()
 archive=Path(build['archive_temporary_path']);assert archive.name=='sources_v35.zip' and archive.is_file();oid=sha(archive);size=archive.stat().st_size
 receipt={'version':'v35','archive':'sources_v35.zip','bytes':size,'sha256':oid,'archive_members':qa['archive_files_verified'],'source_qc_sets_passed':16,'qc_sections_ordered':True,'material_resolution_identity_preserved':True,'geometry_and_rig_unchanged':True,'requires_older_package':False,'compiler_executed':False,'runtime_accepted':False}
 (D/'PACKAGE_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n');(D/'SHA256SUMS.txt').write_text(oid+'  sources_v35.zip\n');save('preflight',previous_commit=before,archive=receipt)
 cache=L/'objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True);assert not cache.exists();os.link(archive,cache)
 out=S/'compile/v35';assert not out.exists();out.mkdir(parents=True)
 for name in ['README.md','KNOWN_ISSUES.md','index.json','manifest.json','names.csv','paths.csv','QA_REPORT.json','BUILD_REPORT.json','DELIVERED_VALIDATOR.log','PACKAGE_VERIFICATION.json','SHA256SUMS.txt']:
  if name=='BUILD_REPORT.json':(out/name).write_text(json.dumps({k:v for k,v in build.items() if k!='archive_temporary_path'},indent=2)+'\n')
  else:copy(D/name,out/name)
 with zipfile.ZipFile(archive) as z:
  for name in ['validate_inputs.py','compile_all.py','install_materials.py','check_compiled_set.py','collect_compiled.py']:(out/name).write_bytes(z.read('v35/'+name))
 (out/'sources_v35.zip').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(size)+'\n')
 scripts=['v35_naming.py','qc_order_v35.py','build_v35.py','verify_v35.py','publish_v35.py']
 for name in scripts:copy(R/'scripts'/name,S/'scripts'/name)
 copy(R/'USER_QC_RULES.md',S/'USER_QC_RULES.md')
 banner='''# V35 — один полный архив, короткие имена и упорядоченные QC

## [Скачать полный V35 — sources_v35.zip](compile/v35/sources_v35.zip)

На странице архива нажмите **Download raw file**. Размер — 226 854 008 байт (~227 МБ).

**Никакие предыдущие версии или патчи не нужны.** В ZIP обычные папки `v35/modelsrc/` и `v35/addon/materials/`, 16 QC и все исходные SMD/VTA/VRD/VMT/VTF. Нет вложенных патчей и обязательного установщика.

1. Распаковать, желательно в короткий путь, например `D:\\gr35`.
2. Скопировать `v35/addon/materials/` в `GarrysMod/garrysmod/materials/`.
3. В Crowbar открыть нужный `model.qc` из `v35/modelsrc/` и компилировать своим подходящим Garry’s Mod StudioMDL.

Для SEC male_04 service: `v35/modelsrc/h/m04/sec/svc/model.qc`. Выходная модель — `models/gr/v35/h/m04/sec/svc.mdl`, материалы — `materials/models/gr/v35/`.

### Что изменено

- SMD/VMT/VTF, каталоги и связанные ссылки сокращены; [таблица старых и новых путей](compile/v35/names.csv). Имена ресурсов с расширением не длиннее 27 байт.
- Однострочные bodygroup-записи V34, связанные с пользовательским `unknown command "studio"`, развёрнуты по [зафиксированному образцу](USER_QC_RULES.md): заголовок, скобки, каждая запись `studio`/`blank` на отдельных строках.
- Во всех QC последовательность разделов: настройки → базовая геометрия/мимика → **все бодигруппы подряд** → скины → привязки/процедурные кости → анимации → физика. Сохранены номера бодигрупп, порядок состояний, регистр и параметры команд внутри остальных блоков.
- Сокращённые VMT имеют уникальные смысловые метки, чтобы поиск по нескольким `$cdmaterials` не подменял материалы другой личности/формы.

### Что проверено — и что не проверено

Проверены хеши 1348 членов ZIP, зависимости 16/16 QC, порядок разделов и сохранность содержимого блоков, правильность разрешения материалов. Все 608 SMD сохранили геометрию, UV, веса и кости; 240 VTF и 15 VTA побайтно неизменны. [Отчёт](compile/v35/QA_REPORT.json) · [SHA256](compile/v35/SHA256SUMS.txt).

**Настоящий StudioMDL и игра здесь не запускались.** Это исходники для проверки компиляцией, не подтверждённая готовая модель. Геометрические дефекты V34 не исправлены переименованием; [известные ограничения](compile/v35/KNOWN_ISSUES.md). Успешная компиляция V35 пока не подтверждена.

[Инструкция](compile/v35/README.md) · [Список моделей](compile/v35/paths.csv).

---

<details>
<summary>Предыдущие версии и история (старые утверждения не заменяют текущий статус; V34 завершился у пользователя ошибкой компиляции)</summary>

'''
 old=(S/'README.md').read_text();(S/'README.md').write_text(banner+old+'\n</details>\n')
 git('add','README.md','USER_QC_RULES.md','compile/v35',*['scripts/'+n for n in scripts]);save('committing');git('commit','-m','V35: shorten source/material names, expand bodygroups and order QC sections; source-only QA');commit=git('rev-parse','HEAD');assert 'oid sha256:'+oid in git('show','HEAD:compile/v35/sources_v35.zip');save('pushing',commit=commit);git('push','origin','main');assert git('ls-remote','origin','refs/heads/main').split()[0]==commit;save('verifying_remote',published=True)
 authproc=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':size}]}).encode()
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
 obj=batch['objects'][0];assert obj['oid']==oid and not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();remote_size=0
 with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=240) as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b);remote_size+=len(b)
 assert h.hexdigest()==oid and remote_size==size;assert not git('status','--porcelain');save('complete',remote_archive_verified=True,remote_bytes=remote_size,remote_sha256=h.hexdigest(),commit_url='https://github.com/'+REPO+'/commit/'+commit,archive_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v35/sources_v35.zip',readme_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v35/README.md');print('V35_COMPLETE_ARCHIVE_PUBLISHED_AND_VERIFIED',commit,flush=True)
except Exception as e:save('failed',error=str(e));raise
