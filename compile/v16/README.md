# V16 — чистые модельные исходники для ручной компиляции

## Главное
**15 актуальных наборов:** 11 людей (8male04 office/parade, male07/male09 FGparade, male04 ARMYfield) и4киборга (woodland/urban/winter/parade).
В **каждой модельной папке** находятся один `model.qc` и **все его локальные SMD/VTA/анимации/physics рядом**, без вложенных mesh/anim и без логов, JSON, Python, Blender, рендеров или старых вариантов. Отчёты/архивная история вынесены из этих папок. Папки/пути короткие латинские.

Пример `modelsrc/humans/male_04/fg/parade/`:
```
model.qc
body.smd
head.smd
face.vta
physics.smd
idle.smd
ragdoll.smd
rank_00.smd ... rank_16.smd
```
У поля дополнительно `part_belt/gear/helmet/knee/vest.smd`, у новых киборгов — отдельные SMD/bodygroups оборудования. Не все варианты имеют одинаковые списки файлов: QC всегда ссылается только на реально вложенные входы. В папках нет непринадлежащих QC входных файлов.

## Лицо, анимации и физика — что реально включено
- Люди: нативная полная head.smd, **настоящая face.vta** (male04/09:33кадра, male07:31 как в оригинале), определения flex/controller/rules из родногоQC, native EyeRefract VMT/VTF и eyeball definitions. Для male07/09 голова, VTA и центры глаз явно преобразованы в общий bind одежды. Голова не переименованныйmale04.
- В полевомmale04 полная исходная head topology восстановлена вместо старого упрощения, чтобы VTA соответствовала голове. Прежний Blendermaster не перезаписан.
- Люди используют общий garment-rigmale04 и его реальный physicsmesh280tri/constraints, а не неподходящую male09 hand-bind физику. Вложены idle и нативная ragdollanimation, boneIDs переиндексированы по именам общего skeleton.
- QC людей подключает `humans/male_shared.mdl`, `humans/male_ss.mdl`, `humans/male_gestures.mdl`, `humans/male_postures.mdl`. Это **внешние модели установленной игры**, не локальные SMD. Их разрешает настоящий compiler/game, в том числе через VPK. Исходные кастомные m_anm/m_shd/m_gst/m_pst не выданы за вложенные/имеющиеся. Совместимость движений на новом костюме ещё проверять в игре.
- Киборги: NPCMedium75bones, нативный physicsmesh726tri/constraints, local ragdoll и reference. **Полный набор NPC locomotion для киборга ещё не ретаргетирован/не реализован.** Нативный cyborgQC не содержит facialVTA/flex; для жёсткой головы пустая VTA не создаётся. Терминалы/датчики — геометрия и материалы, не написанные Lua/игровые функции.
- SourceTools при импорте некоторых VTA сообщает ложные unmatched reference warnings из-за своего shrinkwrap/rounding: контрольные вершины фактически точно совпадают с импортированной сеткой. Верификация сохранила предупреждения и отдельно сопоставила **каждую** VTAreference vertex напрямую, без shrinkwrap; применены все кадры, проверены seam-conflicts. Файлы не обрезаны ради подавления предупреждений. Это не подтверждение реального studiomdl/Source runtime.

## Текстуры и пути
- `addon/materials/models/groennerland/...` — VMT/VTF для установки с готовыми моделями. Все локальные текстурные ссылки проверены. Engine/eye-cornea — стандартная зависимость движка, не пользовательский пропущенный файл.
- `texture_sources/...` — PNG-извлечения/редактируемые цветовые карты вне модельных папок. VTF остаются исходником полного mip/cubemap payload: плоская PNG — не замена всей cubemap-структуры.
- `paths.csv` — точные `$modelname` / `$cdmaterials`, никаких sandbox-путей в QC.
- 17 независимых парных rankbodygroups office/parade сохранены; игровая взаимоисключительность/контроллер ещё требует проверки. Полевой полный rank-switch ещё не перенесён.

## Компиляция на вашем компьютере
1. Распаковать **весь** clean_sources_v16.zip, сохранив дерево.
2. Скопировать содержимое `addon/` в `garrysmod/addons/groennerland_v16/` **до компиляции**, чтобы compiler видел VMT/VTF. Пока в addon только материалы — это не готовый игровой addon.
3. Открыть нужный `model.qc` в Crowbar и выбрать настоящий matching studiomdl/game path. Все локальные входы уже рядом: не переносить VTA/physics и не искать недостающие SMD по проекту. Нужна установленная целевая игра/её стандартные include-модели.
4. Либо Python3: `python compile_all.py --studiomdl "C:/path/to/studiomdl.exe" --game "C:/path/to/garrysmod" --acknowledge-diagnostic`. При необходимости `--variant humans_male_04_fg_parade`. Сначала рекомендуется одинQC.
5. После реальной компиляции: `python collect_compiled.py --game "C:/path/to/garrysmod"`. Если компилировали вручную через Crowbar, добавить `--allow-manual`; происхождение тогда явно непроверенное. Сборщик проверяет настоящие MDL/VVD/VTX checksums, PHY и существующие optionalVTX, переносит в `addon/models`.
6. Готовый `addon/` переносится целиком: models и materials должны остаться соседями. Runtimeпуть каждой модели указан в paths.csv. Удалять старые конфликтующие версии на своей установке осознанно, не смешивать companion-файлы разных сборок.

## Границы готовности
Все локальные входы собраны и проверены; это **не автоматически готовые игровые модели**. Matching studiomdl здесь отсутствует и не запускался. Новые MDL/VVD/VTX/PHY не выдумывались. Motion/contact, blink/eye tracking/flex behavior, физика/physgun в игре, финальные UV/bake/LOD и авторская приёмка остаются отдельными проверками. В FG остаются128 UV-degenerate rimtriangles; all-rank aggregate triangle warnings отмечены в index. Наличие родной collisionmesh — реальная подготовка physics, но не доказательство её посадки на всё новое снаряжение.

## Оригиналы с Google Drive — ОТДЕЛЬНО
`sources/v16/source_library_v16.zip` в полном репозитории: 20 сверенных/экспортированных исходных project-файлов и16оригинальных QC-наборов. Их содержимое не примешано к текущим модельным папкам. **Три архива пока не получены:** KGB_Groenner.zip(204MB), GroennerlandPart1.7z(162MB), Male09FG.zip(121MB): private и выше100MiBлимита Arena download. Точные ID/MD5/ссылки в sources/v16/DRIVE_SOURCES.json. Не заявлять абсолютно полную копию Drive до их получения.
