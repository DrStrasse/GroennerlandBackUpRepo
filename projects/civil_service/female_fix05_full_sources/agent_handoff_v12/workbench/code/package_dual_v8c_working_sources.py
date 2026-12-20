"""Package standalone full sources of actual dual V8c rework, explicitly WORKING.
No final release/native claim, no dependency on earlier archives for compiling inputs.
"""
from pathlib import Path
import sys,json,hashlib,zipfile,shutil,subprocess,os
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';O=R/'publication_dual_v8c';O.mkdir(exist_ok=True)
NAME='CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_DUAL_HEADWEAR_SCALPS_V8C_SOURCES_WORKING.zip'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,t):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_text(t)
def cp(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():dst.unlink()
 shutil.copy2(src,dst)
assert json.loads((P/'DUAL_V8C_PUBLICATION_RECONSTRUCTION.json').read_text())['all_174_previous_geometry_sha256_match']
for r in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']:assert sha(K/r['file'])==r['sha256']
# Inherited review and QA stay available only as clearly named history, never current evidence.
for old,new in [(K/'review/fix05',K/'review/history_published_FIX05_before_dual_headwear'),(K/'qa_reports/fix05',K/'qa_reports/history_published_FIX05_before_dual_headwear')]:
 if old.exists():assert not new.exists();old.rename(new)
qa=K/'qa_reports/dual_headwear_scalps_v8c';qa.mkdir(parents=True,exist_ok=True)
reports=['DUAL_V8C_PUBLICATION_RECONSTRUCTION.json','FINAL_SOURCE_PREFLIGHT.json','SCALP_ADDITION_USER_APPROVAL.json','SCALP_WORKING_INPUTS.json','REMOVABLE_SCALPS_BUILD.json','REMOVABLE_SCALPS_INSTALL.json','REMOVABLE_SCALPS_STATUS.json','REMOVABLE_SCALPS_SEAM_POSE_DIAGNOSTIC.json','HEADWEAR_DUAL_V8_VISUAL_REVIEW_STATUS.json','HEADWEAR_DUAL_V8_CURRENT_GEOMETRY_MANIFEST.json','HEADWEAR_DUAL_SINGLEPASS_FIT.json','HEADWEAR_DUAL_V8_VISUAL_PATCHES.json','HEADWEAR_DUAL_V8C_REAR_SEATING.json','HEADWEAR_DUAL_SUBDIVIDED_HAIR_FIT.json','HEADWEAR_DUAL_INSTALL.json','HEADWEAR_DUAL_V8C_BASE_ACCESSORIES.json','HEADWEAR_DUAL_V8C_HAIR_ACCESSORIES.json','USER_ACCEPTED_BELTS_LOCK.json']
for name in reports:cp(P/name,qa/name)
put(qa/'README.md','# Current dual V8c source checks\n\nThese are source diagnostics, not final visual/native acceptance. The 174-input geometry fingerprint manifest exactly matches the prior individually reviewed V8c build. Source preflight passes66QC and55 distinct17-rank families. Glasses/Headset surface tests have66 rows per hat role and zero accessory overlaps. This does NOT mean scalp/hair has zero contacts. Read HEADWEAR_DUAL_V8_VISUAL_REVIEW_STATUS.json for remaining03/04/Hawke issues. Rank-motion failures are preserved in ../history_published_FIX05_before_dual_headwear/RANK_REPRESENTATIVE_MOTION_AUDIT.json.\n')
for role in ['BASE','HAIR']:
 a=json.loads((P/f'HEADWEAR_DUAL_V8C_{role}_ACCESSORIES.json').read_text());assert len(a)==66 and all(x['surface_overlap_candidates']==0 for r in a for x in r['accessories'])
# Copy only non-network, non-publishing source geometry/reference tools.
tools=['fit_headwear_dual.py','rebuild_dual_headwear_singlepass.py','patch_v8_visual_findings.py','patch_v8c_rear_seating.py','refit_subdivided_hair_copies.py','build_removable_scalps.py','audit_removable_scalp_seams.py','diagnostic_poses.py','audit_final_headwear_accessories.py','render_headwear_dual.py','render_removable_scalps.py','compose_dual_review_sheets.py','preflight_dual_sources.py']
for name in tools:cp(P/name,K/'tools/fix05_dual_rework_reference'/name)
put(K/'tools/fix05_dual_rework_reference/README.md','# Workbench reference scripts, not a portable one-click builder\n\nFull editable SMD/QC/VMT/VTF inputs are included separately in modelsrc/ and addon/materials/. Compile inputs do not require these scripts, downloads or earlier archives. These scripts document the fitting workflow and reference the original workbench layout /var/tmp/gr_female_fix05 and immutable FIX04 baseline; adapt paths if re-running. Publishing/authentication/credential helpers are intentionally excluded.\n')
rev=K/'review/dual_headwear_scalps_v8c';rev.mkdir(parents=True,exist_ok=True)
for p in sorted((R/'scalp_review_v5').glob('*.png')):
 im=Image.open(p).convert('RGB');im.save(rev/(p.stem+'.jpg'),quality=90,optimize=True)
put(rev/'README.md','# Current removable scalp source previews\n\nHawke and Wraith, four identical-camera directions. Columns: original native head with missing cranium / same original head plus removable scalp / original unedited hairstyle. Source Blender previews; eyes/hair shaders are approximations and no face textures were edited. These are NOT game screenshots or full headwear acceptance. The prior source head-turn/tilt review and all11+7 headwear reviews are recorded in the current per-owner QA status. Old published91-page PDF is retained ONLY under ../history_published_FIX05_before_dual_headwear and does not represent these new hats.\n')
oldread=(K/'README.md').read_text();oldlimits=(K/'KNOWN_LIMITATIONS.md').read_text();cp(K/'README.md',K/'docs/history/README_published_FIX05_before_dual.md');cp(K/'KNOWN_LIMITATIONS.md',K/'docs/history/KNOWN_LIMITATIONS_published_FIX05_before_dual.md')
readme='''# Женские модели FIX05 — раздельные головные уборы и съёмные скальпы, V8c

**Полные редактируемые исходники. РАБОЧАЯ ВЕРСИЯ, НЕ ФИНАЛЬНАЯ ПРИЁМКА.**

11 персонажей × 6 ведомств = 66 самостоятельных QC: FG, ORPO, Gestapo, Komitet, Army, Party. Это полный отдельный архив SMD/QC/VMT/VTF и метаданных, не патч и не скомпилированный аддон. Старые архивы не нужны для получения входных файлов компиляции. Мужчины, FIX04 и киборги не изменялись.

## Новое по сравнению с опубликованной версией88e5269
- Реально продублированы меши каждого головного убора, а не только причёски:198 дополнительных файлов *_hair.smd для66QC. Оригиналы подобраны под родную голову без внешней причёски либо со встроенными волосами; копии — под внешние волосы. Пропорции переработаны от неизбыточно растянутого FIX04 с индивидуальными профилями11 владельцев.
- Состояния `headwear`:0 — нет,1 — фуражка,2 — кепи,3 — берет;4/5/6 — настоящие отдельные копии соответствующих уборов под волосы.
- Для7 владельцев с внешними волосами Hair4/5/6 — подогнанные копии причёски, с дополнительной сеткой в области контакта и интерполяцией UV/весов. Исходные Hair0..3 не менялись. Для06/07/Rochelle/Zoey встроенные волосы сохранены, вымышленные внешние причёски не добавлялись.
- Для Hawke/Wraith по отдельному согласию добавлены съёмные скальпы с собственными материалами: **Hair7 — полная голова без внешних волос**,12QC. Исходные голова, лицо, причёски и их текстуры не редактировались. Старые пустые состояния оставлены как наследие: для полной головы без волос выбирайте новые пресеты с Hair7, а не старую пустую голову.
- Принятые пользователем66 ремней сохранены побайтно; родные кобуры A/B/C не изменялись.
- Пересчитаны каталоги, BODYGROUPS, пресеты, совместимость и числовые множители. Сохранён порядок групп. **Старые числовые body-сохранения несовместимы**: используйте `FIX05_PRESETS.json`, `FIX05_BODY_MIGRATION.json` и `FIX05_PUBLISHED_CANDIDATE_BODY_MIGRATION.json`.

## Что не завершено — не путать с готовым релизом
1. На боковине берета03 остаётся маленький участок пересечения с исходной головой/волосами.
2. У04 и Hawke ещё требуют точечной доработки переходы копий волос у задней кромки кепи/берета. Небольшие кромочные выходы01 и другие детали требуют финальной проверки материалов/игры.
3. Финальная визуальная проверка Party для V8c и полный набор поз для всех сочетаний ещё не закрыты.
4. Проверка погон в движении остаётся **FAILED**; эти ошибки не исправлялись в данной публикации. Модификация звёзд09–12 из подлинного ранга07 того же проекта остаётся раскрытым, не утверждённым ранее изменением.
5. StudioMDL/GMod **NOT RUN**. Максимум48 используемых материалов превышает старый лимит32; совместимость целевого компилятора не подтверждена. Нет утверждения об успешной сборке или готовности к игре.

## Проверки
-66QC: локальные SMD/VTA/материалы и состояния согласованы;55 семейств имеют17 различных рангов;2835 защищённых исходных файлов проверены.
- Для обоих комплектов уборов проверены очки и все варианты Headset:66 строк на комплект, пересечений с аксессуарами0. Это не означает отсутствие контактов с головой/волосами и не заменяет игровую проверку.
- Съёмные скальпы проверялись с четырёх направлений и при повороте/наклоне головы на исходном скелете. Численная диагностика шва в6 исходных позах на владельца: максимальное расхождение менее0.000005SU. Нативные анимации и flex не приняты.
- Все174 входных меша головных уборов/копий волос точно совпали по SHA256 с ранее просмотренной V8c после восстановления рабочей среды.

## Где что находится
- `modelsrc/` — все66QC, редактируемые SMD и связанные входные файлы.
- `addon/materials/` — материалы/текстуры, включая отдельные скальпы.
- `MODELS.json`, `BODYGROUPS_ALL.csv`, `FIX05_PRESETS.json` — актуальная структура и выбор состояний.
- `qa_reports/dual_headwear_scalps_v8c/` — актуальные отчёты и честный статус по каждому владельцу.
- `review/dual_headwear_scalps_v8c/` — текущие изображения съёмных скальпов.
- Каталоги `history_*` и `docs/history/` — исторические материалы; старый PDF не является доказательством приёмки новых уборов.
- `tools/fix05_dual_rework_reference/` — справочные скрипты рабочего окружения, не обещание переносимого one-click генератора.

Проверка целостности без сети: `python verify_sources.py`. Она не запускает компилятор или игру.
'''
put(K/'README.md',readme)
limits='''# Текущие ограничения V8c / current limitations

WORKING SOURCE SNAPSHOT. FINAL VISUAL RELEASE ACCEPTANCE: FALSE. NATIVE COMPILATION/GAME ACCEPTANCE: NOT_RUN.

Актуальные открытые проблемы03/04/Hawke, Party/позы и пояснения по состояниям приведены в README.md и qa_reports/dual_headwear_scalps_v8c/HEADWEAR_DUAL_V8_VISUAL_REVIEW_STATUS.json. Не интерпретировать эту публикацию как заявление о завершённой подгонке всех головных уборов.

Rank motion remains FAILED; original detailed report retained at qa_reports/history_published_FIX05_before_dual_headwear/RANK_REPRESENTATIVE_MOTION_AUDIT.json. Rank09–12 star-template restoration remains disclosed/unapproved as in previous snapshot. Native StudioMDL/GMod not run; max48 materials, old32-slot compatibility not established. Existing compiler scripts/generator convenience tooling have not been certified as portable one-click builds.

Accepted waist belts are unchanged SHA256 for all66 QC. Owner holsters A/B/C, heads/faces, original Hair0..3/integrated hair, cloth collar/Ribbons, protected pants and bands unchanged. Army has no armband.

Legacy blank Hair states remain as historical states on Hawke/Wraith and still expose the original incomplete native cranium: use new complete-bare Hair7 presets. Separate scalp is never combined with external Hair. Pre-existing dark Wraith face/neck atlas areas and unsupported eye/hair shaders in Blender were not silently repainted.

All review PDFs/images and QA under history_* predate this rework. Any old acceptance wording in those historical documents is superseded by current README/NATIVE_ACCEPTANCE and current per-owner status.
'''
put(K/'KNOWN_LIMITATIONS.md',limits)
na={'artifact_type':'FULL_EDITABLE_SOURCE_WORKING_SNAPSHOT','revision':'FIX05_DUAL_HEADWEAR_SCALPS_V8C','final_release_accepted':False,'headwear_visual_accepted':False,'rank_motion_accepted':False,'rank_motion_status':'FAILED_UNCHANGED_FROM_PREVIOUS_PUBLICATION','StudioMDL':'NOT_RUN','GMod':'NOT_RUN','source_preflight':'PASS_66_QC_55_DISTINCT_RANK_FAMILIES_MAX48_MATERIALS','accepted_belts_all66_unchanged':True,'known_limitations':'KNOWN_LIMITATIONS.md','current_per_owner_status':'qa_reports/dual_headwear_scalps_v8c/HEADWEAR_DUAL_V8_VISUAL_REVIEW_STATUS.json'}
put(K/'NATIVE_ACCEPTANCE.json',json.dumps(na,indent=2));put(K/'COMPILE_DRY_RUN.txt','NOT RUN: StudioMDL and GMod not tested. Source structure preflight only. Maximum48 material slots; target compiler compatibility not established. See README.md and NATIVE_ACCEPTANCE.json.\n')
pre=json.loads((P/'FINAL_SOURCE_PREFLIGHT.json').read_text());pre.update(overall_release_acceptance=False,native_acceptance=False,headwear_visual_acceptance=False,rank_motion_acceptance='FAILED_UNCHANGED',revision='DUAL_HEADWEAR_SCALPS_V8C');put(K/'PACKAGE_PREFLIGHT.json',json.dumps(pre,indent=2));put(K/'qa_reports/PACKAGE_PREFLIGHT.json',json.dumps(pre,indent=2))
cp(P/'verify_sources.py',K/'verify_sources.py')
# Root delivery receipt refers to this exact package family, with external ZIP hash
# supplied separately after compression to avoid a self-referential archive hash.
inside={'archive':NAME,'kind':'FULL_STANDALONE_EDITABLE_SOURCE_WORKING_NOT_FINAL','source_revision':'DUAL_HEADWEAR_SCALPS_V8C','sha256_receipt':'External DELIVERY_RECEIPT_DUAL_V8C.json accompanying ZIP','supersedes_source_snapshot_commit':'88e526936eefaeaa80762a15493addb528401e80','native_acceptance':False,'headwear_visual_acceptance':False,'rank_motion_status':'FAILED'};put(K/'DELIVERY_RECEIPT.json',json.dumps(inside,indent=2))
# Explicitly mark every inherited historical section.
for folder in [K/'review/history_published_FIX05_before_dual_headwear',K/'qa_reports/history_published_FIX05_before_dual_headwear']:
 put(folder/'SUPERSEDED_BY_DUAL_V8C.md','# Historical pre-dual FIX05 publication\nThis material is retained as history only. It is NOT current headwear/scalp acceptance. See root README and qa_reports/dual_headwear_scalps_v8c.\n')
allfiles=sorted(p for p in K.rglob('*') if p.is_file() and p!=K/'FILES_SHA256.json');rows=[]
for p in allfiles:
 rel=p.relative_to(K);assert not any(x in ['.git','.ssh','.gr-github-auth','.env','node_modules'] for x in rel.parts),rel
 assert p.suffix.lower() not in ['.pem','.key'],rel
 rows.append({'file':rel.as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
put(K/'FILES_SHA256.json',json.dumps({'revision':'DUAL_HEADWEAR_SCALPS_V8C_WORKING_NOT_FINAL','files':rows},indent=2));print('MANIFEST_CREATED',len(rows),flush=True)
subprocess.run([sys.executable,str(K/'verify_sources.py')],check=True)
archive=O/NAME;tmp=archive.with_suffix('.partial');members=sorted(p for p in K.rglob('*') if p.is_file())
with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
 for p in members:z.write(p,p.relative_to(K).as_posix())
print('ZIP_WRITTEN_VERIFYING_EVERY_MEMBER',len(members),flush=True)
with zipfile.ZipFile(tmp) as z:
 names=z.namelist();assert len(names)==len(set(names))==len(members)
 for row in rows:
  h=hashlib.sha256();size=0
  with z.open(row['file']) as f:
   while c:=f.read(1048576):h.update(c);size+=len(c)
  assert h.hexdigest()==row['sha256'] and size==row['bytes'],row['file']
 assert z.read('FILES_SHA256.json')==(K/'FILES_SHA256.json').read_bytes()
tmp.rename(archive)
receipt={'archive':NAME,'transient_archive_path':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive),'members':len(members),'manifest_files':len(rows),'duplicate_members':0,'all_source_member_hashes_verified':True,'complete_standalone_editable_sources':True,'accepted_belts_66_sha256_unchanged':True,'source_preflight_pass':True,'all_174_reviewed_input_meshes_sha256_match':True,'headwear_visual_accepted':False,'rank_motion_accepted':False,'native_acceptance':False,'artifact_label':'WORKING_SOURCE_SNAPSHOT_NOT_FINAL'}
(P/'DELIVERY_RECEIPT_DUAL_V8C.json').write_text(json.dumps(receipt,indent=2));cp(P/'DELIVERY_RECEIPT_DUAL_V8C.json',O/'DELIVERY_RECEIPT_DUAL_V8C.json')
for n in ['README.md','KNOWN_LIMITATIONS.md','NATIVE_ACCEPTANCE.json','FILES_SHA256.json','PACKAGE_PREFLIGHT.json','verify_sources.py']:cp(K/n,O/n)
cp(P/'HEADWEAR_DUAL_V8_VISUAL_REVIEW_STATUS.json',O/'HEADWEAR_DUAL_V8_VISUAL_REVIEW_STATUS.json')
print('FULL_DUAL_V8C_WORKING_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
