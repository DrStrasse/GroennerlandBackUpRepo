"""Package the current 10-character/60-QC standalone source distribution.
Wraith and her unique resources are excluded; previous complete versions remain history.
"""
from pathlib import Path
import sys,json,hashlib,zipfile,csv,io,subprocess
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';B=R/'published_V11';O=R/'publication_without_wraith_v12';O.mkdir(exist_ok=True);BASE='027415a1fb2cdf765831f13e3f505f2519c48504';REV='FIX05_TEN_CHARACTERS_WITHOUT_WRAITH_V12_WORKING';NAME='CIVIL_SERVICE_WOMEN_10_CHARACTERS_6_DEPARTMENTS_FIX05_WITHOUT_WRAITH_V12_FULL_SOURCES_WORKING.zip'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def js(p,d):put(p,json.dumps(d,ensure_ascii=False,indent=2))
removal=json.loads((P/'WITHOUT_WRAITH_V12_REMOVAL.json').read_text());assert removal['character_QC_count']==60;subprocess.run([sys.executable,str(P/'audit_without_wraith_pack.py')],check=True);check=json.loads((P/'WITHOUT_WRAITH_V12_STRUCTURE.json').read_text());mods=json.loads((K/'MODELS.json').read_text());qa=K/'qa_reports/without_removed_character_v12';qa.mkdir(parents=True,exist_ok=True);js(qa/'CURRENT60_STRUCTURE.json',check)
subprocess.run([sys.executable,str(K/'tools/short_hair_v10/rebuild_texture_masters.py'),'--verify-only'],check=True)
# The roster is an explicit current artifact, not a recycled mixed-character review.
roster=[{'model':ident,'departments':','.join(sorted(m['department'] for m in mods if m['model']==ident)),'QC_count':sum(m['model']==ident for m in mods)} for ident in removal['retained_characters']];buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=['model','departments','QC_count'],lineterminator='\n');writer.writeheader();writer.writerows(roster);put(K/'CURRENT_ROSTER.csv',buf.getvalue());put(K/'review/CURRENT_ROSTER.csv',buf.getvalue());put(O/'CURRENT_ROSTER.csv',buf.getvalue())
put(K/'review/README.md','# Current10-character distribution\nCURRENT_ROSTER.csv is authoritative:10 retained characters, six departments each,60 QC. Mixed historical reviews containing the excluded character are NOT included. history_retained_individuals contains only previously generated per-character images with retained-character file names. These are historical seating evidence, not a new all-owner visual or game acceptance. All older full reviews remain in prior GitHub publications.\n')
status={'artifact_type':'FULL_STANDALONE_EDITABLE_SOURCE_WORKING_SNAPSHOT','revision':REV,'previous_publication':BASE,'character_count':10,'character_QC_count':60,'excluded_character':'female_wraith','excluded_from_all_six_departments':True,'active_catalog_or_preset_entries_for_excluded_owner':0,'source_art_or_runtime_asset_paths_for_excluded_owner':0,'retained_character_assets_and_body_values_changed':False,'remaining_accepted_belts':60,'final_visual_acceptance':False,'rank_motion_status':'FAILED_UNCHANGED_FOR_RETAINED_MODELS','StudioMDL':'NOT_RUN','GMod':'NOT_RUN','native_flex':'NOT_RUN','max_material_slots':check['max_material_slots'],'old_32_material_limit_compatibility':'UNVERIFIED','compile_commands_dry_run':60,'current_roster':'CURRENT_ROSTER.csv','current_QA':'qa_reports/without_removed_character_v12','publication_status':'See external GITHUB_PUBLICATION_WITHOUT_WRAITH_V12.json beside ZIP. Publication does not equal final visual/game acceptance.'};js(K/'NATIVE_ACCEPTANCE.json',status);js(qa/'CURRENT_SNAPSHOT_STATUS.json',status)
readme='''# Женские модели FIX05 —10 персонажей,60 QC, без Wraith (V12)

**Полные рабочие исходники. Не патч и не скомпилированный аддон.**

По прямому указанию пользователя **Wraith полностью исключена из актуального пака во всех6 ведомствах**. Её QC/меши/анимации, уникальные материалы и текстуры, PNG-мастера, специальные генераторы и записи каталогов/пресетов/списков сборки удалены. Новая упаковка не содержит старых смешанных обзоров с её изображениями. Предыдущие архивы остаются только в истории GitHub и не являются текущим составом.

## Актуальный состав
10 персонажей ×6 ведомств = **60 самостоятельных QC**: FG, ORPO, Gestapo, Komitet, Army, Party.

- female_01
- female_02
- female_03
- female_04
- female_06
- female_07
- female_fang
- female_hawke
- female_rochelle
- female_zoey

Полный список — `CURRENT_ROSTER.csv`, подробные пути — `INDEX.md`, конфигурация — `MODELS.json`. Предыдущие архивы не требуются для получения всех входных SMD/QC/VTA/VMT/VTF текущих60 моделей.

## Что сохранено
- **Геометрия, UV, веса, материалы, текстуры, QC и все варианты оставшихся10 персонажей не изменялись.** Hawke, её короткая база V10, основные причёски и отдельные копии уборов под внешние волосы сохранены.
-60 оставшихся принятых ремней совпадают по SHA256. Кобуры, воротники, Ribbons, ноги/брюки/юбки, повязки и Army no-band не менялись.
- Идентификаторы персонажей не перенумерованы. Группы, состояния, body-множители и числовые значения пресетов оставшихся моделей **не изменены** относительно V11. Ранее известная несовместимость старых FIX04/ранних FIX05 числовых сохранений остаётся.
- Общие материалы оставлены, если они нужны другим персонажам. Перед удалением проверены зависимости всех60 QC, включая VMT/VTF. Неиспользуемые ресурсы, принадлежавшие только исключённой модели, удалены.

## Сборка и старые установки
`python compile_all.py` выдаёт только **60 команд** и не запускает компилятор. Удалённый ID больше не принимается в --model. Общие дополнительные кобуры при --with-holsters не считаются персонажами.

Если старый скомпилированный аддон уже установлен в игре, отключите/удалите его отдельно: новый исходный ZIP не чистит старые игровые .mdl/Lua/spawnmenu с вашего компьютера. Удалённые игровые сохранения/ссылки на Wraith нужно заменить; сохранения остальных моделей не получили новых body-изменений. См. `REMOVAL_MIGRATION.md`.

## Проверки / оставшиеся ограничения
- Все60 QC, локальные SMD/VTA и определения материалов разрешаются; каталоги/состояния согласованы.50 непартийных семейств имеют17 рангов;10 Party-моделей остаются blank-only. Army без повязки.
- Все сохранённые входные меши/общие материалы и60 ремней проверены по SHA256, составлены отдельные проверки исключения из каталогов и default compile dry run.
- Это не новая визуальная приёмка остальных персонажей. Сохраняются прежние проблемы посадок03/04/Hawke, незакрытые Party/все сочетания поз, погоны в движении **FAILED**, раскрытое восстановление звёзд09–12 из ранга07 без новой приёмки.
- **StudioMDL/GMod/native flex: NOT RUN.** Совместимость целевого компилятора со старым лимитом32 материалов не подтверждена. Фактический максимум материальных слотов указан в `NATIVE_ACCEPTANCE.json`.

## Где что находится
- `modelsrc/`, `addon/materials/`: полный текущий набор10 персонажей /60 QC.
- `MODELS.json`, `BODYGROUPS_ALL.csv`, `FIX05_PRESETS.json`, миграции и совместимость: только текущие60 записей моделей.
- `texture_sources/`: сохранённые PNG-мастера оставшихся моделей; отдельный экспортёр Hawke в `tools/short_hair_v10/`.
- `qa_reports/without_removed_character_v12/`: текущая структура, исключение персонажа,60 замков ремней и сохранённая история ошибок погон для остальных моделей.
- `review/history_retained_individuals/`: только исторические индивидуальные просмотры оставшихся персонажей, не новая приёмка. Смешанные старые PDF/генераторы не входят в текущий состав, доступны в истории прежних публикаций.
- `tools/smd_io_v26.py` — общий I/O; `tools/fix05/` — оставшиеся исторические вспомогательные скрипты, не определение состава. Для сборочного списка используйте root compile_all.py и MODELS.json.

Проверка целостности без сети: `python verify_sources.py` (Python3.11+). Она не запускает StudioMDL или игру.
''';put(K/'README.md',readme)
put(K/'KNOWN_LIMITATIONS.md','''# Текущие ограничения FIX05 / V12

Текущий набор:10 персонажей,60 QC. Wraith удалена из всех ведомств, текущих каталогов/пресетов/сборочного списка и уникальных исходных ресурсов. Старые версии с ней сохранены в GitHub только как история, не текущий пакет.

Меши и материалы оставшихся моделей,60 принятых ремней, кобуры/повязки/воротники/Ribbons не изменялись. Удаление персонажа не меняет body-множители остальных. Старые игровые установки нужно очищать отдельно; исходный ZIP не деинсталлирует старые .mdl/Lua.

Публикация не закрывает прежние проблемы посадок03/04/Hawke, Party/всех комбинаций поз и rank-motion FAILED. Восстановление звёзд09–12 из ранга07 остаётся раскрытым/не утверждённым новой приёмкой. StudioMDL/GMod/native flex NOT_RUN; совместимость старого32-материального лимита не установлена. Проверка структуры/хешей не является игровым тестом.
''');put(K/'COMPILE_DRY_RUN.txt',(R/'without_wraith_v12_compile_commands.txt').read_text());js(K/'PACKAGE_PREFLIGHT.json',check);js(qa/'PACKAGE_PREFLIGHT.json',check)
inside={'archive':NAME,'revision':REV,'kind':'FULL_STANDALONE_EDITABLE_SOURCES_TEN_CHARACTERS_SIX_DEPARTMENTS','character_count':10,'QC_count':60,'previous_publication':BASE,'external_hash_receipt':'DELIVERY_RECEIPT_WITHOUT_WRAITH_V12.json beside ZIP','external_publication_receipt':'GITHUB_PUBLICATION_WITHOUT_WRAITH_V12.json beside ZIP','native_and_visual_acceptance':False};js(K/'DELIVERY_RECEIPT.json',inside)
# Recheck every retained input, then build the authoritative complete-file manifest.
source_reference=json.loads((R/'without_wraith_v12_unchanged_reference.json').read_text());old_sha={r['file']:r['sha256'] for r in json.loads((B/'FILES_SHA256.json').read_text())['files']}
for rel in source_reference['inputs']+source_reference['material_assets']:assert sha(K/rel)==old_sha[rel],rel
rows=[]
for p in sorted(K.rglob('*')):
 if not p.is_file() or p==K/'FILES_SHA256.json':continue
 rel=p.relative_to(K);assert not any(s in ['.git','.ssh','.gr-github-auth','.env','node_modules'] for s in rel.parts);assert p.suffix.lower() not in ['.pem','.key']
 if p.suffix.lower() in ['.py','.md','.txt','.json','.csv']:
  data=p.read_bytes();assert not any(s in data for s in [b'-----BEGIN OPENSSH PRIVATE KEY-----',b'-----BEGIN RSA PRIVATE KEY-----',b'github_pat_',b'__REDACTED_AUTH_DIRECTORY__/']),str(rel)
 rows.append({'file':rel.as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
js(K/'FILES_SHA256.json',{'revision':REV,'files':rows});subprocess.run([sys.executable,str(K/'verify_sources.py')],check=True);print('TEN_CHARACTER_FULL_SOURCE_READY',len(rows),'manifest files',flush=True)
a=O/NAME;tmp=a.with_suffix('.partial');assert not a.exists();members=sorted(p for p in K.rglob('*') if p.is_file())
with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
 for p in members:z.write(p,p.relative_to(K).as_posix())
print('WITHOUT_WRAITH_ZIP_WRITTEN_VERIFYING_EVERY_MEMBER',len(members),flush=True)
with zipfile.ZipFile(tmp) as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(members)
 for row in rows:
  h=hashlib.sha256();n=0
  with z.open(row['file']) as f:
   while chunk:=f.read(1048576):h.update(chunk);n+=len(chunk)
  assert h.hexdigest()==row['sha256'] and n==row['bytes'],row['file']
 assert z.read('FILES_SHA256.json')==(K/'FILES_SHA256.json').read_bytes()
tmp.rename(a);receipt={'archive':NAME,'transient_archive_path':str(a),'bytes':a.stat().st_size,'sha256':sha(a),'members':len(members),'manifest_files':len(rows),'duplicate_members':0,'all_source_member_hashes_verified':True,'complete_standalone_editable_sources':True,'character_count':10,'character_QC_count':60,'removed_character':'female_wraith','removed_from_all_departments':True,'active_removed_owner_catalog_entries':0,'removed_owner_source_art_files':0,'remaining_character_source_assets_unchanged':True,'remaining_accepted_belts_60_sha256_verified':True,'remaining_body_multipliers_and_presets_unchanged':True,'default_compile_dry_run_commands':60,'source_preflight_pass':True,'max_material_slots':check['max_material_slots'],'native_acceptance':False,'user_visual_acceptance':False,'rank_motion_status':'FAILED_UNCHANGED_FOR_RETAINED_MODELS','artifact_label':'WORKING_FULL_SOURCE_SNAPSHOT_NOT_FINAL','source_parent_commit':BASE};js(P/'DELIVERY_RECEIPT_WITHOUT_WRAITH_V12.json',receipt);js(O/'DELIVERY_RECEIPT_WITHOUT_WRAITH_V12.json',receipt)
for name in ['README.md','KNOWN_LIMITATIONS.md','NATIVE_ACCEPTANCE.json','FILES_SHA256.json','PACKAGE_PREFLIGHT.json','verify_sources.py','REMOVAL_MIGRATION.md','INDEX.md']:put(O/name,(K/name).read_bytes())
print('WITHOUT_WRAITH_FULL_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
