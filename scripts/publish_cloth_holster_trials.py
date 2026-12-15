"""One-shot preview-only publication, preserve accepted complete V35 archive."""
from pathlib import Path
import sys,json,shutil,hashlib,urllib.request,urllib.parse,subprocess
R=Path('/home/user');sys.path.insert(0,str(R/'scripts'));import publish_v35_final as p
Q=Path('/var/tmp/gr39');T=p.S/'previews/cloth_holster_trials';P=R/'backup/CLOTH_HOLSTER_PREVIEW_PUBLICATION.json';assert not P.exists();assert not p.git('status','--porcelain');before=p.git('rev-parse','HEAD');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==before;archive_pointer=p.git('show','HEAD:compile/v35/sources_v35.zip');qa=json.loads((Q/'TRIAL_QA.json').read_text());assert qa['status']=='PASS_SOURCE_PREVIEW_TESTS_ONLY' and len(qa['holster_cases'])==24;accessories=json.loads((Q/'APPROVED_ACCESSORY_INTEGRATION.json').read_text());assert accessories['human_source_sets']==15 and accessories['armband_source_sets']==6
names=['cloth_baseline','cloth_pants','cloth_both','trousers_close_baseline','trousers_close_pants','tunic_close_baseline','tunic_close_both','weave_macro_baseline','weave_macro_pants','tunic_macro_baseline','tunic_macro_both','holster_before','holster_after']
def cp(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
for name in names:cp(Q/'previews'/(name+'.jpg'),T/'renders'/(name+'.jpg'))
for src in (Q/'trial_overlay').rglob('*'):
 if src.is_file():cp(src,T/'trial_source'/src.relative_to(Q/'trial_overlay'))
for name in ['CLOTH_HOLSTER_TRIAL_REPORT.json','TRIAL_QA.json','APPROVED_ACCESSORY_INTEGRATION.json']:cp(Q/name,T/name)
cp(R/'backup/OFFICER_FIT2_APPROVAL.json',T/'OFFICER_FIT2_APPROVAL.json')
for name in ['trial_cloth.png','trial_collar.png','weave_normal.png']:cp(Q/name,T/'texture_details'/name)
scripts=['build_cloth_holster_trials.py','render_cloth_holster_trials.py','render_cloth_holster_detail.py','audit_cloth_holster_trials.py','stage_approved_officer_accessories.py','publish_cloth_holster_trials.py']
for name in scripts:cp(R/'scripts'/name,p.S/'scripts'/name)
text='''# Следующий просмотр: ткань формы и посадка кобуры

**Только превью. Полный принятый sources_v35.zip не заменён.** Нагрудная плита киборга не менялась. Утверждённые три оправы, их исправленная посадка и новые правые повязки сохранены.

## Три сравнения ткани

Одинаковая исходная геометрия, камера и свет. В ОБОИХ случаях импортируются исходные нормали SMD: сглаживание не включается только ради красивого результата «после». Меняются только UV/материалы выбранной ткани. Созданы реальные цветовые VTF, normal VTF и VMT с `$bumpmap`, а не исключительно процедурный эффект в Blender.

Средний RGB основного сукна строго прежний: **69, 82, 74**. Мелкое переплетение и небольшой рельеф намеренно видны главным образом вблизи, без крупной «мешковины», перекраски или нарисованных теней. Обувь, шнурки, лампасы, металл, ремень и фурнитура сохранены. Ткань воротника/обшлагов использует свой прежний тёмный цвет.

Это проба на male_04 army service; после выбора материал будет перенесён с сохранением собственных цветов ведомств, полевой формы и офисного/парадного skin. В этой пробе **не изменялись силуэт, складки, веса и физическая жёсткость** — улучшена фактура поверхности. Игровой вид normal-карты требует проверки в Source.

### Исходное состояние

![Исходное](renders/cloth_baseline.jpg)

### Вариант A — фактура только на брюках

![Только брюки](renders/cloth_pants.jpg)

### Вариант B — фактура на брюках и кителе

![Брюки и китель](renders/cloth_both.jpg)

## Брюки вблизи

### Было

![Брюки до](renders/weave_macro_baseline.jpg)

### Стало — тот же участок и натуральный масштаб плетения

![Брюки после](renders/weave_macro_pants.jpg)

[Более общий вид до](renders/trousers_close_baseline.jpg) · [Более общий вид после](renders/trousers_close_pants.jpg)

## Китель вблизи

### Было

![Китель до](renders/tunic_macro_baseline.jpg)

### Стало

![Китель после](renders/tunic_macro_both.jpg)

[Более общий вид до](renders/tunic_close_baseline.jpg) · [Более общий вид после](renders/tunic_close_both.jpg)

## Кобура немного выше и ближе к корпусу

Вся существующая кобура вместе с пистолетом перемещена жёстко: **+0.40 SU по X к корпусу (10.16 мм), +0.45 SU по Z вверх (11.43 мм)**. Без изменения формы, нормалей, UV, весов или исходного bind. Применено в изолированной пробе к 12 служебным комплектам.

### До

![Кобура до](renders/holster_before.jpg)

### После

![Кобура после](renders/holster_after.jpg)

Проверены плотные горизонтальные лучи от поверхности кобуры к телу/кителю/ремню: **12 комплектов × 2 кителя = 24 случая**, свыше 105 тысяч успешных проб после перемещения суммарно. Наименьший просвет в этой направленной проверке — примерно **0.2732 SU / 6.94 мм**. Это не полная знаковая коллизия, не тест всех поз и не игровая проверка.

## Утверждённые очки и повязки

Собраны в отдельной рабочей копии: 15 человеческих QC, 45 SMD оправ; 6 ORPO/SEC QC с 9 SMD правых повязок. Новые группы добавляются после прежних, старые skin-семейства/директивы/индексы сохранены. ORPO: `нет / ORPO`; SEC: `нет / Komitet / Gestapo`; очки: `нет / овальные / круглые / тёмные`. Это не новая раздача и не установочный патч. [Отчёт подготовки](APPROVED_ACCESSORY_INTEGRATION.json).

## Что требуется выбрать

1. **A — ткань только на брюках** или **B — на брюках и кителе** (либо указать правку).
2. Устраивает ли показанная более высокая/близкая посадка кобуры?

После решения — перенос выбранной фактуры на остальные комплекты с сохранением цветов, итоговые проверки и один полный обычный архив. Никакой установки поверх старых патчей.

[Исходниковые проверки](TRIAL_QA.json) · [Состав проб](CLOTH_HOLSTER_TRIAL_REPORT.json)

Blender-рендеры реальных SMD/VTF. **StudioMDL и Garry’s Mod здесь не запускались.** Наличие файлов в trial_source предназначено для проверки воспроизводимости, не для замены файлов принятого комплекта вручную.
''';(T/'README.md').write_text(text)
manifest={str(f.relative_to(T)):{'sha256':p.sha(f),'bytes':f.stat().st_size} for f in T.rglob('*') if f.is_file()};(T/'PREVIEW_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');p.git('add','--sparse','previews/cloth_holster_trials',*['scripts/'+n for n in scripts]);assert not p.git('diff','--cached','--name-only','compile');p.git('commit','-m','Preview only: subtle source-real trouser/tunic weave options and higher closer officer holster; record approved accessory integration');commit=p.git('rev-parse','HEAD');assert p.git('show','HEAD:compile/v35/sources_v35.zip')==archive_pointer;p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==commit
objects={}
for f in T.rglob('*'):
 if f.is_file() and p.git('check-attr','filter','--',str(f.relative_to(p.S))).endswith(': lfs'):
  oid=p.sha(f);objects[oid]={'oid':oid,'size':f.stat().st_size,'file':str(f.relative_to(T))}
authproc=subprocess.run(p.SSH+['git@ssh.github.com','git-lfs-authenticate',p.REPO+'.git','download'],env=p.env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+p.REPO,'https://github.com/'+p.REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':v['oid'],'size':v['size']} for v in objects.values()]}).encode()
with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
verified=[]
for obj in batch['objects']:
 assert not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();size=0
 with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=90) as f:
  for block in iter(lambda:f.read(1024*1024),b''):size+=len(block);h.update(block)
 assert obj['oid']==h.hexdigest() and size==objects[obj['oid']]['size'];verified.append(objects[obj['oid']])
assert len(verified)==len(objects) and len(verified)>=16;assert not p.git('status','--porcelain');P.write_text(json.dumps({'published':True,'commit':commit,'preview_url':'https://github.com/'+p.REPO+'/tree/'+commit+'/previews/cloth_holster_trials','remote_LFS_objects_verified':verified,'accepted_full_archive_pointer_unchanged':True,'final_models_published':False,'awaiting_visual_approval':['fabric scope A trousers only vs B trousers and tunic','higher closer holster'],'native_compile_executed':False,'game_executed':False},indent=2)+'\n');print('CLOTH_HOLSTER_PREVIEWS_PUBLISHED_VERIFIED',commit,len(verified),flush=True)
