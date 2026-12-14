from pathlib import Path
import json,html,base64,io,zipfile,hashlib
from PIL import Image
R=Path(__file__).resolve().parents[1];C=R/'compile/v16';O=R/'design/v16';Q=R/'reports/v16';idx=json.loads((C/'index.json').read_text());rt=json.loads((Q/'roundtrip.json').read_text());decoded=json.loads((Q/'textures_decoded.json').read_text());assert len(rt)==15 and all(a['pass'] for a in rt);assert 'V16_SMD_VTA_VTF_CHECK_COMPLETE' in (R/'reports/V16_ROUNDTRIP_RUN.log').read_text();assert all(a['local_inputs_complete'] for a in idx['variants'])
by={r['variant']:r for r in rt}
for a in idx['variants']:
 a.pop('mesh_reports',None);a['smd_vta_import_verified']=by[a['variant']]['pass'];a['vta_import_notes']={k:by[a['variant']][k] for k in ['bst_reference_warning_objects','direct_vta_reference_match_max','vta_shape_keys_imported'] if k in by[a['variant']]}
(C/'index.json').write_text(json.dumps(idx,ensure_ascii=False,indent=2))
readme='''# V16 — чистые модельные исходники для ручной компиляции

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
'''
(C/'README.md').write_text(readme)
parts=['<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>V16 — киборги и чистые исходники</title><style>body{margin:0;background:#11191d;color:#dce5e7;font:17px/1.6 system-ui}main{max-width:1120px;margin:auto;padding:36px 22px}h1,h2{color:#f5f6f0}b{color:#b2d7dc}figure{margin:24px 0;background:#1c282e;padding:14px;border:1px solid #3a5058}img{display:block;max-width:100%;max-height:1100px;margin:auto}figcaption{padding:16px}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:10px;border:1px solid #3a5058;text-align:left}.notice{padding:20px;border-left:4px solid #9bb7b3;background:#223137}</style><main><h1>V16 · Киборги и чистые Source-исходники</h1><div class="notice">Настоящие Blenderмодели/рендеры, не image-generation. Три боевых камуфляжа и отдельный парадный вариант. Батареи, радио, датчики и терминалы — отдельная взвешенная геометрия с монтажными основаниями. <b>Статическая посадка не равна проверке анимаций/игры.</b></div>']
for v,title in [('woodland','Woodland · трёхцветный угловатый рисунок'),('urban','Urban · холодный городской рисунок'),('winter','Winter · светлый зимний рисунок'),('parade','Parade · графит, светлая керамика, металл')]:
 parts.append('<h2>'+title+'</h2>')
 for view in ['front','back']:
  p=O/('cyborg_'+v+'_'+view+'.png')
  if not p.exists():continue
  buf=io.BytesIO();Image.open(p).convert('RGB').save(buf,format='JPEG',quality=92);parts.append('<figure><img alt="'+v+' '+view+'" src="data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()+'"><figcaption>'+html.escape(title)+' · '+('спереди' if view=='front' else 'сзади')+'. '+('Съёмные батареи в доках/фиксаторах, радиостанция и антенна; переносной терминал и резервный блок спереди/на бедре.' if v!='parade' else 'Без полевого обвеса; служебная панель и идентификатор, без вымышленных наград.')+'</figcaption></figure>')
parts.append('<h2>Чистые модельные папки</h2><p>15актуальных наборов. В каждой папке одинQC и все его локальные SMD/VTA/animations/physics рядом. <b>Ни логов, ни JSON/Python/Blenderфайлов внутри папок моделей.</b> Все293локальных входных файла учтены. Архив оригиналов отдельно, не смешан с текущей сборкой.</p><table><tr><th>Набор</th><th>Файлы рядом с QC</th><th>Лицо / физика</th></tr>')
for a in idx['variants']:parts.append('<tr><td>'+html.escape(a['variant'])+'</td><td>'+str(len(a['local_files']))+'</td><td>'+('VTA '+str(a['vta']['frames'])+' кадров' if a['vta'] else 'Rigidhead; VTAнеприменима')+' / '+str(a['physics_triangles'])+' physics triangles</td></tr>')
parts.append('</table><p>Каждый локальный QC input и VMT/VTF dependency проверен. SMD/physics переимпортированы; VTA проверены и применены целиком. Это не новый скомпилированный MDL. Полная locomotionкиборга ещё не реализована. Внешние штатные include-модели людей разрешает установленная игра.</p><h2>Сбор исходников Drive</h2><div class="notice">20project-source файлов сверены/экспортированы;16оригинальныхQC-наборов сохранены отдельно. <b>Пока не получены</b> KGB_Groenner.zip, GroennerlandPart1.7z, Male09FG.zip — private и выше100MiBлимита скачивания Arena. Их отсутствие явно записано, пустышек нет. Личные документы/музыка и установщики с диска не примешаны.</div><p>Инструкция: compile/v16/README.md. Общая память: GROENNERLAND_MEMORY.md. Matchingstudiomdl и игровой runtime здесь не запускались; новые бинарники не заявлены.</p></main></html>');(O/'gallery.html').write_text(''.join(parts));(O/'README.md').write_text('# V16 — cyborg paint/equipment and clean compiler input folders\n\nFour new self-contained Blender masters, six real renders, static gallery.html. Used textures packed; unused material/image data purged from the new copies. Original V01/V05/V15 untouched. Equipment supports are BVH-fitted and weighted to the common NPCMedium rig. Motion/contact, gameplay functions, final bake/LOD and runtime are not accepted by this visual iteration.\n\nCurrent compile inputs: ../../compile/v16/README.md. Original source library: ../../sources/v16/. Three private Drive archives remain blocked by the 100MiB connector limit; do not claim a complete Drive mirror.\n')
# No logs, audits, caches or historical files in the user's compilation ZIP.
with zipfile.ZipFile(C/'clean_sources_v16.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for p in sorted(C.rglob('*')):
  if p.is_file() and '__pycache__' not in p.parts and p.name not in ['clean_sources_v16.zip','manifest.json']:z.write(p,p.relative_to(C))
with zipfile.ZipFile(C/'clean_sources_v16.zip') as z:
 assert z.testzip() is None;names=z.namelist();assert len([n for n in names if n.endswith('/model.qc')])==15;assert len([n for n in names if n.endswith('/face.vta')])==11
 for n in names:
  if n.startswith('modelsrc/'):assert Path(n).suffix in ['.qc','.smd','.vta','.qci'],n
manifest=[{'path':p.relative_to(C).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(C.rglob('*')) if p.is_file() and '__pycache__' not in p.parts and p.name!='manifest.json'];(C/'manifest.json').write_text(json.dumps(manifest,indent=2));summary={'local_models':15,'local_inputs':293,'vta_models':11,'local_inputs_verified':True,'smd_vta_roundtrip_pass':sum(r['pass'] for r in rt),'decoded_vtf':len(decoded),'compiled_models':[],'drive_missing_archives':3,'clean_zip_bytes':(C/'clean_sources_v16.zip').stat().st_size,'clean_zip_sha256':hashlib.sha256((C/'clean_sources_v16.zip').read_bytes()).hexdigest()};(Q/'FINAL_SUMMARY.json').write_text(json.dumps(summary,indent=2));print('V16_CLEAN_PACKAGE_VERIFIED',json.dumps(summary),flush=True)
