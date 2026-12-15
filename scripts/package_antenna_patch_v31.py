"""Package only verified antenna changes; rejected cuff candidates excluded."""
from pathlib import Path
import json,hashlib,os,shutil,zipfile,subprocess,sys
R=Path('/home/user');Q=R/'reports/v31';D=R/'compile/v31_patch1';S=R/'compile/v30_rc1'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
test=json.loads((Q/'antenna_final_tests.json').read_text());assert test['pass'];rec=json.loads((Q/'antenna_candidate.json').read_text());assert not D.exists(),'One-shot finalizer: use a new version, never overwrite';D.mkdir(parents=True)
rel=Path(rec['file']);src=R/'staging/v31_antenna'/rel;dst=D/'replacement'/rel;dst.parent.mkdir(parents=True);os.link(src,dst);assert sha(src)==rec['candidate_sha256']
manifest={'patch':'v31_patch1_antenna','base_version':'v30_rc1','base_commit':'ca3f586b84a28765930fe17b5ef5ae01bf3f7a83','base_archive_sha256':'18430ed6b822b8f2661f3dbd18b486520093ad6ae751972f1d198343f8589f88','scope':'Parade-equipped helmet in the single unified cyborg QC only. Boots/pads/accessories/textures not changed. Existing V30 runtime namespace retained.','replacements':[{'path':str(rel),'base_sha256':rec['base_sha256'],'sha256':sha(src),'bytes':src.stat().st_size}],'source_validation':True,'compiled':False,'game_accepted':False};(D/'PATCH_MANIFEST.json').write_text(json.dumps(manifest,indent=2));shutil.copyfile(R/'scripts/apply_antenna_patch_v31.py',D/'apply_patch.py')
(D/'qa').mkdir();
for name in ['antenna_candidate.json','antenna_final_tests.json','cuff_serialized_and_motion_tests.json','REQUIREMENTS_AND_RESEARCH.md','authorized_old_preview_cleanup.json']:
 shutil.copyfile(Q/name,D/'qa'/name)
for name in ['antenna_before.png','antenna_final.png']:
 os.link(R/'design/v31/qa'/name,D/'qa'/name)
(D/'references').mkdir()
for name in ['20261215123049_1.jpg','20261215123511_1.jpg']:os.link(R/'uploads'/name,D/'references'/name)
readme='''# V31 patch 1 — антенна парадного шлема киборга (поверх V30 RC1)

**Это небольшой патч исходников для компиляции, не полный V31 и не готовая модель.** Базовый архив V30 и история сохранены. В пакет входит ровно одна замена SMD; пространство имён, объединённая QC, материалы и бодигруппы V30 остаются прежними.

## Что изменено
- Крепление передатчика выровнено по нормали настоящей поверхности шлема. Добавлена замкнутая опора, подогнанная по 81 точке, с небольшим заглублением в оболочку, без щели между плоским корпусом и кривым шлемом.
- Ось разъёма развёрнута к боковой проводке; кабель проложен заново к шине без прежнего обратного захода. Узел целиком привязан к кости головы, не тянется к торсу.
- Антенна удлинена на 5,5 см относительно преобразованного крепления; её корень остаётся в корпусе. Открытые торцы антенны закрыты.
- Неизменяемые детали шлема, UV, материалы, существующие веса, скелет и все остальные исходники сохранены. Новая геометрия использует прежний непрозрачный материал, без обхода через nocull/alpha.

## Как применить
1. Сначала распакуйте опубликованный **V30 RC1** в отдельную рабочую папку. Оригинальный ZIP не изменяйте.
2. Распакуйте этот патч отдельно. В папке патча выполните:

   `python apply_patch.py "ПУТЬ/К/РАСПАКОВАННОМУ/V30"`

   Это только проверка SHA256, без записи. Для установки:

   `python apply_patch.py "ПУТЬ/К/РАСПАКОВАННОМУ/V30" --apply`

   Инсталлятор проверяет исходный SHA256, сохраняет прежний SMD в `_patch_backups/v31_patch1/`, заменяет файл атомарно и пишет `PATCH_V31_RECEIPT.json`. Повторное применение безопасно. При чужой/уже изменённой геометрии запись запрещена.
3. Запустите в папке V30 `python validate_inputs.py`, затем пересоберите **modelsrc/cyborgs/core/unified/model.qc** вашим Source-компилятором. Модель остаётся `groennerland/v30_rc1/cyborgs/core/unified.mdl`.
4. В игре выбирайте парадный экипированный шлем (helmet 0). Патч не изменяет полевые шлемы.

Старый `manifest.json` намеренно описывает оригинальный V30: после установки его проверка с `--hashes` ожидаемо покажет одну замену. Для неё используйте `PATCH_MANIFEST.json` и установленную квитанцию; исходную манифестацию не подменяем.

## Что действительно проверено
Независимый импорт финального SMD через Blender Source Tools; ошибка координат 0. Скелет/UV/веса проверены по сериализованным данным. Новые опора, кабель и закрытая антенна проверены на замкнутость, площадь, согласование нормалей/обхода и положительный объём. Самопересечения всех деталей и полный объём движения здесь не сертифицированы. Превью `qa/antenna_final.png` построено по реальному SMD и базовым цветам VTF, но не эмулирует Source Phong.

**studiomdl и игра не запускались.** Это локальная геометрическая проверка, а не игровая приёмка. Результат проверки полного наложенного дерева записан в `qa/OVERLAY_VALIDATION.json`.

## Отклонённая правка сапог и остальные задачи
Первый кандидат сужения 72 служебных вариантов (6 уникальных файлов) НЕ включён: статическая целостность прошла, но контактные тесты дали **0/222 PASS**, на превью есть пересечения. Не выдаём этот кандидат за исправление. Требуется более частый контур кромки и соответствующие брюкам веса, затем новая проверка.

Колени/локти, погоны в движении (132 PASS / 498 FAIL в V30), полевая плита/задняя ручка, ORPO береты/строгие кепи, очки всех трёх лиц, возрастные скины male04 с обязательным предварительным рендером, визоры, камуфляжи и полноценные материалы/normal/UV/bake остаются открытыми. Планки наград приняты пользователем. Подробные требования и английские источники: `qa/REQUIREMENTS_AND_RESEARCH.md`.
'''
(D/'README.md').write_text(readme)
# Full dependency validation in an isolated hardlinked overlay. Published base is untouched.
T=R/'.cache/v31_patch1_validation';assert not T.exists();T.mkdir()
for name in ['index.json','validate_inputs.py']:os.link(S/name,T/name)
os.symlink(S/'addon',T/'addon',target_is_directory=True);shutil.copytree(S/'modelsrc',T/'modelsrc',copy_function=os.link)
subprocess.run([sys.executable,str(D/'apply_patch.py'),str(T)],check=True);subprocess.run([sys.executable,str(D/'apply_patch.py'),str(T),'--apply'],check=True);subprocess.run([sys.executable,str(D/'apply_patch.py'),str(T),'--apply'],check=True)
subprocess.run([sys.executable,str(T/'validate_inputs.py'),'--report',str(D/'qa/OVERLAY_VALIDATION.json')],check=True);v=json.loads((D/'qa/OVERLAY_VALIDATION.json').read_text());assert len(v['sets'])==16 and not v['errors'];assert sha(S/rel)==rec['base_sha256'];shutil.copyfile(T/'PATCH_V31_RECEIPT.json',D/'qa/TEST_INSTALL_RECEIPT.json')
# Manifest of delivered files, then archive stream verification.
files=[p for p in sorted(D.rglob('*')) if p.is_file()];(D/'FILES_SHA256.json').write_text(json.dumps([{'path':str(p.relative_to(D)),'sha256':sha(p),'bytes':p.stat().st_size} for p in files],indent=2));archive=D/'antenna_patch_v31_1.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(D.rglob('*')):
  if p.is_file() and p!=archive:z.write(p,str(p.relative_to(D)))
with zipfile.ZipFile(archive) as z:
 assert not z.testzip()
 for r in json.loads(z.read('FILES_SHA256.json')):assert hashlib.sha256(z.read(r['path'])).hexdigest()==r['sha256']
receipt={'archive':str(archive.relative_to(R)),'sha256':sha(archive),'bytes':archive.stat().st_size,'members':len(z.namelist()),'overlay_sets_passed':16,'antenna_tests_pass':True,'boots_excluded':True,'compiled':False};(Q/'PATCH_ARCHIVE_VERIFICATION.json').write_text(json.dumps(receipt,indent=2));(D/'SHA256SUMS.txt').write_text(receipt['sha256']+'  '+archive.name+'\n');print('V31_PATCH_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
