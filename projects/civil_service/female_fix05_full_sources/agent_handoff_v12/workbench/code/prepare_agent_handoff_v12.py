"""Prepare browsable current sources + sanitized complete saved development artifacts.
Current source bytes are immutable. Historical code/logs are sanitized and labelled inactive.
No key files, auth directories, environment files or agent internal conversation are exported.
"""
from pathlib import Path
import os,sys,json,hashlib,shutil,re,zipfile,tarfile,collections,ast
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');SRC=R/'handoff_source_current_v12';O=R/'agent_handoff_v12_prepared';assert SRC.is_dir() and not O.exists();O.mkdir();BASE='d1944f63636362816458529856bae7c17002a046';REPO='https://github.com/DrStrasse/GroennerlandBackUpRepo';PREFIX='projects/civil_service/female_fix05_full_sources';BR='characters/civil-service-women-full-fix05';DEST=PREFIX+'/agent_handoff_v12';BIN={'.vtf','.png','.jpg','.jpeg','.pdf','.zip','.xz','.7z','.webp','.npz','.blend','.tga','.dds','.mdl','.vvd','.vtx'};TEXT={'.py','.json','.md','.txt','.log','.csv','.sh','.yaml','.yml','.ini','.cfg','.vmt','.qc'};records=[];sanitized=[];archive_records=[];excluded=[]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(s)
def safe_name(name):
 name=name.replace('\\','/');p=Path(name);return not re.match(r'^[A-Za-z]:',name) and not p.is_absolute() and '..' not in p.parts and not any(x.lower() in {'.git','.ssh','.gr-github-auth','.env','credentials','secrets','node_modules','__pycache__'} for x in p.parts) and p.suffix.lower() not in {'.key','.pem'}
def clean(s):
 s=s.replace('__SET_AUTHORIZED_SSH_KEY_PATH__','__SET_AUTHORIZED_SSH_KEY_PATH__').replace('__SET_KNOWN_HOSTS_PATH__','__SET_KNOWN_HOSTS_PATH__').replace('__REDACTED_AUTH_DIRECTORY__','__REDACTED_AUTH_DIRECTORY__')
 s=re.sub(r'-----BEGIN (?:[A-Z ]*PRIVATE KEY)-----[\s\S]*?-----END (?:[A-Z ]*PRIVATE KEY)-----','[REDACTED_PRIVATE_KEY_BLOCK]',s)
 s=re.sub(r'\b(?:github_pat_[A-Za-z0-9_]{20,}|gh[pousr]_[A-Za-z0-9]{20,})\b','[REDACTED_ACCESS_TOKEN]',s)
 s=re.sub(r'(?i)(authorization[\"\s:=]+(?:bearer|basic)\s+)[A-Za-z0-9+/=_\-.]{12,}',r'\1[REDACTED]',s)
 s=re.sub(r'https?://[^\s\"\'<>]+',lambda m: m[0].split('?',1)[0]+'?[REDACTED_SIGNED_QUERY]' if '?' in m[0] and re.search(r'(?i)(token|signature|x-amz|x-goog|credential|[?&]sig=|access_key)',m[0]) else re.sub(r'(https?://)[^/@\s:]+:[^/@\s]+@',r'\1[REDACTED]@',m[0]),s)
 return s
def export_file(src,dst,origin,immutable=False):
 assert safe_name(dst.relative_to(O).as_posix());dst.parent.mkdir(parents=True,exist_ok=True);h=sha(src);changed=False
 if src.suffix.lower() in TEXT:
  try:text=src.read_text()
  except UnicodeDecodeError:text=None
  if text is not None:
   safe=clean(text);changed=safe!=text
   if immutable:assert not changed,('PRIVATE_CONFIG_IN_CURRENT_SOURCE_STOP',src.relative_to(SRC).as_posix())
   if changed:dst.write_text(safe)
   else:
    try:os.link(src,dst)
    except OSError as e:
     if e.errno!=18:raise
     shutil.copy2(src,dst)
  else:shutil.copy2(src,dst)
 else:
  try:os.link(src,dst)
  except OSError as e:
   if e.errno!=18:raise
   shutil.copy2(src,dst)
 records.append({'path':dst.relative_to(O).as_posix(),'origin':origin,'source_sha256':h,'export_sha256':sha(dst),'bytes':dst.stat().st_size,'private_configuration_redacted':changed,'active_source':immutable})
 if changed:sanitized.append(dst.relative_to(O).as_posix())
# Exact current source tree: full V12, no edits or line-ending normalization.
manifest=json.loads((SRC/'FILES_SHA256.json').read_text());models=json.loads((SRC/'MODELS.json').read_text());assert len(models)==60 and all(m['model']!='female_wraith' for m in models)
for p in sorted(SRC.rglob('*')):
 if p.is_file():export_file(p,O/'source_current'/p.relative_to(SRC),'published_current_V12',True)
print('CURRENT_SOURCE_EXPORTED',len(manifest['files'])+1,flush=True)
# Freeze saved project work before producing new export logs/receipts; no live recursive copies.
files=[p for p in sorted(P.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and not p.name.startswith(('handoff_','AGENT_HANDOFF'))]
for p in files:
 rel=p.relative_to(P)
 if not safe_name(rel.as_posix()):excluded.append(rel.as_posix());continue
 suffix=p.suffix.lower()
 if suffix=='.py':target=O/'workbench/code'/rel
 elif suffix=='.json':target=O/'workbench/reports'/('current_v12' if any(x in p.name.lower() for x in ['without_wraith','current_without']) else 'historical')/rel
 elif suffix=='.log':target=O/'workbench/logs'/('current_v12' if 'without_wraith' in p.name.lower() else 'historical')/rel
 elif suffix in ['.md','.txt']:target=O/'workbench/notes'/rel
 elif suffix in ['.jpg','.jpeg','.pdf','.png']:target=O/'workbench/history/reviews'/rel
 elif suffix in ['.zip','.xz']:target=O/'workbench/history/checkpoints/archives'/rel
 else:target=O/'workbench/history/other_saved_inputs'/rel
 export_file(p,target,'saved_project_work_historical_unless_current_v12')
# Exact generic helpers referred to by historical scripts; no other model/men asset trees.
helpers={'uniform_v04_modular':['decode_texture.py','render_modular.py'],'uniform_fix02':['skinning.py'],'approval_v06':['smd_io_v26.py']}
for folder,names in helpers.items():
 for name in names:
  p=P.parent/folder/name
  if p.is_file():export_file(p,O/'workbench'/folder/name,'read_only_referenced_generic_helper')
# Expand saved checkpoints safely, so historical editable inputs can also be browsed by folder.
archives=[r for r in list(records) if r['path'].startswith('workbench/history/checkpoints/archives/')]
for row in archives:
 a=O/row['path'];target=O/'workbench/history/checkpoints/unpacked'/a.name.replace('.tar.xz','').replace('.zip','');members=[];changed=False
 if a.suffix.lower()=='.zip':
  with zipfile.ZipFile(a) as z:
   for info in z.infolist():
    if info.is_dir():continue
    name=info.filename.replace('\\','/')
    if not safe_name(name):excluded.append(a.name+':'+name);continue
    dst=target/name;dst.parent.mkdir(parents=True,exist_ok=True);data=z.read(info);is_text=Path(name).suffix.lower() in TEXT or not Path(name).suffix
    if is_text:
     try:original=data.decode();data=clean(original).encode();changed|=data!=original.encode()
     except UnicodeDecodeError:pass
    dst.write_bytes(data);members.append((name,dst))
 elif a.name.endswith('.tar.xz'):
  with tarfile.open(a) as tf:
   for info in tf:
    if not info.isfile():
     if info.issym() or info.islnk():excluded.append(a.name+':'+info.name)
     continue
    name=info.name.replace('\\','/')
    if not safe_name(name):excluded.append(a.name+':'+name);continue
    dst=target/name;dst.parent.mkdir(parents=True,exist_ok=True);data=tf.extractfile(info).read();is_text=Path(name).suffix.lower() in TEXT or not Path(name).suffix
    if is_text:
     try:original=data.decode();data=clean(original).encode();changed|=data!=original.encode()
     except UnicodeDecodeError:pass
    dst.write_bytes(data);members.append((name,dst))
 # If any archive text was redacted, rebuild the PUBLIC archive from sanitized extracted bytes.
 if changed:
  a.unlink()
  if a.suffix.lower()=='.zip':
   with zipfile.ZipFile(a,'w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
    for name,f in members:z.write(f,name)
  else:
   with tarfile.open(a,'w:xz',preset=6) as tf:
    for name,f in members:tf.add(f,arcname=name)
  row['export_sha256']=sha(a);row['bytes']=a.stat().st_size;row['private_configuration_redacted']=True;sanitized.append(row['path']+' (archive contents)')
 for name,f in members:records.append({'path':f.relative_to(O).as_posix(),'origin':'expanded_historical_checkpoint:'+a.name,'export_sha256':sha(f),'bytes':f.stat().st_size,'private_configuration_redacted':changed,'active_source':False})
 put(target/'HISTORICAL_CHECKPOINT_README.md','# Historical checkpoint — NOT CURRENT PACK\nThese editable inputs are retained for development/recovery only. Some include rejected Wraith or smooth-cap work. Wraith is EXCLUDED from the current roster. Never copy this tree over source_current or run its old installers blindly. Root AGENTS.md and CURRENT_STATE.md take precedence for current project membership. Private auth configuration, if present in original logs, has been redacted.\n')
 archive_records.append({'archive':a.relative_to(O).as_posix(),'expanded_directory':target.relative_to(O).as_posix(),'members':len(members),'public_sha256':sha(a),'private_configuration_redacted':changed})
 print('CHECKPOINT_EXPANDED',a.name,len(members),'redacted',changed,flush=True)
# Main handoff documents, authored for future agents from project facts/user constraints.
put(O/'AGENTS.md','''# Наставление будущим агентам

Область этой передачи — женский FIX05. Начинайте с [00_START_HERE.md](00_START_HERE.md), [CURRENT_STATE.md](CURRENT_STATE.md), затем [KNOWN_ISSUES.md](KNOWN_ISSUES.md). Это указания по проекту, не утверждение о готовом игровом релизе.

## Авторитетное текущее состояние
- Рабочая модельная база — **source_current/**, точная развёрнутая копия опубликованного V12. **10 персонажей ×6 ведомств =60 QC. Wraith полностью исключена по прямому указанию пользователя.** Не возвращать её из истории без нового явного разрешения.
- MODEL IDs: female_01/02/03/04/06/07, female_fang, female_hawke, female_rochelle, female_zoey. Не перенумеровывать их и не придумывать female_05.
- MODELS.json, CURRENT_ROSTER.csv и действующий manifest в source_current определяют состав, не старые логи, старые количества11/66 и не исторические архивы.
- Сборочный список брать ТОЛЬКО из source_current/MODELS.json. Никогда не собирать все QC рекурсивным glob по всей передаче: история содержит исключённые модели.
- workbench/ — сохранённые наработки, НЕ текущая сборочная база. Там есть отвергнутые/удалённые варианты и устаревшие тексты NOT_PUBLISHED/ACCEPTED/READY. Не переносить их статусы на актуальную модель.

## Что пользователь запретил портить
1. Оставшиеся60 ремней приняты и заблокированы: сверять SHA из source_current/qa_reports/without_removed_character_v12/USER_ACCEPTED_BELTS_RETAINED.json. Не править кобуры ради подгонки ремня; использовался адаптер на самом ремне.
2. Мужские модели, FIX04 и их повязки не менять; киборги отложены. Army без повязки.
3. Не удалять тканевый воротник и Ribbons. Не перекрашивать общие текстуры лица/юбки/обуви ради ног. Сохранять подол, UV, веса, все варианты, pants2/3. Проверять оба типа обуви под одним светом относительно лица/кистей.
4. Нужны настоящие отдельные меши уборов под внешние волосы. Headwear0 пустой,1/2/3 — базовые уборы,4/5/6 — реальные копии. Дубликат причёски не заменяет копию убора. Имя beret не гарантирует, что файл содержит именно берет: смотреть геометрию/материалы.
5. Не поднимать целиком берет для сокрытия пересечений и не срезать исходные волосы. Сохранять козырёк, тулью, эмблемы/канты и жёсткие веса Head1=1 у уборов. Подгонка индивидуальная по каждому владельцу; встроенные волосы не превращать в вымышленные внешние.
6. Родные головы/лица/основные причёски оставшихся моделей без прямого нового разрешения не менять. Hawke сейчас сохранена как V10, это не новая визуальная приёмка. Hair7 Hawke — отдельная короткая база, не старый гладкий скальп.
7. Ранги — реальные17 вариантов00–16, не переименование одинакового меша. Army — исходный набор V35, не V16. Сохранять рельеф, крепёж, UV и деформации, не зеркалить рисунки.
8. Порядок bodygroups и существующие body-множители оставшихся моделей не менять молча. При новых количествах пересчитать числовые множители/пресеты и явно описать несовместимость сохранений. Удаление Wraith НЕ изменило эти значения для остальных.

## Проверки и честность
- Источники и checksum PASS не равны StudioMDL/GMod. Native compile/game/flex не пройдены. Rank motion остаётся FAILED. Старый лимит32 материалов против фактических48 не подтверждён.
- Нужны одинаковые камеры спереди/сбоку/сзади/сверху, с/без внешних волос,17 рангов на обоих плечах,20 оставшихся вариантов юбок, поворот/наклон головы, руки вперёд/вверх и присед. Повязки проверять отдельно.
- Белые глаза в ранних Blender-изображениях — неполное отображение EyeRefract; поздние Wraith-превью показывали исходную синюю радужку приближённо, без правки файлов лица/глаз. Рендер не объявлять игровым скриншотом.
- Нельзя выдавать черновик за принятую финальную модель. Не спрашивать пользователя снова «продолжать ли», если продолжение уже поручено; вопросы о действительно неизвестном стиле допустимы по необходимости.

## Работа с файлами/историей
- Не запускать старые install/restore/publish/patch скрипты автоматически. Многие ожидают старые4 состояния или конкретный BASE commit, повторное применение меняет форму накопительно либо возвращает исключённого персонажа.
- Тяжёлые промежуточные каталоги /var/tmp могли исчезать между сессиями. Они не источник истины. Используйте развёрнутые текущие файлы, manifests и опубликованные ссылки.
- При hardlink-стейджинге перед изменением файла разрывать ссылку, иначе портится эталон. Делать отдельную копию/ветку и снимать хеши до изменений.
- Не включать ключи, токены, .env, .git/config или закрытую auth-конфигурацию в коммиты/архивы. В историческом коде приватные пути заменены __SET_* / __REDACTED_*; их нельзя использовать как рабочие настройки.
- Пользователь просит публикации на GitHub и полные редактируемые исходники. При порученной публикации сохранять историю, не делать force push, проверять remote HEAD и не трогать чужие ветки. Давать конкретные ссылки и явно указывать незакрытые ограничения.
''')
put(O/'00_START_HERE.md',f'''# Передача проекта будущим агентам — женский FIX05

Здесь отдельно опубликованы **развёрнутые исходники по папкам**, все сохранённые рабочие скрипты/отчёты/логи, исторические контрольные точки и наставление в Markdown.

1. [AGENTS.md](AGENTS.md) — обязательные ограничения и порядок работы.
2. [CURRENT_STATE.md](CURRENT_STATE.md) — текущий состав и проверенный базовый снимок.
3. [KNOWN_ISSUES.md](KNOWN_ISSUES.md) — открытые проблемы, что НЕ принято.
4. [RECOVERY_AND_CHECKS.md](RECOVERY_AND_CHECKS.md) — получение частей, проверки, восстановление.
5. [LINKS.md](LINKS.md) — актуальные и исторические публикации.
6. [WORKBENCH_MAP.md](WORKBENCH_MAP.md) — карта всех наработок.
7. [Полная сохранённая хронология](workbench/notes/WORK_STATE_HEADWEAR_REWORK.md) — детали решений/ошибок/точных хешей; читать как историю, последнее состояние приоритетно.

## Главное
**Актуальный пак: V12,10 персонажей,60 QC, БЕЗ Wraith.** Текущая модельная база в [source_current/](source_current/). История с Wraith и отвергнутыми скальпами сохранена ТОЛЬКО как рабочая история, не входит в активный пак.

Данные source_current в точности соответствуют полному архиву V12 из коммита `{BASE}`. Эта передача не меняет модели, ремни, кобуры, UV, веса или материалы и не является новой игровой/визуальной приёмкой. Полный список частей/коммитов появится в PUBLICATION_CHUNKS.md, итоговая проверка — в PUBLICATION_VERIFICATION.json. До статуса COMPLETE в последнем файле выгрузка могла быть промежуточной.

[Текущий полный ZIP и публикация V12]({REPO}/tree/{BASE}/{PREFIX}/without_wraith_v12). Весь ZIP остаётся удобным готовым снимком; здесь те же исходники доступны отдельно по персонажам, ведомствам и общим материалам.
''')
put(O/'CURRENT_STATE.md',f'''# Текущее состояние

## Авторитетная база
- Опубликованный пак V12: `{BASE}`;10 персонажей /60 самостоятельных QC.
- ZIP: `CIVIL_SERVICE_WOMEN_10_CHARACTERS_6_DEPARTMENTS_FIX05_WITHOUT_WRAITH_V12_FULL_SOURCES_WORKING.zip`.
- SHA256: `429ad59abfcc4458276b7934599dcd2b48731bc50f20ea80b3ea8086c068bdad`; размер1,342,009,754 байта.
- Внутри4605 файлов,4604 записи manifest,0дубликатов. Все файлы проверены локально; архив после загрузки скачан обратно и проверен. Здесь source_current является точной распакованной копией.

## Состав
female_01, female_02, female_03, female_04, female_06, female_07, female_fang, female_hawke, female_rochelle, female_zoey. Ведомства FG/ORPO/Gestapo/Komitet/Army/Party, по10QC на каждое.

Wraith удалена по прямому указанию пользователя из всех6 ведомств, каталогов, пресетов, миграций и списка сборки. Её уникальные исходники/материалы/изображения не входят в source_current. Общие ресурсы оставлены, если нужны другим. При старой установке игры старые .mdl/Lua нужно удалять/отключать отдельно — исходный ZIP не деинсталлятор.

Остальные10 персонажей и их модельные записи/пресеты/числовые body-значения сохранены. Не менялись меши/QC/UV/веса/материалы/текстуры/причёски/уборы/кобуры/повязки оставшихся.60 принятых ремней совпадают с замком SHA. При исключении проверены2441 входной файл и314 достижимых материальных ресурсов, default compile dry run выдаёт60 команд, удалённый ID отклоняется.

## Что действительно проверено
- Структура всех60QC, локальные входы и определения материалов, согласованность каталогов/состояний.
- Математика пресетов/множителей оставшихся моделей, отсутствие новых переименований IDs.
-50 непартийных семейств с17 исходными рангами,10Party blank-only; Army без повязки.
-60 замков ремней, сохранность остальных данных; max48 материальных слотов.

## Что не подтверждено
StudioMDL/GMod/native flex/полная нативная анимация/производительность — NOT_RUN. Rank motion — FAILED, не исправлен фактом удаления Wraith. Остальные посадки/позы/материальные ограничения см. KNOWN_ISSUES.md. Публикация и checksum не означают пользовательскую визуальную приёмку.
''')
put(O/'KNOWN_ISSUES.md','''# Открытые замечания и границы приёмки

- Локальный контакт/пятно на боковине берета female_03 остаётся открытым.
- Кромки внешних волос female_04/Hawke у задней части кепи/берета и другие мелкие посадки требуют точечной проверки. Нельзя закрывать их поднятием всего убора или удалением исходных волос.
- Полная Party/все сочетания/позы всей оставшейся коллекции не закрыты. Частичные картинки одного владельца не доказывают совместимость всех10.
- Погоны в движении FAILED: ранее были существенные пересечения в arms_forward/arms_up на представительных FG/Army рангах00/09/16. Точные старые цифры/логи сохранены в истории и текущем retained rank-motion report. Не маскировать это проверками в rest-позе.
- Звёзды рангов09–12 восстанавливались из подлинного07-шаблона того же проекта; это раскрытое, не получившее новой приёмки решение, не считать автоматически утверждённым.
- Фактический максимум48 материалов превышает старый32-слотовый предел. Совместимость конкретного StudioMDL не установлена. Нативный компилятор и GMod не запускались; не обещать рабочий игровой релиз.
- Исходные игровые eye/hair shader в Blender отображались неполно. Поздний показ оригинальной синей радужки — только упрощённая визуализация EyeRefract по родным текстурам/QC, не правка лица и не точная проверка игрового шейдера.
- Исторические Wraith: V5 egg-shaped smooth caps отклонены; V10 её тяжёлый зачёс/пятно макушки признаны неудачными; V11 короткий crop затем полностью исключён пользователем вместе с персонажем. Не пытаться «довести» её в активном паке без нового запроса.
- Киборги отложены. Мужчины/FIX04 не входят в эту доработку и не должны меняться.

## Как не повторить ошибки
Не путать «есть замкнутый шов/хеши/много полигонов» с хорошим силуэтом и волосами. Показать реальный рендер, оценить каждую голову, стыки и материал. Не считать analytical LBS/BVH/roof-rays полноценной нативной/визуальной приёмкой. Не использовать неподходящие пересчёты по одной общей эллипсоидальной голове для всех.

Ранее отмечались: filename beret с одной причёской; повторяемые/неидемпотентные patch-скрипты; partial refit отчёт, ошибочно заменивший полный; OOM при параллельных тяжёлых рендерах/denoise; приватные temp-каталоги исчезали между сессиями. Исторические журналы сохранены, а не выданы за действующие результаты.
''')
put(O/'RECOVERY_AND_CHECKS.md',f'''# Получение частей, проверки и безопасное восстановление

## Брать исходники по папкам
Эта папка находится в `{DEST}` ветки `{BR}` репозитория `{REPO}`. Используйте sparse checkout/partial clone, а не старые runtime-кэши. Бинарные VTF/PNG/PDF/архивы хранятся через Git LFS; SMD/QC/VTA и код — обычные Git-файлы, кроме действительно слишком больших файлов.

Пример (замените WORK на свою папку):
```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --filter=blob:none --no-checkout --single-branch --branch {BR} {REPO}.git WORK
cd WORK
git sparse-checkout init --cone
git sparse-checkout set {DEST}
git checkout {BR}
git lfs pull --include="{DEST}/source_current/**" --exclude="{DEST}/workbench/history/**"
```
Для одной головы/ведомства выбирайте `source_current/modelsrc/<model>/common` + нужную папку ведомства; зависимости материалов смотрите в QC `$cdmaterials` и VMT, не удаляйте общие ресурсы по названию. Для гарантированно полного набора удобнее весь source_current или проверенный ZIP V12.

## Автономные проверки
Из source_current:
```bash
python verify_sources.py
python compile_all.py
python tools/short_hair_v10/rebuild_texture_masters.py --verify-only
```
Первая команда проверяет4604 записи/размеры/хеши. Вторая только печатает60 команд, не запускает StudioMDL. Третья проверяет сохранившиеся PNG→VTF мастера Hawke (NumPy/Pillow). Для actual compile нужны ваши легальные StudioMDL/game paths и явный --run; успешная компиляция ещё не игровая приёмка.

## Эталоны и откат
Сначала сделать отдельную копию source_current или новую Git-ветку. Зафиксировать SHA и перечень изменений; перед записью разрывать hardlink. После правок повторно проверить все локальные ссылки/состояния и защищённые активы. Не перезаписывать старые опубликованные ZIP/PDF и не менять историю force push.

Авторитетный полный ZIP и SHA находятся в LINKS.md/CURRENT_STATE.md. Старые restore_local_wraith_v11/restore_current_for_short_base/install_dual_headwear и похожие скрипты относятся к другим базовым версиям. Они могут восстановить Wraith/не тот состав/повторно сжать геометрию. Читать как историю, не запускать на текущем паке.

## Секреты и среда
В выгрузке нет ключей, токенов, .env или auth-каталогов. Исторические auth-path ссылки заменены __SET_* / __REDACTED_*. Если действительно нужна новая публикация/восстановление из закрытого ресурса, используйте собственную разрешённую конфигурацию. Не копируйте секреты в коммиты/логи. Скрипты workbench сохраняют исходные /var/tmp и соседние пути; это не сертифицированная переносимая one-click сборка. Поддерживающие generic Python-модули сохранены рядом, но пути/версии всё равно проверять вручную.
''')
links=[('Текущий пак без Wraith — V12',BASE,'without_wraith_v12'),('V11 — Wraith позже исключена, история','027415a1fb2cdf765831f13e3f505f2519c48504','rework_wraith_short_crop_v11'),('V10 — Hawke сохранена, Wraith отвергнута','0c44005207d101de1de6a559f5b7bbd6c4be337c','rework_short_hair_v10'),('V8c — исторические уборы/отклонённые smooth caps','9db453fe8fd081ba97299338f5aee3564ca919cd','rework_dual_headwear_scalps_v8c')]
put(O/'LINKS.md','# Ссылки и контрольные точки\n\n'+'\n'.join(f'- [{label}]({REPO}/tree/{commit}/{PREFIX}/{sub}) — `{commit}`.' for label,commit,sub in links)+f'''\n\n- [Ранний FIX05, до раздельных уборов]({REPO}/tree/88e526936eefaeaa80762a15493addb528401e80/{PREFIX}) — история, не текущие головы.
- [Известный исходный commit FIX04]({REPO}/tree/49d74926ece19bb19d1035e87cc4d646aa17538c) — не модифицировать.
- [Известный commit спецификации]({REPO}/tree/52f6995f060fe23907c302bf9a1b67b4ceeaef0e) — исторический контекст; новое указание удалить Wraith приоритетно для состава.

## Текущие локальные доказательства в этой передаче
- [Текущий состав](source_current/CURRENT_ROSTER.csv), [MODELS](source_current/MODELS.json), [индекс60QC](source_current/INDEX.md).
- [Текущий статус](source_current/NATIVE_ACCEPTANCE.json), [текущая QA](source_current/qa_reports/without_removed_character_v12/), [60 ремней](source_current/qa_reports/without_removed_character_v12/USER_ACCEPTED_BELTS_RETAINED.json).
- [Manifest исходников](source_current/FILES_SHA256.json), [правила удаления старой установки](source_current/REMOVAL_MIGRATION.md).
- [История рабочих заметок](workbench/notes/WORK_STATE_HEADWEAR_REWORK.md), [отчёты](workbench/reports/), [журналы](workbench/logs/), [чекпойнты](workbench/history/checkpoints/).

Все старые ссылки/квитанции внутри workbench относятся к своему моменту. Текущая модельная база — V12 без Wraith. Публикации подтверждают наличие файлов/хеши, а не визуальную/игровую приёмку.
''')
put(O/'WORKBENCH_MAP.md','''# Карта наработок

| Папка | Что внутри | Как использовать |
|---|---|---|
| source_current/modelsrc/<model>/common | текущие общие меши/анимации конкретного оставшегося персонажа | рабочая модельная база |
| source_current/modelsrc/<model>/{fg,orpo,gestapo,komitet,army,party} | отдельные QC, одежда, реальные ранги, базовые/внешне-волосные уборы | брать вместе с common и материальными зависимостями |
| source_current/addon/materials | текущие VMT/VTF, общие и модельные ресурсы | Git LFS для бинарных файлов; не вырезать общие по догадке |
| source_current/texture_sources и textures | имеющиеся редактируемые PNG-мастера и исходные текстурные входы | не все старые VTF имели PNG-мастера; можно декодировать helper-скриптом |
| workbench/code | все сохранённые рабочие Python-скрипты | исторические, частично sanitised; не запускать слепо |
| workbench/reports/current_v12 | записи удаления/публикации актуального набора | вместе с CURRENT_STATE, не вместо manifest |
| workbench/reports/historical | QA/fit/pose/build/upload-данные старых стадий | статусы действуют только для своей версии |
| workbench/notes | все сохранённые Markdown/TXT заметки | полная хронология; старые команды/числа могут быть устаревшими |
| workbench/logs | отдельные текущие и исторические журналы | приватная конфигурация/подписанные query redacted |
| workbench/history/reviews | прежние JPG/PDF, включая отвергнутые варианты | НЕ текущий состав, не приёмка |
| workbench/history/checkpoints/archives | сохранённые небольшие контрольные архивы | приватные строки внутри при необходимости sanitised; оригинальный/публичный SHA в inventory |
| workbench/history/checkpoints/unpacked | те же исторические редактируемые входы по папкам | могут содержать Wraith — не возвращать в активный пак |
| workbench/uniform_fix02,uniform_v04_modular,approval_v06 | нужные generic helpers из соседних папок | справочные зависимости, не изменение мужчин/других паков |

История сохранена отдельно сознательно: пользователь попросил все наработки, но одновременно исключил Wraith из активного пака. Эти требования не противоречат друг другу. source_current содержит только оставшихся10 персонажей, история не участвует в текущем compile_all.

Скрипты лежат плоско в code для сохранения имён и перекрёстных импортов. Тематический индекс — code/README.md. Полный машинный список с SHA, происхождением и redaction-флагами — EXPORT_INVENTORY.jsonl. Итоговые части/коммиты — PUBLICATION_CHUNKS.md. Отчёт sanitisation — SANITIZATION_REPORT.json.
''')
# Per-folder indexes with clickable script links.
codefiles=sorted(p.name for p in (O/'workbench/code').glob('*.py'));groups=collections.defaultdict(list)
for name in codefiles:
 topic='generation_and_fitting'
 if any(x in name for x in ['publish','restore_current','restore_local','restore_published','reconstruct','package_','persist_','install_','remove_wraith']):topic='recovery_packaging_publication_DANGER_READ_FIRST'
 elif name.startswith(('render','compose')):topic='rendering_and_review'
 elif name.startswith(('audit','check','verify','preflight','analyze')):topic='audits_and_validation'
 groups[topic].append(name)
put(O/'workbench/code/README.md','# Индекс сохранённых скриптов\n\nИсторический код. Текущие переносимые инструменты находятся в source_current. Сначала прочитать root AGENTS.md; приватные ссылки конфигурации заменены заглушками.\n\n'+'\n'.join('## '+k+'\n'+'\n'.join(f'- [{n}]({n})' for n in v)+'\n' for k,v in sorted(groups.items())))
for folder,title in [('workbench/reports','Отчёты по своим версиям, не глобальная приёмка'),('workbench/logs','Журналы: исторические и текущие'),('workbench/notes','Рабочие заметки и полная хронология'),('workbench/history','ИСТОРИЯ — не активная сборка')]:put(O/folder/'README.md','# '+title+'\n\nСмотрите корневые AGENTS.md/CURRENT_STATE.md. Wraith исключена из source_current; исторические материалы не являются разрешением вернуть её. Все секреты/auth-конфигурация исключены или redacted.\n')
put(O/'README.md',(O/'00_START_HERE.md').read_text())
# Persist every exported artifact, including checkpoint expansions, without self-referential hashes.
known={r['path'] for r in records}
for p in sorted(O.rglob('*')):
 if p.is_file() and p.relative_to(O).as_posix() not in known:records.append({'path':p.relative_to(O).as_posix(),'origin':'authored_agent_handoff_documentation','export_sha256':sha(p),'bytes':p.stat().st_size,'private_configuration_redacted':False,'active_source':False})
with (O/'EXPORT_INVENTORY.jsonl').open('w') as f:
 for row in records:f.write(json.dumps(row,ensure_ascii=False)+'\n')
sanit={'status':'PROJECT_EXPORT_SANITIZED','private_key_files_or_auth_directories_included':False,'redacted_file_paths':sanitized,'excluded_unsafe_paths':excluded,'archives':archive_records,'note':'Raw saved project artifacts only; no hidden conversation/system prompts, auth files or environment dumps exported. Historical redacted file hashes can differ from original historical receipts; export inventory records both.'};(O/'SANITIZATION_REPORT.json').write_text(json.dumps(sanit,ensure_ascii=False,indent=2))
# Recheck authoritative current source after export; unchanged all4604 bytes.
for row in manifest['files']:assert sha(O/'source_current'/row['file'])==row['sha256'],row['file']
assert sha(O/'source_current/FILES_SHA256.json')==sha(SRC/'FILES_SHA256.json')
summary={'status':'PREPARED_NOT_YET_PUBLISHED','current_source_files':len(manifest['files'])+1,'current_characters':10,'current_QC':60,'saved_project_files':len(files),'historical_archives_expanded':len(archive_records),'exported_files':sum(p.is_file() for p in O.rglob('*')),'redacted_artifacts':len(sanitized),'excluded_unsafe_paths':len(excluded),'current_source_sha_preserved':True,'stage_path':str(O)};(P/'HANDOFF_PREPARATION_RECEIPT.json').write_text(json.dumps(summary,indent=2));print('AGENT_HANDOFF_PREPARED',json.dumps(summary),flush=True)
