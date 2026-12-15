"""One-shot cumulative patch packager. Never edits V30/V31 releases.
Content-addressed payloads avoid archiving 12 copies of identical lowerbody SMDs.
"""
from pathlib import Path
import os,json,hashlib,shutil,zipfile,subprocess,sys
R=Path('/home/user');S=R/'compile/v30_rc1';Q=R/'reports/v32';D=R/'compile/v32_patch1';C=R/'staging/v32_cuffs_weightfit'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
tests=json.loads((Q/'WF_CUFF_TESTS.json').read_text());assert tests['all_pass'] and tests['motion_cases']==258 and tests['passed_motion_cases']==258;records=json.loads((Q/'cuff_weightfit.json').read_text());assert len(records['results'])==72;assert not D.exists(),'One-shot finalizer, do not overwrite';D.mkdir(parents=True);(D/'payload').mkdir();replacements=[]
for row in records['results']:
 src=C/row['file'];assert sha(src)==row['sha256'];dst=D/'payload'/(row['sha256']+'.smd')
 if not dst.exists():os.link(src,dst)
 replacements.append({'path':row['file'],'payload':str(dst.relative_to(D)),'sha256':row['sha256'],'base_sha256':row['base_sha256'],'bytes':src.stat().st_size})
a=json.loads((R/'reports/v31/antenna_candidate.json').read_text());src=R/'staging/v31_antenna'/a['file'];assert sha(src)==a['candidate_sha256'];dst=D/'payload'/(a['candidate_sha256']+'.smd');os.link(src,dst);replacements.append({'path':a['file'],'payload':str(dst.relative_to(D)),'sha256':a['candidate_sha256'],'base_sha256':a['base_sha256'],'bytes':src.stat().st_size})
manifest={'patch':'v32_patch1_cuffs_cumulative','base_version':'v30_rc1','base_archive_sha256':'18430ed6b822b8f2661f3dbd18b486520093ad6ae751972f1d198343f8589f88','includes_v31_antenna_patch':True,'replacements':replacements,'unique_payloads':7,'human_service_variants':72,'human_service_qcs':12,'field_footwear_changed':False,'runtime_namespace_unchanged':True,'compiled':False,'game_accepted':False};(D/'PATCH_MANIFEST.json').write_text(json.dumps(manifest,indent=2));shutil.copyfile(R/'scripts/apply_cuffs_patch_v32.py',D/'apply_patch.py');(D/'qa').mkdir()
for name in ['WF_CUFF_TESTS.json','WF_VARIANT_COVERAGE.json','WEIGHT_FIT_METRICS.json','cuff_weightfit.json','cuff_rebuild.json']:
 shutil.copyfile(Q/name,D/'qa'/name)
for name in ['antenna_final_tests.json','REQUIREMENTS_AND_RESEARCH.md']:
 shutil.copyfile(R/'reports/v31'/name,D/'qa'/name)
for foot in ['jackboots','combatboots']:
 os.link(R/'design/v32/weightfit_qa'/(foot+'_rebuilt.png'),D/'qa'/(foot+'_final.png'));os.link(R/'design/v31/qa'/(foot+'_before.png'),D/'qa'/(foot+'_before.png'))
(D/'README.md').write_text('''# V32 patch 1 — кромки сапог и веса (накопительный поверх V30)

**Исходники для локальной компиляции, не готовый игровой релиз.** Патч содержит 72 служебных низа и ранее опубликованный парадный шлем V31: 73 пути, 7 уникальных SMD. База V30, пространство имён, объединённые модели и история не изменены.

## Изменения
- Перестроено голенище **выше z=11** у высоких и шнурованных сапог. Кромка следует реальным сечениям брюк: вместо 16 исходных сегментов использован контур из 128 точек. Сделан заворот кромки внутрь, без прежних двух отдельных выступающих трубок обода.
- Верхние веса подобраны к точкам деформируемой ткани по 37 авторским позам, максимум 3 влияния на вершину. Дополнительно проверены 6 независимых комбинаций движений, не участвовавших в подборе.
- Все исходные треугольники ткани/лампасов и нижней обуви до z=11 сохранены дословно. Сохранены шнуровка, подошвы, положение стоп, UV/материалы сохранённых деталей и точный SEC #001278; новая кожа использует прежний материал.
- Охват: male04/male07/male09 × army/FG/ORPO/SEC × высокие/шнурованные сапоги × обычные/офицерские/генеральские лампасы = **72 состояния в 12 служебных QC**. Офис и парад по-прежнему объединены.
- Включён прежний V31-патч антенны (+5,5 см, подогнанная опора и разъём к проводке). Отдельно устанавливать V31 не нужно; если он уже стоит, установщик распознаёт его.

## Проверки и ограничения
**258/258** локальных тестов контакта кромки прошли прежний допуск -0,06…+0,24 Source unit. В новом варианте фактический измеренный минимум **положительный +0,00410**, максимум **+0,21025** (около 5,34 мм). В стойке максимум около 3,10 мм. Среди проверенных вершин, середин рёбер и центров граней пересечений кромки с тканью не обнаружено. Более строгая цель -0,015…+0,18 выполнена в **244/258** случаях: 14 предельных поз требуют дальнейшей доводки зазора. Это не идеальная посадка и не игровая приёмка.

6 уникальных SMD независимо импортированы через Blender Source Tools; максимальная ошибка координат 0. Для всех 72 путей проверено тождество SHA256 тестированным данным. Плохие веса/нормали, нулевые площади и несогласование новых нормалей с обходом не обнаружены. Полное дерево после установки проверено на зависимости: 16/16 наборов PASS. Установщик проверен в dry-run, apply и повторном apply.

Проверялась верхняя контактная зона, НЕ сплошная коллизия всей одежды, сапог, лодыжек и тела. Авторские тестовые движения НЕ являются извлечёнными игровыми анимациями. Blender-превью показывает реальные SMD и базовые цвета VTF, но не Source Phong. Материалы, износ, normal bake и игровые LOD этой правкой не реализованы.

Геометрия стала плотнее: +4192 треугольника на состояние шнурованных сапог, +7776 на состояние высоких. Это диагностическая геометрия без готовых LOD; пригодность итогового бюджета QC должен подтвердить настоящий компилятор. **studiomdl и игра здесь не запускались.**

## Установка
1. Распакуйте оригинальный V30 RC1 в рабочую папку; ZIP базы не меняйте. Затем распакуйте этот патч отдельно.
2. Проверка без записи из папки патча:

   `python apply_patch.py "ПУТЬ/К/V30"`

3. Установка:

   `python apply_patch.py "ПУТЬ/К/V30" --apply`

   Сначала проверяются SHA256 ВСЕХ входов, затем сохраняются оригиналы в `_patch_backups/v32_patch1/`, файлы заменяются атомарно. Повторное применение допустимо. При неизвестной уже правленой геометрии установка запрещена.

   Необязательный `--deduplicate-identical` уменьшает расход диска посредством жёстких ссылок между одинаковыми установленными файлами. Не используйте этот флаг для последующей обычной правки файлов на месте: меняйте такие файлы атомарной заменой. Пакетные payload и оригинальные архивы с установленными файлами не связываются.

4. В рабочей папке выполните `python validate_inputs.py`, затем пересоберите **12 humans/*/*/service/model.qc** и **cyborgs/core/unified/model.qc** из `modelsrc/`. Имена моделей остаются V30.

Старый `manifest.json` продолжает описывать оригинальную базу: после патча его режим `--hashes` ожидаемо покажет изменённые входы. Изменения описывают `PATCH_MANIFEST.json` и установленная квитанция `PATCH_V32_RECEIPT.json`. Не выдавайте эту папку за неизменённый V30.

## Не закрыто
Полевые варианты низа и туфли этой правкой не менялись. Колени/локти, посадка погон в движении, полевая плита/ручка, ORPO береты и строгие кепи, очки трёх лиц, возрастные скины male04 с обязательным предварительным рендером, визоры/камуфляжи и полноценная проработка материалов остаются в плане. Планки наград приняты пользователем. Список требований и английских источников сохранён в qa/REQUIREMENTS_AND_RESEARCH.md.
''')
# Validate the cumulative result in an independent, space-saving test workspace.
T=R/'.cache/v32_patch1_validation';assert not T.exists();T.mkdir()
for name in ['index.json','validate_inputs.py']:os.link(S/name,T/name)
os.symlink(S/'addon',T/'addon',target_is_directory=True);shutil.copytree(S/'modelsrc',T/'modelsrc',copy_function=os.link)
subprocess.run([sys.executable,str(D/'apply_patch.py'),str(T)],check=True);subprocess.run([sys.executable,str(D/'apply_patch.py'),str(T),'--apply','--deduplicate-identical'],check=True);subprocess.run([sys.executable,str(D/'apply_patch.py'),str(T),'--apply','--deduplicate-identical'],check=True);subprocess.run([sys.executable,str(T/'validate_inputs.py'),'--report',str(D/'qa/OVERLAY_VALIDATION.json')],check=True);v=json.loads((D/'qa/OVERLAY_VALIDATION.json').read_text());assert len(v['sets'])==16 and not v['errors'];shutil.copyfile(T/'PATCH_V32_RECEIPT.json',D/'qa/TEST_INSTALL_RECEIPT.json')
for row in replacements:assert sha(S/row['path'])==row['base_sha256'],'Immutable base modified!'
files=[p for p in sorted(D.rglob('*')) if p.is_file()];(D/'FILES_SHA256.json').write_text(json.dumps([{'path':str(p.relative_to(D)),'sha256':sha(p),'bytes':p.stat().st_size} for p in files],indent=2));archive=D/'cuffs_cumulative_patch_v32_1.zip'
with zipfile.ZipFile(archive,'x',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted(D.rglob('*')):
  if p.is_file() and p!=archive:z.write(p,str(p.relative_to(D)))
with zipfile.ZipFile(archive) as z:
 assert not z.testzip();members=len(z.namelist())
 for row in json.loads(z.read('FILES_SHA256.json')):assert hashlib.sha256(z.read(row['path'])).hexdigest()==row['sha256']
receipt={'archive':str(archive.relative_to(R)),'sha256':sha(archive),'bytes':archive.stat().st_size,'members':members,'overlay_sets_passed':16,'motion_tests_passed':258,'motion_tests_total':258,'strict_target_passed':244,'strict_target_total':258,'human_service_variants':72,'replacement_paths':73,'unique_smd_payloads':7,'includes_v31_antenna':True,'compiled':False};(Q/'PATCH_ARCHIVE_VERIFICATION.json').write_text(json.dumps(receipt,indent=2));(D/'SHA256SUMS.txt').write_text(receipt['sha256']+'  '+archive.name+'\n');print('V32_CUMULATIVE_PATCH_VERIFIED',json.dumps(receipt),flush=True)
