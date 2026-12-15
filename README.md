# V35 — один полный архив, короткие имена и упорядоченные QC

## Исправленная ревизия V35: VRD fix 1

**Первоначальный V35 завершился у пользователя ошибкой `Missing control bone`.** В текущем полном архиве исправлены 12 VRD-ссылок на кости голени/бедра: для XSI-поиска убран префикс `ValveBiped.` только из ссылок файла `knee.vrd`. Имена костей SMD, все QC, геометрия, материалы, триггеры и basepos сохранены. Поля helper/driver НЕ переставлялись.

Добавлены отрицательная регрессия исходной ошибки, проверка уникального разрешения VRD-ссылок и родителей и самостоятельный C++-тест функции поиска. [Отчёт регрессии](compile/v35/VRD_REGRESSION.json). Это не реальная компиляция StudioMDL: **исправленная ревизия ещё требует проверки компилятором пользователя**.

Скачайте заново тот же полный `sources_v35.zip` по ссылке ниже и распакуйте в новую пустую папку. Ничего накладывать поверх старой поставки не нужно. Выходные пути остаются `gr/v35`.


## [Скачать полный V35 — sources_v35.zip](compile/v35/sources_v35.zip)

На странице архива нажмите **Download raw file**. Размер — 226 857 365 байт (~227 МБ).

**Никакие предыдущие версии или патчи не нужны.** В ZIP обычные папки `v35/modelsrc/` и `v35/addon/materials/`, 16 QC и все исходные SMD/VTA/VRD/VMT/VTF. Нет вложенных патчей и обязательного установщика.

1. Распаковать, желательно в короткий путь, например `D:\gr35`.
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

# V34 — один полный архив для компиляции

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

# V32 / V33 — SMD по обычным путям и готовые ZIP исходников

| Версия | Открыть SMD в репозитории | Скачать ZIP |
|---|---|---|
| V32: 72 служебных низа + шлем с антенной V31 | [sources/v32/modelsrc](sources/v32/modelsrc) | [V32_CHANGED_SMD_named_paths.zip](compile/direct_smd_sources/V32_CHANGED_SMD_named_paths.zip) |
| V33: 3 экспериментальных наколенника + QC/VRD | [sources/v33_experimental/modelsrc/humans/male_04/army/field](sources/v33_experimental/modelsrc/humans/male_04/army/field) | [V33_EXPERIMENT_SMD_QC_VRD.zip](compile/direct_smd_sources/V33_EXPERIMENT_SMD_QC_VRD.zip) |

SMD лежат с нормальными именами (`lower_jackboots_plain.smd`, `part_knee_shoes.smd` и т. д.), без поиска по хешам. ZIP открываются обычным архиватором; установщик для получения SMD не нужен. Для ZIP на GitHub используйте **Download raw file**, а не скачивание Git LFS pointer.

Это **изменённые части**, а не полные персонажи: остальные исходники/материалы берутся из [неизменённой базы V30 RC1](compile/v30_rc1/compile_test_v30_rc1.zip). [Инструкция V32](sources/v32/README.md), [инструкция V33](sources/v33_experimental/README.md), [SHA256 двух архивов](compile/direct_smd_sources/SHA256SUMS.txt).

Для самостоятельной компиляции также сохранён уже подготовленный [комплект V32 + отдельный V33](compile/user_compile_kit_v1_bundle/groennerland_user_compile_kit_v1.zip) и [его инструкция](compile/user_compile_kit_v1_bundle/README_RU.md).

**V33 — эксперимент, не принятый ремонт:** подкладка и ремни имеют известные дефекты. QC использует отдельное имя `groennerland/v33_experimental/...`; стабильные QC не заменены. **StudioMDL и игра здесь не запускались.** Старые V30/V31/V32 архивы и история сохранены без изменений. [Текущие ограничения](reports/v33/REPAIR_STATUS.md).

---

# V32 patch 1 — кромки сапог, веса и прежняя антенна V31

- [Скачать накопительный патч поверх V30](compile/v32_patch1/cuffs_cumulative_patch_v32_1.zip) — Download raw file или Git LFS.
- [Установка и ограничения](compile/v32_patch1/README.md), [SHA256](compile/v32_patch1/SHA256SUMS.txt).
- [Контакт/деформация/BST](reports/v32/WF_CUFF_TESTS.json), [матрица 72 вариантов](reports/v32/WF_VARIANT_COVERAGE.json).

Перестроены верхние кромки высоких и шнурованных сапог в 72 служебных состояниях male04/07/09; новые веса следуют реальной ткани. Брюки/лампасы, подошвы и шнуровка сохранены. Включён предыдущий патч антенны V31; достаточно установить V32 поверх распакованного V30.

**258/258** локальных проверок контакта/деформации прошли прежний допуск; в проверенных точках кромки пересечений нет. Более строгая цель выполнена в **244/258** случаях: предельный зазор до 5,34 мм остаётся. Независимый BST-импорт 6 геометрий — ошибка координат 0; проверены SHA всех 72 путей. Наложенное дерево:16/16 наборов входов PASS. **Компилятор и игра не запускались.** Плотность геометрии выросла, LOD и реальный Source-бюджет ещё надо проверить.

Полевые сапоги, колени/локти и остальные пункты не объявлены исправленными. Исходные V30/V31 и вся история ниже сохранены.

---

# V31 patch 1 — крепление антенны (поверх V30 RC1)

- [Скачать патч](compile/v31_patch1/antenna_patch_v31_1.zip) — Download raw file или Git LFS.
- [Установка и ограничения](compile/v31_patch1/README.md), [SHA256](compile/v31_patch1/SHA256SUMS.txt).
- [Проверки геометрии](reports/v31/antenna_final_tests.json), [заметки и английские источники](reports/v31/REQUIREMENTS_AND_RESEARCH.md).

Только парадный шлем в объединённой модели киборга: опора по поверхности шлема, разъём к проводке, новый кабель, антенна +5,5 см и закрытые торцы. Независимый BST-импорт без ошибки координат; новое замкнутое железо/кабель прошли проверку геометрии; 16 наборов входных файлов после наложения патча прошли проверку зависимостей. **Компилятор и игра не запускались.**

Первый кандидат сужения сапог отклонён (0/222 контактных тестов) и НЕ входит в патч. Колени/локти и остальные запросы не объявлены исправленными. Это добавка к V30, не полный новый релиз. Исходный V30 и история ниже сохранены.

---

# Groennerland — V30 RC1: единые комплекты, генеральские эмблемы

- [Скачать исходники V30](compile/v30_rc1/compile_test_v30_rc1.zip) — Download raw file или Git LFS.
- [Инструкция, бодигруппы и матрица](compile/v30_rc1/README.md), [известные дефекты](compile/v30_rc1/KNOWN_ISSUES.md).
- [SHA256](compile/v30_rc1/SHA256SUMS.txt), [проверка архива](reports/V30_ARCHIVE_VERIFICATION.json).

**Офис+парад — одна модель на личность и ведомство. Киборги — одна модель с четырьмя конфигурациями.** Для male04/male07/male09:12служебных моделей дают24вида, плюс3поля и1киборг =16QC вместо31для полной матрицы. Общие треугольники корпуса, ранги и низ не дублируются между офисом/парадом; головы и мимика настоящие.

Генеральские эмблемы13–16 опущены к поверхности погона, стойки под эмблемами удалены;48установленных состояний независимо импортированы без ошибки. Но **погоны в движении НЕ готовы**:5авторских диагностических клипов дали132PASS/498FAIL из630случаев. Дальнейшая доводка основы/весов и прочих дефектов обязательна. Компилятор и игра НЕ запускались. Поле/киборг — дополнительные незавершённые диагностические варианты.

V28 и прежние версии ниже сохранены как история; V29 был локальным промежуточным деревом. Это новая поставка исходников для компиляции, НЕ готовый релиз и НЕ полный обновлённый бэкап всех design-мастеров.

---
# Groennerland — V28 RC1: актуальные исходники для компиляции

- [Скачать новый ZIP](compile/v28_rc1/compile_test_v28_rc1.zip) (Download raw file или Git LFS).
- [Инструкция](compile/v28_rc1/README.md), [незавершённые дефекты](compile/v28_rc1/KNOWN_ISSUES.md).
- [SHA256](compile/v28_rc1/SHA256SUMS.txt), [проверка архива](reports/V28_ARCHIVE_VERIFICATION.json).

Включены локальные HF1, V25–V28: планки/пояса, сержантские полосы, регистрация обуви, точный тёмно-синий #001278 для полос и лампасов Комитета. 15 полных наборов; 10 офисных/парадных людей — выбор по умолчанию, поле и киборги — незавершённая дополнительная диагностика. Наколенники, полная форма обуви, посадка части знаков, просветы одежды и поддержка снаряжения НЕ завершены. Отклонённые кандидаты не установлены. Компилятор/игра здесь НЕ запускались.

V24 ниже сохранён как история, для новых тестов используйте V28. Вне нового ZIP старое полное дерево проекта остаётся историческим бэкапом: публикация нового пакета не означает синхронизацию всех Blender-мастеров.

---
# Groennerland — V24 RC1 source compilation test

## Current downloadable test

- [Download source ZIP](compile/v24_rc1/compile_test_v24_rc1.zip) — use the file page Download button or Git LFS pull, NOT a pointer file.
- [Russian compilation instructions](compile/v24_rc1/README.md)
- [Known unfinished defects](compile/v24_rc1/KNOWN_ISSUES.md) and [test checklist](compile/v24_rc1/TEST_REPORT.md)
- [Archive SHA256](compile/v24_rc1/SHA256SUMS.txt); [verified payload receipt](reports/V24_ARCHIVE_VERIFICATION.json)

15 complete local source sets, own `v24_rc1` model/material namespace. Default compiler selection: 10 office/parade humans. Field and 4 cyborgs are included ONLY as explicitly unfinished optional diagnostics. Full NPC contracts, field equipment repairs and cyborg repairs are NOT finished. **No compiler or game run is claimed.** New generals 13-16 are installed in all 10 office/parade humans; 9 lowerbody states and real hand replacements are included.

The ZIP contains the full current compile-test inputs/materials and helpers. The loose Git tree below is still the older full-project V16 backup; this delivery is NOT a claim that all V17-V23 design masters/history have now been backed up. Preserve that distinction. Unzip before running helpers, since large model/material trees live INSIDE the ZIP rather than being duplicated here.

---
## Earlier full-project backup (historical)

# Groennerland — V16 clean model inputs and painted/equipped cyborgs

Start with [canonical memory](GROENNERLAND_MEMORY.md) and [current instructions](compile/v16/README.md).

- [Clean compiler archive](compile/v16/clean_sources_v16.zip): 15 QC folders, all local SMD/VTA/animations/physics together; 11 humans and four cyborgs. Includes runtime materials, editable texture extractions and compiler/collection helpers. **Not compiled or game-accepted.**
- [Actual cyborg masters, renders and gallery](design/v16/) — woodland/urban/winter/parade. Equipment is weighted geometry; gameplay behavior and full NPC locomotion remain unfinished.
- [Gathered Drive originals](sources/v16/) — 20 project files and 16 original QC sets, kept separate from current model inputs. Three large private archives remain unavailable above connector 100MiB limit. This is not a complete Drive mirror.
- [Static/import QA](reports/v16/) — 15 local sets passed, all SMD/physics roundtrip, complete human VTA direct-coordinate verification, 115 VTF decoded. One BST shrinkwrap reference warning retained and independently checked.
- [Recovery/toolchain](toolchain/) and [tool packages](tools/packages/) — use Git LFS pull. Installed caches/private credentials are excluded.
- [Earlier versions](design/v15/) remain preserved. Accepted cap-diamond front and V13/V14 constructions were not intentionally changed.

No matching studiomdl/runtime test has run here. Base-game include models are external dependencies. New MDL/VVD/VTX/PHY are not fabricated. Full backup inventory: BACKUP_MANIFEST.json; sync verification: backup/V16_SYNC_VERIFICATION.json.

</details>

</details>
