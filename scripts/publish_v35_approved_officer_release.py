"""Publish full approved V35 ordinary archive and independently verify remote LFS.
One shot; never publish a patch tree. Credentials remain outside deliverables.
"""
from pathlib import Path
import sys,json,os,shutil,subprocess,urllib.request,urllib.parse,hashlib
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));import publish_v35_final as p
Q=Path('/var/tmp/gr40');D=Q/'release/v35';P=R/'backup/V35_APPROVED_OFFICER_PUBLICATION.json';assert not P.exists();assert not p.git('status','--porcelain');before=p.git('rev-parse','HEAD');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==before
receipt=json.loads((Q/'PACKAGE_VERIFICATION.json').read_text());assert receipt['status']=='PASS_READY_FOR_GITHUB_PUBLICATION' and receipt['all_archive_members_independently_hashed'];Z=Path(receipt['archive_temporary_path']);oid=p.sha(Z);size=Z.stat().st_size;assert oid==receipt['sha256'] and size==receipt['bytes'];assert 'oid sha256:916ae769ad695ce4ba60849686a31027f79f8e854a0d7c4b9f50dd65fbf9c47b' in p.git('show','HEAD:compile/v35/sources_v35.zip')
cache=p.L/'objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True);assert not cache.exists();os.link(Z,cache)
def cp(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
C=p.S/'compile/v35'
for name in ['README.md','KNOWN_ISSUES.md','FINAL_CHANGES.md','FINAL_QA.json','FINAL_PREVIEW.jpg','manifest.json','index.json','ADDITIONS.csv','OFFICER_BUILD_REPORT.json','OFFICER_SCOPE_AND_POSE_QA.json','HOLSTER_4MM_QA.json','HOLSTER_4MM_REPORT.json','SOURCE_VALIDATION.json','SOURCE_VALIDATION.log','validate_inputs.py','BASELINE_FINAL_QA.json','OFFICER_FIT2_APPROVAL.json','CLOTH_HOLSTER_APPROVAL.json']:cp(D/name,C/name)
public={k:v for k,v in receipt.items() if k!='archive_temporary_path'}
for name in ['PACKAGE_VERIFICATION.json','FINAL_PACKAGE_VERIFICATION.json','BUILD_REPORT.json']:(C/name).write_text(json.dumps(public,indent=2)+'\n')
(C/'QA_REPORT.json').write_bytes((D/'FINAL_QA.json').read_bytes());cp(Q/'FINAL_DELIVERED_VALIDATOR.log',C/'FINAL_DELIVERED_VALIDATOR.log');(C/'SHA256SUMS.txt').write_text(oid+'  sources_v35.zip\n');(C/'sources_v35.zip').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(size)+'\n')
# Publish the small exact final holster views as well, not another separate model archive.
T=p.S/'previews/approved_officers_final';T.mkdir(parents=True,exist_ok=True)
for src,dst in [(Q/'previews/holster_extra4mm.jpg','holster_final.jpg'),(Q/'previews/holster_mount_close.jpg','holster_mount_close.jpg'),(Path('/var/tmp/gr39/previews/holster_after.jpg'),'holster_previous.jpg'),(Q/'final_previews/complete_tree_cloth_army.jpg','cloth_army_final.jpg'),(Q/'final_previews/complete_tree_cloth_sec.jpg','cloth_sec_final.jpg')]:cp(src,T/dst)
(T/'README.md').write_text('''# Утверждённые офицерские дополнения — итоговая посадка

Кобура дополнительно поднята на **4 мм** в разрешённом пользователем диапазоне 2–5 мм. Близость к корпусу не менялась. Общий подъём относительно final_fittings2 — **15.43 мм**, сдвиг к корпусу **10.16 мм**. Сохранены все три оправы, правые ORPO/Komitet/Gestapo-повязки и утверждённая ткань B. Плита киборга неизменна.

[Полный обычный архив](../../compile/v35/sources_v35.zip) · [Текущий QA](../../compile/v35/FINAL_QA.json)

## Предыдущее положение

![Предыдущее](holster_previous.jpg)

## Ещё +4 мм вверх

![Итог](holster_final.jpg)

## Верхний край у ремня крупно

![Крепление](holster_mount_close.jpg)

Эти пары держат прежнюю ткань контекста одинаковой для сравнения только положения. Новая ткань B присутствует в полном архиве; ниже — фактические ткани собранного дерева.

![Army](cloth_army_final.jpg)

![SEC](cloth_sec_final.jpg)

Зависимости исходников 16/16 PASS; 54 новых аксессуара × 46 авторских поз = 2484 сочетания, конечные координаты, 0 граней ниже 1% среди изначально невырожденных. Проверки не заменяют StudioMDL/игру: они НЕ запускались. Нужен современный GMod StudioMDL с лимитом64; max материалов в этом наборе39.
''')
scripts=['refine_officer_holster_4mm.py','render_officer_holster_4mm.py','build_v35_approved_officer_release.py','audit_v35_approved_officer_release.py','render_v35_approved_officer_release.py','package_v35_approved_officer_release.py','publish_v35_approved_officer_release.py']
for name in scripts:cp(R/'scripts'/name,p.S/'scripts'/name)
for name in ['GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md']:cp(R/name,p.S/name)
(p.S/'README.md').write_text('''# V35 — полный утверждённый комплект офицерских дополнений

**[Скачать полный sources_v35.zip](compile/v35/sources_v35.zip)** · [Инструкция](compile/v35/README.md) · [Итоговый QA](compile/v35/FINAL_QA.json) · [Посадка кобуры крупно](previews/approved_officers_final/README.md)

Ревизия `approved_officers_clothB_holster4mm`. Один обычный полный архив исходников, не патч. Распаковать в новую пустую папку; старые архивы не нужны. Пространство имён прежнее `gr/v35`.

- Все три оправы для офицеров: нет / овальные / круглые / тёмные; индивидуальная близкая посадка male04/07/09.
- Правые съёмные повязки: ORPO зелёная; SEC красные Komitet/Gestapo. Гербы пользователя; FG не переписана.
- Утверждённое сукно B на брюках и кителе, сохранены ведомственные и офисные/парадные цвета; полевая форма сохраняет исходный woodland.
- Кобура ещё на4мм выше, близость сохранена. Всего +15.43мм вверх /10.16мм к корпусу относительно final_fittings2.
- Старые bodygroup/skin индексы, скелеты, bind, VRD, погоны, шнурки, полевые ремни и исходники киборга сохранены. Принятая плита киборга не менялась.

**16/16 комплектов** прошли standalone-проверку исходников/зависимостей и хешей. Новые аксессуары: **54 × 46 = 2484** авторских FK/LBS сочетания. Это не игровые клипы и не полная коллизия.

**Нужен современный GMod StudioMDL с лимитом64 материалов** (максимум здесь39). Официальное обновление инструментов подняло лимит32→64. [1](https://gmod.facepunch.com/changelist/4019)

**Нативный StudioMDL и игра НЕ запускались.** Линзы, мимика, уборы, физика и унаследованные игровые дефекты требуют настоящей проверки. Исторические поставки сохранены в истории репозитория.

Размер: '''+str(size)+''' байт. SHA-256: `'''+oid+'''`.
''')
p.git('add','--sparse','README.md','GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md','compile/v35','previews/approved_officers_final',*['scripts/'+x for x in scripts]);p.git('commit','-m','V35 full approved officer release: three fitted glasses, removable right bands, cloth B colors preserved, holster extra4mm; modern GMod64 budget');commit=p.git('rev-parse','HEAD');assert 'oid sha256:'+oid in p.git('show','HEAD:compile/v35/sources_v35.zip');p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==commit
objects={oid:{'oid':oid,'size':size,'file':'compile/v35/sources_v35.zip'}}
for src in list(T.glob('*.jpg'))+[C/'FINAL_PREVIEW.jpg']:
 h=p.sha(src);objects[h]={'oid':h,'size':src.stat().st_size,'file':str(src.relative_to(p.S))}
authproc=subprocess.run(p.SSH+['git@ssh.github.com','git-lfs-authenticate',p.REPO+'.git','download'],env=p.env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+p.REPO,'https://github.com/'+p.REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':v['oid'],'size':v['size']} for v in objects.values()]}).encode()
with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
verified=[]
for obj in batch['objects']:
 assert not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();count=0
 with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=240) as f:
  for block in iter(lambda:f.read(1024*1024),b''):count+=len(block);h.update(block)
 assert h.hexdigest()==obj['oid'] and count==objects[obj['oid']]['size'];verified.append(objects[obj['oid']]);print('REMOTE_LFS_MEDIA_VERIFIED',objects[obj['oid']]['file'],count,flush=True)
assert len(verified)==len(objects) and not p.git('status','--porcelain');state={'published':True,'revision':receipt['revision'],'archive_commit':commit,'archive_url':'https://github.com/'+p.REPO+'/blob/'+commit+'/compile/v35/sources_v35.zip','preview_url':'https://github.com/'+p.REPO+'/tree/'+commit+'/previews/approved_officers_final','archive_sha256':oid,'archive_bytes':size,'archive_members':receipt['archive_members'],'all_archive_members_checked':True,'actual_remote_LFS_media_verified':verified,'source_sets':16,'requires_older_package':False,'compiler_executed':False,'runtime_accepted':False};P.write_text(json.dumps(state,indent=2)+'\n');print('FULL_APPROVED_OFFICER_RELEASE_PUBLISHED_REMOTE_VERIFIED',commit,oid,flush=True)
