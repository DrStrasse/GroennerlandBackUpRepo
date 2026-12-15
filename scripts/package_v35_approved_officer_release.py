"""Finalize, validate and independently hash ONE full ordinary source ZIP."""
from pathlib import Path
import sys,json,hashlib,zipfile,subprocess,shutil,csv,io
from PIL import Image,ImageDraw,ImageFont
R=Path('/home/user');B=Path('/var/tmp/gr36/final/v35');Q=Path('/var/tmp/gr40');D=Q/'release/v35';Z=Q/'sources_v35.zip';REV='approved_officers_clothB_holster4mm'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():path.unlink()
 path.write_bytes(data) if isinstance(data,bytes) else path.write_text(data)
def cp(src,dst):write(dst,src.read_bytes())
assert not Z.exists(),'One-shot final archive already exists; inspect instead of repeating'
qa=json.loads((Q/'RELEASE_SCOPE_QA.json').read_text());dep=json.loads((Q/'DEPENDENCY_VALIDATION.json').read_text());hol=json.loads((Q/'HOLSTER_4MM_QA.json').read_text());build=json.loads((Q/'RELEASE_BUILD_REPORT.json').read_text());assert len(dep['sets'])==16 and not dep['errors'];assert qa['new_faces_below_1pct_rest_area']==0 and qa['new_mesh_pose_combinations']==2484;assert hol['source_sets']==12 and len(hol['cases'])==24
# The accepted source tree itself is checked against the original immutable full ZIP.
oldzip=Path('/var/tmp/gr36/sources_v35.zip');assert sha(oldzip)=='916ae769ad695ce4ba60849686a31027f79f8e854a0d7c4b9f50dd65fbf9c47b'
with zipfile.ZipFile(oldzip) as z:
 for info in z.infolist():
  if info.is_dir():continue
  rel=Path(info.filename).relative_to('v35');assert sha(B/rel)==hashlib.sha256(z.read(info)).hexdigest(),('Accepted tree mutated',str(rel));assert (D/rel).is_file()
cp(B/'FINAL_QA.json',D/'BASELINE_FINAL_QA.json');cp(Q/'RELEASE_SCOPE_QA.json',D/'OFFICER_SCOPE_AND_POSE_QA.json');cp(Q/'RELEASE_BUILD_REPORT.json',D/'OFFICER_BUILD_REPORT.json');cp(Q/'HOLSTER_4MM_QA.json',D/'HOLSTER_4MM_QA.json');cp(Q/'HOLSTER_4MM_REPORT.json',D/'HOLSTER_4MM_REPORT.json');cp(Q/'DEPENDENCY_VALIDATION.json',D/'SOURCE_VALIDATION.json');cp(Q/'dependency_validator.log',D/'SOURCE_VALIDATION.log')
for name in ['OFFICER_FIT2_APPROVAL.json','CLOTH_HOLSTER_APPROVAL.json']:cp(R/'backup'/name,D/name)
readme='''# V35 — полный комплект: очки, правые повязки, сукно, кобура

**Ревизия `approved_officers_clothB_holster4mm`. Один полный обычный архив исходников — не патч.** Старые архивы не нужны. Распакуйте в новую пустую папку; внутри `v35/modelsrc/`, `v35/addon/materials/` и автономные скрипты. Пути моделей/материалов остаются `gr/v35`.

## Утверждённые изменения

- **Очки**: три формы и более близкая посадка к переносице, индивидуально для male_04 / male_07 / male_09. Новый последний для прежних комплектов `glasses`: **0 нет / 1 овальные / 2 круглые / 3 тёмные прямоугольные**. На 15 человеческих комплектах, ручной выбор bodygroup (не автоматическая проверка звания).
- **Повязки на ПРАВОЙ руке**: ORPO **0 нет / 1 ORPO**, зелёная ткань; SEC **0 нет / 1 Komitet / 2 Gestapo**, красная ткань. Геометрия, UV и веса от существующей FG; гербы из предоставленных пользователем файлов. Существующая FG-повязка не переписана. Новая группа `armband` — после `glasses` на ORPO/SEC.
- **Сукно B**: мелкая фактура на брюках и кителе. Сохранён собственный цвет каждого ведомства, а также обе офисная/парадная skin-семьи. 144 служебных SMD: только выбранные тканевые UV/материалы, без изменения формы, нормалей, весов и bind. Обувь, шнурки, лампасы и фурнитура не перекрашены. У полевой формы прежние UV и исходный woodland-файл не менялись; добавлена масштабированная фактура нормалей, skin 0 остаётся однотонным, skin 1 — прежним woodland. Тканевые карты имеют mip-цепочки для уменьшения мерцания вдали. Это улучшение поверхности, **не новая физика или переделка складок**.
- **Служебная кобура**: принятая близость сохранена, к показанному положению добавлено ещё **4 мм вверх** в разрешённом пользователем диапазоне 2–5 мм. Общий сдвиг относительно `final_fittings2`: **10.16 мм к корпусу и 15.43 мм вверх**. Кобура, пистолет и крепление перемещены вместе, жёстко. 12 служебных комплектов; отдельный переключатель `holster` сохранён. Полевой ремень/кобура этой правкой не менялись.
- **Нагрудная плита киборга зафиксирована:** принятые исходники и все cyborg-материалы сохранены побайтно. Остальные прежние принятые правки сохранены.

Прежние bodypart/bodygroup и их состояния не перенумерованы. Прежние skin-индексы не менялись: к таблицам добавлены только колонки новых тканевых материалов. Скелеты и исходные bind сохранены. Процедурные VRD, VTA, физические меши, анимации, погоны, шнурки и полевые ремни вне разрешённого изменения оставлены прежними.

## Компилятор: используйте актуальный StudioMDL из Garry’s Mod

Эта ревизия содержит до **39 уникальных материалов** на человеческий комплект. В официальном обновлении инструментов GMod лимит MAXSTUDIOSKINS поднят с 32 до 64. [1](https://gmod.facepunch.com/changelist/4019)

**Нужен современный GMod StudioMDL с лимитом 64 (инструменты July2025 или новее).** Старый SFM/Source StudioMDL с лимитом 32 не является целевым. Чужой компилятор в архив не включён. В standalone-валидаторе лимит привязан к `index.json: target_material_limit=64`, а не отключён.

## Проверки и границы результата

- Локальная проверка источников, зависимостей, материалов, весов, нормалей и групп: **16/16 комплектов**.
- 54 новых SMD аксессуаров × 46 авторских FK/LBS проб = **2484 сочетания**, конечные координаты, ноль граней ниже 1% исходной площади среди изначально невырожденных. Минимальное отношение — примерно **0.03354**. Это не штатные игровые клипы, не проверка мимики/головных уборов и не игровая приёмка.
- Кобура: **12 комплектов × 2 кителя = 24 случая**. Плотные направленные +X-пробы поверхности к телу/кителю/ремню; минимальный просвет примерно **0.24265 SU / 6.16 мм**. Это не полная объёмная/знаковая коллизия и не все игровые позы.
- Все оригинальные пути и файлы сохранены; исходное принятое дерево независимо сверено с полным архивом `916ae769…`. Каждая запись нового ZIP сверяется отдельно по SHA-256.

**Нативный StudioMDL и игра здесь НЕ запускались.** Проверка исходников и Blender-рендеры не являются engine-acceptance. Прозрачность/блики линз, мимика, взаимодействие с головными уборами, физика и унаследованные игровые дефекты требуют нативной компиляции/проверки. Исторические отчёты сохранены, но относятся к своим прежним ревизиям; текущий итог — `FINAL_QA.json`.

## Локальная проверка

```text
python validate_inputs.py --hashes
```

Далее используйте прежние `compile_all.py`, `install_materials.py`, `check_compiled_set.py` согласно их справке и установке GMod. Инструкции по прежним ограничениям и путь выбора QC — ниже.

---

## Предыдущая инструкция (история, не текущая сводка)

'''
write(D/'README.md',readme+(B/'README.md').read_text());write(D/'KNOWN_ISSUES.md','''# Текущая ревизия — ограничения

См. актуальный `README.md`. Требуется GMod StudioMDL с MAXSTUDIOSKINS64, не старый 32-материальный компилятор. Нативная компиляция и игра НЕ выполнены. Линзы, мимика, уборы и физика требуют проверки. Поверхностная фактура не меняет физическую жёсткость одежды.

Следующие записи — сохранённые унаследованные ограничения (не объявлены исправленными этой ревизией).

'''+(B/'KNOWN_ISSUES.md').read_text());write(D/'FINAL_CHANGES.md',readme.split('## Локальная проверка')[0])
# Extend, do not replace, the provenance list.
s=io.StringIO();writer=csv.writer(s);old=list(csv.reader((B/'ADDITIONS.csv').read_text().splitlines()));writer.writerows(old)
for f in sorted(D.rglob('*')):
 if f.is_file() and not (B/f.relative_to(D)).exists():writer.writerow([str(f.relative_to(D)),'Approved officer accessories / cloth surface update; see OFFICER_BUILD_REPORT.json'])
write(D/'ADDITIONS.csv',s.getvalue())
# Compact user-facing actual-source render summary.
tiles=[('/var/tmp/gr40/previews/holster_extra4mm.jpg','Holster: extra +4 mm; inward held'),('/var/tmp/gr40/previews/holster_mount_close.jpg','Belt mounting close-up'),('/var/tmp/gr40/final_previews/complete_tree_cloth_army.jpg','Approved cloth B: army'),('/var/tmp/gr40/final_previews/complete_tree_cloth_sec.jpg','Approved cloth B: SEC + right band'),('/var/tmp/gr38/glasses_fit/m04_01_oval.jpg','Glasses 1: oval'),('/var/tmp/gr38/glasses_fit/m04_02_round.jpg','Glasses 2: round'),('/var/tmp/gr38/glasses_fit/m04_03_dark.jpg','Glasses 3: dark'),('/var/tmp/gr38/bands/orpo_right_arm.jpg','ORPO: approved right green band')]
thumb=320;can=Image.new('RGB',(thumb*4,760),(27,34,43));draw=ImageDraw.Draw(can);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',15);bold=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',22);draw.text((14,13),'V35 | Approved officer additions + cloth B + final holster height',fill='white',font=bold)
for i,(file,label) in enumerate(tiles):
 im=Image.open(file).convert('RGB').resize((thumb,thumb),Image.Resampling.LANCZOS);x=i%4*thumb;y=53+i//4*350;can.paste(im,(x,y));draw.text((x+7,y+thumb+6),label,fill='white',font=font)
draw.text((12,740),'Actual mesh previews. Source checks passed; native StudioMDL / game NOT RUN.',fill=(189,207,222),font=font)
# Save outside the hardlinked accepted tree, then replace safely.
can.save(Q/'FINAL_PREVIEW.jpg',quality=91);cp(Q/'FINAL_PREVIEW.jpg',D/'FINAL_PREVIEW.jpg')
final={'revision':REV,'status':'PASS_COMPLETE_SOURCE_ARCHIVE_QA_NOT_NATIVE_ACCEPTANCE','source_qc_sets':16,'max_materials':max(x['materials'] for x in dep['sets']),'target_compiler_material_limit':64,'official_material_limit_reference':'https://gmod.facepunch.com/changelist/4019','all_original_paths_retained':True,'accepted_baseline_archive_sha256':sha(oldzip),'accepted_baseline_tree_verified_against_every_archive_member':True,'approved_cyborg_chest_plate_and_all_cyborg_sources_unchanged':True,'service_fabric_source_meshes':144,'cloth_geometry_normals_weights_bind_unchanged':True,'service_department_office_parade_base_colors_preserved':True,'field_UV_and_original_woodland_VTF_unchanged':True,'old_skin_indices_and_old_bodypart_indices_preserved':True,'new_glasses_SMD':45,'new_armband_SMD':9,'new_accessory_pose_combinations':2484,'new_accessory_min_nondegenerate_face_area_ratio':min(x['min_nondegenerate_face_area_ratio'] for x in qa['new_accessory_pose_tests']),'new_accessory_faces_below_1pct_rest_area':0,'holster_total_translation_mm':[10.16,0,15.43],'holster_extra_up_mm_vs_previous_preview':4,'holster_min_horizontal_support_gap_SU':hol['minimum_after_support_gap_SU'],'source_validation_16_sets_passed':True,'compiler_executed':False,'runtime_accepted':False,'full_collision_acceptance':False};write(D/'FINAL_QA.json',json.dumps(final,indent=2)+'\n')
entries=[{'path':str(f.relative_to(D)),'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(D.rglob('*')) if f.is_file() and f.name!='manifest.json'];write(D/'manifest.json',json.dumps({'version':'v35','revision':REV,'qc_sets':16,'compiler_executed_here':False,'runtime_accepted':False,'files':entries},indent=2)+'\n')
proc=subprocess.run([sys.executable,str(D/'validate_inputs.py'),'--hashes','--report',str(Q/'FINAL_DELIVERED_VALIDATION.json')],capture_output=True,text=True);write(Q/'FINAL_DELIVERED_VALIDATOR.log',proc.stdout+proc.stderr);assert proc.returncode==0,proc.stdout[-5000:]+proc.stderr[-1500:];print('COMPLETE_DELIVERED_16_SET_MANIFEST_PASS',flush=True)
with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for f in sorted(D.rglob('*')):
  if f.is_file():z.write(f,'v35/'+str(f.relative_to(D)))
expected={'v35/'+x['path']:x for x in entries}
with zipfile.ZipFile(Z) as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(expected)+1
 for info in z.infolist():
  assert info.filename.startswith('v35/') and '..' not in Path(info.filename).parts
  with z.open(info) as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  if info.filename=='v35/manifest.json':assert h==sha(D/'manifest.json')
  else:e=expected[info.filename];assert h==e['sha256'] and info.file_size==e['bytes']
receipt={'version':'v35','revision':REV,'archive':'sources_v35.zip','archive_temporary_path':str(Z),'bytes':Z.stat().st_size,'sha256':sha(Z),'archive_members':len(expected)+1,'all_archive_members_independently_hashed':True,'source_sets':16,'source_validation':'PASS','requires_older_package':False,'compiler_executed':False,'runtime_accepted':False,'status':'PASS_READY_FOR_GITHUB_PUBLICATION'};write(Q/'PACKAGE_VERIFICATION.json',json.dumps(receipt,indent=2)+'\n')
# Persist small handoff artifacts; keep full sources and ZIP off the nearly-full home disk.
C=R/'compile/v35'
for name in ['README.md','KNOWN_ISSUES.md','FINAL_CHANGES.md','FINAL_QA.json','FINAL_PREVIEW.jpg','manifest.json','index.json','ADDITIONS.csv','OFFICER_BUILD_REPORT.json','OFFICER_SCOPE_AND_POSE_QA.json','HOLSTER_4MM_QA.json','HOLSTER_4MM_REPORT.json','SOURCE_VALIDATION.json','SOURCE_VALIDATION.log']:cp(D/name,C/name)
cp(Q/'PACKAGE_VERIFICATION.json',C/'FINAL_PACKAGE_VERIFICATION.json');cp(Q/'FINAL_DELIVERED_VALIDATOR.log',C/'FINAL_DELIVERED_VALIDATOR.log');write(C/'SHA256SUMS.txt',receipt['sha256']+'  sources_v35.zip\n');print('OFFICER_FULL_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
