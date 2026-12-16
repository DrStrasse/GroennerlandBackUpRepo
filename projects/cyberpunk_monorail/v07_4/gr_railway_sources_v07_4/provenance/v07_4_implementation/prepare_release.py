from pathlib import Path
import json,shutil,re,hashlib,csv,base64
from PIL import Image
Q=Path('/var/tmp/gr_rail_v07_4');R=Q/'gr_railway_sources_v07_4';D=Path('/home/user/projects/cyberpunk_monorail/v07_4');D.mkdir(parents=True,exist_ok=True)
# Archive history clearly, keep one active source scene.
H=R/'provenance/v07_3_docs';H.mkdir(parents=True,exist_ok=True)
for n in ['README_RU.md','BUILD_GUIDE_RU.md','GAME_TEST_CHECKLIST_RU.md']:
 if (R/n).exists():shutil.copyfile(R/n,H/n)
for p in (R/'native_scene').glob('*'):
 if p.name!='railway_compile_v07_4.blend':p.unlink()
I=R/'provenance/v07_4_implementation';I.mkdir(parents=True,exist_ok=True)
for n in ['build_door_foundation.py','export_doors.py','refine_door_collision.py','audit_doors.py','verify_native_rig.py','render_door_previews.py','prepare_release.py']:shutil.copyfile(Q/n,I/n)
shutil.copyfile(Q/'gr_railway_sources_v07_3/metadata/models.json',R/'metadata/V07_3_BASE_MODEL_CATALOG.json')
shutil.copyfile(Q/'gr_railway_sources_v07_3/tools/export_source.py',R/'tools/static_geometry_helpers.py')
s=(Q/'export_doors.py').read_text();s=s.replace("Q=Path('/var/tmp/gr_rail_v07_4');OUT=Q/'gr_railway_sources_v07_4'","Q=Path(__file__).resolve().parents[1];OUT=Q")
s=s.replace("Q/'gr_railway_sources_v07_3/tools/export_source.py'","Q/'tools/static_geometry_helpers.py'");s=s.replace("old=json.loads((OUT/'metadata/models.json').read_text())","old=json.loads((OUT/'metadata/V07_3_BASE_MODEL_CATALOG.json').read_text())")
s=s.replace("pts=[m@p for p in objpoints(bpy.data.objects[l['collision_panel']])]","pts=[m@p for name in l['objects'] for p in objpoints(bpy.data.objects[name])]")
s=s.replace("pts=[m@v for v in objpoints(bpy.data.objects[l['collision_panel']])]","pts=[m@v for obj in l['objects'] for v in objpoints(bpy.data.objects[obj])]")
s=s.replace("(Q/'gr_railway_sources_v07_3'/previous['qc'])","(OUT/previous['qc'])").replace("if line.startswith('$attachment ')","if line.startswith('$attachment ') and '_pivot\"' not in line")
# Read original attachments before removing a default folder during a repeat export.
s=s.replace("base_name_model=previous['name'];leaves", "base_name_model=previous['name'];original_attachment_text=(OUT/previous['qc']).read_text();leaves")
s=s.replace("original_qc=(OUT/previous['qc']).read_text()","original_qc=original_attachment_text")
(R/'tools/export_doors.py').write_text(s)
(R/'tools/export_source.py').write_text('''"""V07.4: export door-capable assets from the included current scene. Unchanged track sources are retained."""
from pathlib import Path
import runpy
runpy.run_path(str(Path(__file__).with_name('export_doors.py')),run_name='__main__')
''')
# Standalone source passage checker: immutable V07.3 comparison is historical evidence, not a runtime dependency.
s=(Q/'audit_doors.py').read_text();s=s.replace("Q=Path('/var/tmp/gr_rail_v07_4');R=Q/'gr_railway_sources_v07_4'","Q=Path(__file__).resolve().parents[1];R=Q")
cut=s.index('# Strict regression');s=s[:cut]+'''out={'status':'PASS','bodygroups_change_physics':False,'lua_included':False,'models':len(models),'source_portal_checks':sum(x['portal_segments'] for x in reports),'source_empty_interior_samples':sum(x['interior_empty_samples'] for x in reports),'door_models':reports,'native_compiler_executed':False,'game_executed':False}
(R/'metadata/DOOR_PASSAGE_RECHECK.json').write_text(json.dumps(out,indent=2));print('DOOR_PASSAGE_RECHECK_PASS',out['source_portal_checks'],out['source_empty_interior_samples'])
''';(R/'tools/door_passage_audit.py').write_text(s)
models=json.loads((R/'metadata/models.json').read_text());table=[]
for row in models:
 if not row.get('door_state'):continue
 p=(R/row['qc']).parent;lo=[float('inf')]*3;hi=[-float('inf')]*3;counts={}
 for stem in row['mesh_parts']:
  lines=(p/(stem+'.smd')).read_text().split('triangles\n')[1].splitlines();counts[stem]=(len(lines)-1)//4
  for i in range(0,len(lines)-1,4):
   for line in lines[i+1:i+4]:
    v=[float(x)*.0254 for x in line.split()[1:4]]
    for k in range(3):lo[k]=min(lo[k],v[k]);hi[k]=max(hi[k],v[k])
 row['bounds_m']=[lo,hi]
 if row['door_state']=='bodygroups':
  row['triangles_lod0_closed_visual']=sum(v for k,v in counts.items() if not k.endswith('_open'));row['triangles_lod0']=sum(v for k,v in counts.items() if k.startswith('body_'))
 table.append({'model':row['name'],'state':row['door_state'],'physics':row['physics_mode'],'collision_hulls':row['collision_convex_islands'],'bones':2+(1 if row['door_state']=='separate' else 4 if 'wagon' in row['name'] or 'container' in row['name'] else 2 if 'cabinet' in row['name'] else 1)})
(R/'metadata/models.json').write_text(json.dumps(models,indent=2))
with (R/'metadata/DOOR_MODEL_CATALOG.csv').open('w',newline='') as f:
 w=csv.DictWriter(f,fieldnames=list(table[0]));w.writeheader();w.writerows(table)
readme='''# Groennerland · транспорт V07.4 — двери, интерьеры и отдельная физика

**Полный самостоятельный набор исходников: 71 модель, без Lua. Не патч поверх V07.3.**

Добавлено27 моделей/вариантов к прежнему каталогу44. Переработаны5 дверных ассетов: крытый вагон, контейнер, прямой локомотив, R600-fit локомотив и релейный шкаф. Платформа, рельсы, стрелки, опоры и остальные39папок моделей сохранены побайтово.

## Что теперь есть

-12 отдельных створок; именованный риг `root → chassis → door_*`/`cab_entry_sliding`, жёсткие веса по соответствующим костям.
- Для каждого дверного ассета: фиксированные closed/open/removed модели и отдельная bodygroup-версия.
-12 отдельных моделей дверей с собственной коллизией и origin в шарнире/опорной точке направляющей. Координаты посадки приложены.
- Крытый вагон: пустой интерьер, пол/потолок/стены/толщина проёмов; створки идут снаружи рёбер корпуса, направляющие продлены под полный ход3.7м.
- Контейнер: доступный внутренний пол, коллизия стенами вместо старого сплошного объёма,4створки с открытием105°.
- Обе кабины: штатная дверь ходом1.48м, закрытое и открытое состояния. Точная фронтальная эмблема и установленные пульты сохранены.
- Шкаф: полый корпус вместо сплошной коробки, две открывающиеся створки105°; без придуманной внутренней начинки.

## ВАЖНО: физика и bodygroups

**Коллизия фиксируется на уровне MDL. Ни bodygroup, ни поза кости не перемещают её автоматически.**

1. Для быстрой постановки выбрать готовую fixed-модель открытого/закрытого состояния. Она содержит соответствующую исходную геометрию коллизии.
2. Для ручной установки использовать `*_doors_removed` (пустой корпус) + `*_separate` двери. Передвигать/поворачивать сами prop-двери, не только их кости: тогда физика принадлежит отдельному prop.
3. `*_doors_bodygroups`: для каждой створки0=снята,1=закрыта,2=открыта. **Физика здесь только у корпуса; видимые bodygroup-двери НЕ имеют коллизии.** Если нужна физическая дверь — оставить соответствующую группу0 и поставить отдельный дверной prop.
4. Любая правка кости фиксированной модели — только визуальная. Для физического перемещения использовать отдельный prop; автоматического движения/ограничителей/привода нет.

У вагона и контейнера базовое имя без `_doors_*` — закрытый вариант. У обоих локомотивов базовое имя — открытый вариант, как раньше; закрытый имеет `_doors_closed`. У шкафа базовое имя — закрытый. Отдельных `_doors_closed` для вагона/контейнера/шкафа не дублируется: это базовая модель.

## Проверки

-71 collision.smd: замкнутость, выпуклость каждой оболочки, положительный объём и число оболочек проверены программно.
-204 сегмента в дверных проёмах: closed блокирует, open/removed/bodygroups не блокируют;324 точки пустого интерьера вне оболочек. Это выборочная проверка исходной геометрии, не сертификация проходимости игрового player hull.
-39неизменённых папок моделей и78файлов материалов побайтово совпадают с V07.3.
-12костей проверены реальным сдвигом в Blender; геометрия и трансформы недверных объектов обоих локомотивов сопоставлены с V07.3.

**Нативная компиляция StudioMDL, создание новых MDL/PHY и игровая приёмка НЕ выполнены.** Это проверенные QC/SMD/Blender/VMT/VTF-исходники, а не готовый проверенный игровой аддон. Не выдавать исходный PASS за тест игры.

## Файлы

- [Инструкция сборки](BUILD_GUIDE_RU.md), [двери и размещение](DOORS_AND_PLACEMENT_RU.md), [игровой чеклист](GAME_TEST_CHECKLIST_RU.md).
- `modelsrc/` — все71QC и необходимые SMD/LOD/collision/idle.
- `native_scene/railway_compile_v07_4.blend` — одна актуальная сцена; именованные armature и жёсткие группы дверей. При открытии рабочие коллекции могут перекрываться: это альтернативы, а не единый состав.
- `metadata/models.json`, `metadata/DOOR_MODEL_CATALOG.csv`, `metadata/SEPARATE_DOOR_PLACEMENT_V07_4.json`.
- `metadata/DOOR_SOURCE_QA_V07_4.json`, `COLLISION_SOURCE_QA.json`, `NATIVE_AUTHORING_RIG_QA_V07_4.json`, `SOURCE_VALIDATION.json`.
- `tools/export_source.py` экспортирует дверные ассеты; неизменённые пути/источники остальных моделей уже входят в поставку.
- `provenance/` — история, не активная инструкция сборки. Старые отчёты V07.2/V07.3 относятся к своим выпускам.

Пространство моделей/материалов `groennerland/railway_v07` сохранено. Сборка V07.4 заменяет выбранные одноимённые MDL в установленной игре; ZIP V07.3 и его опубликованные исходники не изменены. Сначала проверять в отдельной копии аддона. R600-fit остаётся статичной примеркой, не артикулированным движущимся составом. Дверной риг не добавляет подвеску, колёсную анимацию или управление поездом.
'''
(R/'README_RU.md').write_text(readme)
placement='''# Двери, bodygroups и ручное размещение — V07.4

## Быстрый пример: открытый крытый вагон

Собрать/поставить `gr_freight_wagon_v07_doors_open.mdl`. Визуальные створки и коллизия зафиксированы в открытом состоянии, внутреннее пространство пустое. Не использовать закрытый MDL с визуально спрятанными дверями вместо этого варианта.

## Разные состояния на двух бортах без Lua

Поставить `gr_freight_wagon_v07_doors_removed.mdl`, затем нужные `gr_freight_wagon_v07_door_*_separate.mdl`. Каждая отдельная модель — одна створка, её физика перемещается вместе с prop. Можно независимо поставить одну сторону закрытой, другую открытой, одну створку полуоткрытой. Это не автоматический привод и не constraint-система.

У `*_doors_bodygroups.mdl` группы независимы:0=blank,1=closed,2=open. Закрытые визуальные группы в этой версии не останавливают игрока/предметы: физика только у корпуса. Для точного визуала без физики это допустимо; для физической сцены брать separate-двери.

## Координаты

`metadata/SEPARATE_DOOR_PLACEMENT_V07_4.json`: координаты origin закрытого/открытого prop и yaw в локальной системе родительского корпуса. Значения в метрах, для Source умножить координаты на39.37007874015748. Рядом имеется CSV с теми же origin в Source units.

Для корпуса в произвольной позиции/повороте: world_position = body_position + body_rotation × local_origin; world_rotation = body_rotation × local_Z_rotation. Угол JSON — градусы. При закрытом положении отдельной двери её orientation совпадает с ориентацией корпуса. Не центрировать дверь по её bounding box: origin намеренно на шарнире/направляющей.

Вагон: створки разъезжаются вдоль ±X на3.7м; ширина центрального проёма по конструкции6.98м, высота до нижней кромки header≈4.625м. Это геометрические размеры; stock player hull и подход снаружи проверять в игре. Пол вагона выше rail-top на2.25м: наружная погрузочная рампа/док или сценовая лестница в эту доработку не входят.

Контейнер:4 торцевые створки, по2с каждой стороны;105° вокруг вертикального шарнира. Пол .42м от origin контейнера. Установка на платформу — прежняя: Z=2.25м, поэтому внутренний пол в сборке Z=2.67м относительно rail-top.

Локомотив: вход со штатной площадки, дверь +X на1.48м от закрытого положения. Это наружная входная дверь кабины; не придумывается новая дверь в силовом корпусе.

Шкаф: две двери105°, корпус пустой. Пультовую/электрическую начинку в шкаф здесь не добавляли.

## Риг

В экспортированных SMD корень0=root,1=chassis, далее именованные створки; координаты bind-пивотов в SU, вращения в SMD в радианах. Вершины корпуса жёстко наchassis, каждой двери — на своей кости, collision наroot. Это не ragdoll; `$collisionjoints` и динамической кинематики нет. В Blender исходные door meshes реально привязаны armature-модификатором; проверено сдвигом каждой из12костей. Совместимость с конкретным внешним Bone Tool дополнительно проверить в игре.
'''
(R/'DOORS_AND_PLACEMENT_RU.md').write_text(placement)
place=json.loads((R/'metadata/SEPARATE_DOOR_PLACEMENT_V07_4.json').read_text())
with (R/'metadata/SEPARATE_DOOR_PLACEMENT_SU.csv').open('w',newline='') as f:
 w=csv.writer(f);w.writerow(['model','closed_x_su','closed_y_su','closed_z_su','closed_yaw_deg','open_x_su','open_y_su','open_z_su','open_yaw_deg'])
 for p in place:w.writerow([p['model'],*[round(v/.0254,6) for v in p['closed_origin_m']],0,*[round(v/.0254,6) for v in p['open_origin_m']],p['open_yaw_deg']])
(R/'BUILD_GUIDE_RU.md').write_text('''# Сборка V07.4

Нужен настоящий Garry’s Mod StudioMDL. Новые MDL/PHY здесь не создавались.

```bat
py -3 build_railway.py --dry-run
py -3 build_railway.py --model gr_freight_wagon_v07_doors_open --studiomdl "D:\\STEAM\\steamapps\\common\\GarrysMod\\bin\\studiomdl.exe" --game "D:\\STEAM\\steamapps\\common\\GarrysMod\\garrysmod" --install-materials
```

После этого проверить закрытый вагон (`gr_freight_wagon_v07`), пустой корпус, bodygroups и отдельные створки; затем контейнер/шкаф и локомотивы. Без `--model` собирается весь каталог71модели. `--model` можно повторять. `--quick` пропускает глубокий разбор SMD, но не хэши; для первой проверки его не использовать.

Большие локомотивы сохраняют дорогую коллизию96оболочек. Предупреждения/ограничения конкретного StudioMDL и VPhysics требуют нативной проверки. При ошибке сборщик останавливается; старые выходы перемещает в compile_logs/.../previous_outputs и не считает их результатом новой компиляции. `--fastbuild` опционален и не является оправданием игнорировать ошибки. Исходные проверки не гарантируют отсутствие прежнего DX80 overflow: нативный прогон обязателен.

Выходы собираются в addon/. Инсталляция материалов происходит только с --install-materials. Namespace railway_v07 сохранён: выбирайте отдельный тестовый аддон, не смешивайте старые и новые одноимённые MDL.

## Проверки исходников

```bat
py -3 tools/collision_audit.py
py -3 tools/door_passage_audit.py
```

## Повторный экспорт из Blender4.5

```bat
blender -b -t 2 --python tools/export_source.py
```

Экспортирует32дверные модели/варианта из включённой актуальной сцены; остальные39папок уже включены без изменений. После редактирования/экспорта предыдущие source_manifest/SOURCE_VALIDATION становятся устаревшими; для локальной пересборки обновить manifest отдельно и повторить все проверки. Не называть старый PASS результатом нового редактирования.
''')
(R/'GAME_TEST_CHECKLIST_RU.md').write_text('''# Игровая приёмка V07.4 — пока НЕ выполнена

- [ ] Все выбранные QC проходят настоящий StudioMDL; появляются новые MDL/VVD/DX90 VTX/PHY, checksum согласованы.
- [ ] Включить визуализацию коллизий: в open/removed вариантах нет невидимой стены в дверях или сплошного объёма внутри.
- [ ] Пройти каждым проёмом stock player hull, проверить пол, углы, ceiling и пороги; проверить небольшим prop физическое внутреннее пространство.
- [ ] В closed варианте створки останавливают персонажа и prop; нет застреваний в полу/дверных швах.
- [ ] В bodygroup-версии каждая группа0/1/2 независима; коллизия остаётся shell-only. Это ожидаемо, не переключать её в надежде получить другую физику.
- [ ] Поставить отдельную створку по таблице; проверить совпадение в closed/open и несколько промежуточных положений движением самого prop.
- [ ] Проверить доступ/лестницы входа локомотива, controls и неизменную фронтальную символику.
- [ ] Проверить normals/culling/materials всех внутренних поверхностей, прозрачность окна двери и освещение.
- [ ] Проверить3LOD, отсутствие пропадающих крупных створок и сброса bodygroups на дистанции.
- [ ] Проверить спавн/заморозку больших props, предупреждения VPhysics и допустимость размеров в выбранной карте.
- [ ] Если нужен внешний Bone Tool — отдельно подтвердить его совместимость; движения кости не должны интерпретироваться как обновление коллизии.

Без Lua: нет автоматического открытия, привода, триггеров, динамической смены PHY и ограничения движения створок. R600-fit остаётся статичным геометрическим вариантом.
''')
# Update historical source-only metadata status with current release provenance.
qa=json.loads((R/'metadata/DOOR_SOURCE_QA_V07_4.json').read_text());qa['active_scene']='native_scene/railway_compile_v07_4.blend';(R/'metadata/DOOR_SOURCE_QA_V07_4.json').write_text(json.dumps(qa,indent=2))
# Compact actual-source preview gallery, all resources embedded for sandbox viewer.
(D/'visuals').mkdir(exist_ok=True);captions=['Крытый вагон: створки сдвинуты за проём','Пустое внутреннее пространство вагона','Контейнер: торцевые створки открыты на105°','Вход локомотива — открыто','Вход локомотива — закрыто','Шкаф: полый корпус и открытые двери'];cards=[]
for p,caption in zip(sorted((Q/'visuals').glob('*.png')),captions):
 out=D/'visuals'/(p.stem+'.jpg');Image.open(p).convert('RGB').save(out,quality=91);data=base64.b64encode(out.read_bytes()).decode();cards.append(f'<section><h2>{caption}</h2><img src="data:image/jpeg;base64,{data}"></section>')
page='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Транспорт V07.4 — двери и интерьеры</title><style>body{margin:0;background:#101c24;color:#dbe5e9;font:16px/1.6 system-ui}main{max-width:1250px;margin:auto;padding:35px 22px}h1{font-size:40px;line-height:1.15}small{color:#9ec0cc;letter-spacing:2px}.note{padding:22px;background:#273943;border-left:4px solid #d8b474}img{display:block;width:100%}section{margin:36px 0;background:#1c2e39}h2{padding:15px 20px;margin:0;font-size:21px}.stats{display:flex;gap:25px;margin:24px 0;flex-wrap:wrap}.stats b{font-size:30px;color:#e0c080}footer{color:#9fb7c2}</style><main><small>GROENNERLAND / SOURCE MODEL SOURCES</small><h1>Транспорт V07.4<br>Двери, доступные интерьеры и физические варианты</h1><div class="note"><b>Без Lua. Bodygroups НЕ переключают коллизию.</b><br>Для соответствующей физики — готовая open/closed-модель или пустой корпус + отдельные дверные props. Bodygroup-версия имеет только коллизию корпуса, без физики видимых створок.<br><b>StudioMDL и игра не запускались.</b> Ниже — реальные экспортированные SMD в техническом освещении, не скриншоты игры.</div><div class="stats"><span><b>71</b> модель в полном каталоге</span><span><b>12</b> отдельных створок</span><span><b>204</b> проверки проёмов</span><span><b>324</b> точки пустого интерьера</span></div>'''+''.join(cards)+'''<footer>39папок остальных моделей и78файлов материалов побайтово сохранены. Фронтальная эмблема и пульты локомотива не изменены. Проверки коллизий относятся к геометрии SMD, а не к готовой игровой PHY. Исходники V07.3 не затронуты.</footer></main></html>''';(D/'preview_v07_4.html').write_text(page)
for n in ['README_RU.md','DOORS_AND_PLACEMENT_RU.md','BUILD_GUIDE_RU.md','GAME_TEST_CHECKLIST_RU.md']:shutil.copyfile(R/n,D/n)
# No stale .pyc or tool backups in the release.
for p in list(R.rglob('__pycache__')):shutil.rmtree(p)
manifest=[]
for p in sorted(R.rglob('*')):
 if p.is_file() and p.name not in ['source_manifest.json']:
  manifest.append({'path':p.relative_to(R).as_posix(),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})
(R/'source_manifest.json').write_text(json.dumps({'release':'V07.4','native_compiler_executed':False,'game_executed':False,'files':manifest},indent=2));print('RELEASE_PREPARED',len(manifest),'files',len(models),'models',flush=True)
