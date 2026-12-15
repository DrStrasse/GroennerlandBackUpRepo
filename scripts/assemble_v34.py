"""One complete V34 source tree. No patch installer or separate experimental tree.
Preserve all older versions; V33 work is integrated but still explicitly defective.
Only new files written. Binary/text sources are hardlinked read-only in workspace;
ZIP extraction on user's machine yields normal independent files.
"""
from pathlib import Path
import os,json,hashlib,re,csv,io
R=Path('/home/user');B=R/'compile/v30_rc1';D=R/'compile/v34';assert not D.exists(),'One-shot assembly exists';D.mkdir();Q=D/'qa';Q.mkdir();ns=lambda s:s.replace('v30_rc1','v34')
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(rel,text):p=D/rel;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();p.write_text(text,encoding='utf-8')
def link(src,rel):p=D/rel;p.parent.mkdir(parents=True,exist_ok=True);assert not p.exists();os.link(src,p)
base=json.loads((B/'manifest.json').read_text());patch=json.loads((R/'compile/v32_patch1/PATCH_MANIFEST.json').read_text());overrides={r['path']:R/'compile/v32_patch1'/r['payload'] for r in patch['replacements']};field='modelsrc/humans/male_04/army/field';integrated={field+'/part_knee.smd':R/'staging/v33_knees_procedural/part_knee_shoes.smd',field+'/part_knee_jackboots.smd':R/'staging/v33_knees_procedural/part_knee_jackboots.smd',field+'/part_knee_combatboots.smd':R/'staging/v33_knees_procedural/part_knee_combatboots.smd'}
for row in base['files']:
 rel=row['path']
 if not rel.startswith(('modelsrc/','addon/')):continue
 src=integrated.get(rel,overrides.get(rel,B/rel));out=ns(rel)
 if rel.endswith('.qc'):
  text=ns(src.read_text());text=re.sub(r'\A// V20[^\n]*\n// V16[^\n]*\n','// V34 consolidated compilation sources. Known issues remain; not runtime accepted.\n',text)
  if rel==field+'/model.qc':
   pattern=r'\$bodygroup\s+"knee"\s*\{[^}]*\}';assert len(re.findall(pattern,text))==1;text=re.sub(pattern,lambda _: '$bodygroup "knee"\n{\n    studio "part_knee.smd"\n    studio "part_knee_jackboots.smd"\n    studio "part_knee_combatboots.smd"\n    blank\n}\n$proceduralbones "knee_helpers.vrd"',text,count=1)
  put(out,text)
 elif rel.endswith(('.vmt','.json')):put(out,ns(src.read_text()))
 else:link(src,out)
for rel,src in integrated.items():
 if not (D/rel).exists():link(src,rel)
vrd=(R/'staging/v33_knees_procedural/field_knees_experimental.vrd').read_text();vrd='// V34 integrated knee helpers. Backing/strap defects remain; Source validation required.\n'+'\n'.join(l for l in vrd.splitlines() if not l.startswith('//'))+'\n';put(field+'/knee_helpers.vrd',vrd)
index=json.loads(ns((B/'index.json').read_text()));index['version']='v34';index['stage']='CONSOLIDATED_SOURCE_COMPILE_TEST_NOT_RUNTIME_ACCEPTED';index['compiled_here']=False;index['game_accepted']=False
for row in index['variants']:
 row['local_inputs_complete']=True
 if row['variant']=='humans_male_04_army_field':
  row['expected_bodygroups']['knee']=4;row['known_issues']+=['Integrated rigid helper-driven knees: backing and strap defects unresolved; not engine-tested. Four procedural helper bones added to knee assets.'];row['local_files']=sorted(p.name for p in (D/row['folder']).iterdir() if p.is_file())
put('index.json',json.dumps(index,ensure_ascii=False,indent=2)+'\n')
for name in ['compile_all.py','check_compiled_set.py','collect_compiled.py','install_materials.py','validate_inputs.py']:
 text=ns((B/name).read_text())
 if name=='validate_inputs.py':
  # Only this explicit integrated assembly may carry exactly the four helper names.
  # Core bone-name comparisons remain enabled for all original skeleton bones.
  needle="ns={v[0] for v in nodes.values()}"
  replacement="""ns={v[0] for v in nodes.values()}
   if r['variant']=='humans_male_04_army_field':
    helpers={'GroenKnee_Shoes_L','GroenKnee_Shoes_R','GroenKnee_Jack_L','GroenKnee_Jack_R'}
    if name in ['part_knee.smd','part_knee_jackboots.smd','part_knee_combatboots.smd']:
     if not helpers.issubset(ns):errors.append('Missing integrated procedural helper bone '+name)
     ns=ns-helpers
    elif ns.intersection(helpers):errors.append('Unexpected helper bones outside knee assembly '+name)"""
  assert text.count(needle)==1;text=text.replace(needle,replacement)
 put(name,text)
readme='''# V34 — один полный комплект исходников

В этом архиве **уже есть всё дерево исходников и материалов**. Ничего накладывать поверх V30/V32, запускать установщик патчей или собирать отдельную папку V33 не нужно.

## Как собрать

1. Распакуйте весь `compile_sources_v34.zip` в обычную рабочую папку.
2. Скопируйте содержимое `v34/addon/materials/` в `.../GarrysMod/garrysmod/materials/`.
3. Настройте в Crowbar свой подходящий StudioMDL и Game directory — папку с `gameinfo.txt`.
4. Выберите нужный `model.qc` из `v34/modelsrc/` и компилируйте. Все его SMD/VTA/VRD уже лежат рядом.

Примеры:
- `modelsrc/humans/male_04/army/service/model.qc` — служебная модель;
- `modelsrc/humans/male_04/army/field/model.qc` — поле с интегрированными новыми наколенниками;
- `modelsrc/cyborgs/core/unified/model.qc` — объединённый киборг.

Всего 16 QC: 12 объединённых служебных людей, 3 полевых человека и 1 объединённый киборг. Полный список — `index.json` и `paths.csv`. Прежняя консолидация офиса/парада и конфигураций киборга сохранена.

Выходные модели находятся в `models/groennerland/v34/`, материалы — в `materials/models/groennerland/v34/`. Всё использует одну версию V34, без ссылок на файлы из папок V30/V32/V33. Предыдущие модели не перезаписываются.

## Что включено

- Полная база исходников и материалов V30.
- Все 72 служебных низа из принятого V32 и антенна V31.
- Текущие наколенники с процедурными костями включены непосредственно в обычный `male_04/army/field/model.qc`, а стандартный `part_knee.smd` заменён новым. Дополнительные посадки лежат рядом; отдельного экспериментального QC/дерева нет.
- Настоящие головы, VTA, физика и локальные анимационные SMD сохранены. Для male_07/male_09 новые наколенники не переносились.

## Наколенники male_04 army field

Бодигруппы выбираются так: `lowerbody` 0–2 → `knee` 0; 3–5 → `knee` 1; 6–8 → `knee` 2; `knee` 3 снимает защиту. Автоматической связи бодигрупп нет. По умолчанию туфли и соответствующая посадка. Четыре вспомогательные кости управляются из `knee_helpers.vrd`, подключённого в этом же стандартном QC.

## Важное ограничение

**V34 — объединённые исходники для тестовой компиляции, не доказательство исправления геометрии.** У наколенников сохраняются дефекты подкладки и ремней; у других частей остаются прежние ограничения. Реальный StudioMDL и игра здесь не запускались. Новые наколенники не считаются принятыми только из-за номера V34. Подробности в `KNOWN_ISSUES.md`.

Компилятор и игровые файлы не включены. Нужен настоящий совместимый StudioMDL и установленная игра с доступными стандартными моделями анимаций из `$includemodel`.

## Необязательная проверка Python

Для обычной компиляции в Crowbar Python не требуется. При наличии Python 3.11+: `python validate_inputs.py --hashes`. Это проверка исходников, не компиляция. Существующие `compile_all.py` и `install_materials.py` оставлены как необязательные помощники, не как обязательная система установки.
'''
put('README.md',readme)
issues='''# V34 — известные ограничения

V34 объединяет текущие файлы, не объявляет все старые задачи решёнными. Компилятор и игра здесь не запускались.

## Интегрированные наколенники male_04 army field

- Подкладка чрезмерно деформируется: измеренная толщина в авторских позах 0.00263…1.82868 единицы.
- Ремни локально пересекают ткань; минимальный диагностический зазор около −0.14301.
- Строгое сравнение матриц после записи/чтения VRD: 117/129 при допуске 0.0001; максимум расхождения около 0.0001822.
- Жёсткость чашки и её контактные пробы прошли отдельные локальные проверки, но совокупная проверка сборки прошла только 212/387 сочетаний. Это не готовый ремонт.
- Проверки использовали авторский FK/LBS и отдельное воспроизведение формулы Source, а не настоящие игровые последовательности. Полная коллизия всех треугольников/объёмов не проверена.
- Новые наколенники включены только в male_04/army/field, не в остальные личности.
- Налокотники не исправлены.

## Наследованные ограничения базы

'''+ns((B/'KNOWN_ISSUES.md').read_text())
put('KNOWN_ISSUES.md',issues)
# Explicit standard source mapping/provenance; no dependency on old archives at runtime.
put('qa/INTEGRATION.json',json.dumps({'version':'v34','complete_source_tree':True,'base_archive_sha256':'18430ed6b822b8f2661f3dbd18b486520093ad6ae751972f1d198343f8589f88','accepted_patch':'V32 cumulative incl V31 antenna','integrated_work':'V33 procedural knee branch, unresolved defects','stable_replacements':73,'qc_sets':16,'compiler_executed':False,'runtime_accepted':False},indent=2)+'\n')
fields=['variant','qc','modelname','known_blocked'];buf=io.StringIO();w=csv.DictWriter(buf,fieldnames=fields);w.writeheader()
for row in index['variants']:w.writerow({f:row[f] for f in fields})
put('paths.csv',buf.getvalue())
# Manifest generated before QA output; final packager will regenerate it after validation.
rows=[{'path':p.relative_to(D).as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(D.rglob('*')) if p.is_file()]
put('manifest.json',json.dumps({'version':'v34','status':'CONSOLIDATED_SOURCE_TEST_NOT_FINAL_RELEASE','compiler_executed_here':False,'runtime_accepted':False,'qc_sets':16,'files':rows},indent=2)+'\n');print('V34_ASSEMBLED',len(rows),'files',sum(r['bytes'] for r in rows),'bytes',flush=True)
