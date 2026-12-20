"""Full standalone women FIX05 sources, current Wraith-only V11 update.
No mesh/art changes during packaging; all old source bytes verified outside metadata.
"""
from pathlib import Path
import sys,json,hashlib,zipfile,subprocess
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';I=R/'wraith_short_crop_v11';O=R/'publication_wraith_v11';O.mkdir(exist_ok=True);REV='FIX05_WRAITH_SHORT_CROP_V11_WORKING_NOT_FINAL';BASE='0c44005207d101de1de6a559f5b7bbd6c4be337c';NAME='CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_WRAITH_SHORT_CROP_V11_FULL_SOURCES_WORKING.zip'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def cp(a,b):put(b,a.read_bytes())
def js(p,x):put(p,json.dumps(x,ensure_ascii=False,indent=2))
assert json.loads((K/'FILES_SHA256.json').read_text())['revision']=='WRAITH_SHORT_CROP_V11_LOCAL_NOT_FINAL_NOT_PUBLISHED','Requires exact local V11, not already repackaged sources'
subprocess.run([sys.executable,str(K/'verify_sources.py')],check=True);before={r['file']:r['sha256'] for r in json.loads((K/'FILES_SHA256.json').read_text())['files']}
for row in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']:assert sha(K/row['file'])==row['sha256']
metadata=['README.md','KNOWN_LIMITATIONS.md','NATIVE_ACCEPTANCE.json','COMPILE_DRY_RUN.txt','PACKAGE_PREFLIGHT.json','DELIVERY_RECEIPT.json','WRAITH_V11_LOCAL_SCOPE.json','WRAITH_SHORT_CROP_V11_LOCAL.md'];history=K/'docs/history/published_v10_and_local_v11_before_publication'
for name in metadata:
 if (K/name).is_file():cp(K/name,history/name)
put(history/'README_HISTORY.md','# Historical metadata\nV10 publication and the local V11 build before the user requested GitHub publication. Root README and qa_reports/wraith_short_crop_v11 supersede these status documents. NOT a new visual/native acceptance.\n')
Q=K/'qa_reports/wraith_short_crop_v11';Q.mkdir(parents=True,exist_ok=True)
for name in ['WRAITH_V11_USER_SCOPE.json','WRAITH_V11_COMPLETION_RECEIPT.json','WRAITH_V11_INSTALL.json','WRAITH_V11_MESH_BUILD.json','WRAITH_V11_SOURCE_AUDIT.json','WRAITH_V11_SURFACE_BUILD.json','WRAITH_V11_TEXTURE_BUILD.json','WRAITH_V11_ALL66_STRUCTURE.json','WRAITH_V11_EDITABLE_INPUTS.json','USER_ACCEPTED_BELTS_LOCK.json']:cp(P/name,Q/'build_provenance'/name)
put(Q/'build_provenance/README.md','# Local build-time provenance\nNOT_PUBLISHED and TRIAL statuses in these records describe the local build event before this publication request. They are not current publication status and are not human visual acceptance. Final selected mesh has11537 triangles with1320 short strand bundles; discarded flat-cap and native-fringe/alpha-chip trials are NOT installed or published as the current result.\n')
put(K/'qa_reports/short_hair_v10/SUPERSEDED_FOR_WRAITH_BY_V11.md','# Wraith superseded by V11\nV10 Hawke geometry is preserved. Wraith V10 hair/mesh counts and its review are historical, not the current short-crop mesh. Use ../wraith_short_crop_v11 for current Wraith evidence. Older rank-motion and native-acceptance blockers remain open.\n')
review=K/'review/wraith_short_crop_v11';review.mkdir(parents=True,exist_ok=True)
for name in ['WRAITH_SHORT_CROP_V11_REVIEW.jpg','WRAITH_SHORT_CROP_V11_REVIEW.pdf']:cp(P/name,review/name)
views=[]
for root,folder in [(R/'wraith_v11d_final_review','head_views'),(R/'wraith_v11d_beauty','on_original_uniform'),(R/'wraith_v11d_hat_1','peaked'),(R/'wraith_v11d_hat_2','cap'),(R/'wraith_v11d_hat_3','beret'),(R/'wraith_v11d_head_turn','head_turn'),(R/'wraith_v11d_head_tilt','head_tilt')]:
 for src in sorted(root.glob('*.png')):
  dst=review/folder/(src.stem+'.jpg');dst.parent.mkdir(parents=True,exist_ok=True);Image.open(src).convert('RGB').save(dst,quality=91,subsampling=0);views.append(dst.relative_to(review).as_posix())
assert len(views)==14,len(views)
put(review/'README.md','# Current Wraith V11 review\nFive-page PDF and main JPG;14 individual actual model renders. Head comparisons show rejected V10 on the LEFT and new V11 on the RIGHT, using the same original face and lighting. Original-uniform/collar portraits show the actual garment mesh, not a retouched screenshot. FG hat seating and head-turn/tilt are source-skeleton diagnostics, NOT gameplay footage.\n\nThe renderer now approximates the ORIGINAL EyeRefract blue iris from the ORIGINAL native texture and QC eye centres for both versions. Earlier Blender previews incorrectly showed white eyes. No native eye/face/head texture, geometry or original eye UV asset was edited. Full native eye shader and game/flex behaviour are untested.\n\nThe new hair texture uses a separate generated fibre-material swatch plus processing. Faces were not generated or beautified. Wraith original face/neck atlas features remain unchanged. Hawke and every source hat remain unchanged. V10 review elsewhere is history for Wraith, not the current hairstyle.\n')
# Preserve editable art source and procedural support alongside ready-to-use SMD/VMT/VTF.
cp(R/'wraith_v11_art/short_blond_fibre_albedo.webp',K/'texture_sources/female_wraith/v11_art/short_blond_fibre_albedo.webp');put(K/'texture_sources/female_wraith/v11_art/README.md','# New hair material source\nGenerated neutral short-blonde-fibre material swatch, no head/face image. Lossless WebP decoded RGB was verified identical to the original generated PNG. Processed PNG masters are ../short_crop_v11_diffuse.png and ../short_crop_v11_normal.png. This is not an original face/eye material and does not replace those files.\n')
ref=K/'tools/wraith_v11_reference'
for name in ['build_wraith_v11_crop_surface.py','texture_wraith_v11_short_crop.py','finalize_wraith_v11_crop_mesh.py','render_wraith_v11_crop.py','audit_wraith_v11_crop.py','compose_wraith_v11_review.py','check_wraith_v11_structure.py','diagnostic_poses.py','render_headwear_dual.py']:cp(P/name,ref/name)
for name in ['crop_surface_v11.npz','crop_alpha_support_v11.npz','cranial_closure_v11.smd']:cp(I/name,ref/'support'/name)
put(ref/'README.md','# Actual Wraith V11 development scripts\nSelected pipeline: build_wraith_v11_crop_surface -> texture_wraith_v11_short_crop -> finalize_wraith_v11_crop_mesh. Final generator adds1320 actual short tapered strand bundles, including120 extra crown bundles. Native faces, eyes and original hairstyles are read-only.\n\nThese reference scripts retain environment-specific paths and neighbouring helper dependencies, including the immutable published V10 starting geometry. They are NOT certified portable one-click generators. Procedural surface/alpha/closure support is retained under support; art source under texture_sources/female_wraith/v11_art.\n\nThe archive already contains all final SMD/QC/VTA/VMT/VTF and editable PNG masters for all66 models; no older archive is required to obtain compilation inputs. For a portable offline PNG-to-VTF export use ../wraith_v11/rebuild_texture_masters.py.\n')
portable=K/'tools/wraith_v11';portable.mkdir(parents=True,exist_ok=True);mapping=[]
for suffix,kind,normal in [('', 'diffuse',False),('_n','normal',True)]:
 rel=f'addon/materials/models/gr/female_fix05/wraith_short_crop_v11/female_wraith_v11_short_crop{suffix}.vtf';mapping.append({'png':f'texture_sources/female_wraith/short_crop_v11_{kind}.png','vtf':rel,'normal':normal,'original_working_sha256':sha(K/rel)})
js(portable/'TEXTURE_MASTER_MAPPING.json',mapping);oldtool=(K/'tools/short_hair_v10/rebuild_texture_masters.py').read_text();put(portable/'rebuild_texture_masters.py',oldtool.replace('V10 PNG-master','Wraith V11 PNG-master'));put(portable/'requirements.txt','numpy\nPillow\n');put(portable/'README.md','# Wraith V11 editable texture export\nPython3.11+ with NumPy/Pillow. From the source root: `python tools/wraith_v11/rebuild_texture_masters.py --verify-only`. Default export without --verify-only supports intentional PNG edits; refresh your integrity manifest afterwards. Original working PNG->VTF output was checked byte-for-byte, without model compilation or network access. Existing Hawke/V10 exporter remains unchanged.\n')
subprocess.run([sys.executable,str(portable/'rebuild_texture_masters.py'),'--verify-only'],check=True);subprocess.run([sys.executable,str(P/'check_wraith_v11_structure.py')],check=True);structure=json.loads((P/'WRAITH_V11_ALL66_STRUCTURE.json').read_text());js(Q/'CURRENT_ALL66_STRUCTURE.json',structure)
readme='''# Женские модели FIX05 — полные исходники, Wraith short crop V11

**Полный рабочий снимок. Не финальная визуальная или игровая приёмка.**

11 персонажей ×6 ведомств =66 самостоятельных QC: FG, ORPO, Gestapo, Komitet, Army, Party. Все SMD/QC/VTA/VMT/VTF, каталоги, редактируемые PNG-мастера и материалы включены. Это **не патч** и **не скомпилированный аддон**. Для получения всех входных файлов моделей предыдущие архивы не нужны.

## Новое после0c440052 (V10)
Последняя переделка затрагивает **только съёмную короткую базу Wraith, Hair7**. Пользователь отклонил её прежний внешний вид. Запрос публикации не означает финальную приёмку всей модели или FIX05.

- Убран тяжёлый длинный зачёс/пробор. Более компактная макушка, короткие пряди вперёд и неглубокая линия затылка без прежнего острого выступа.
- **11537 треугольников**:1935 закрывающая подложка +3002 тонкая база +6600 геометрия1320 коротких пучков/прядей. Геометрии больше, чем у Wraith V10 (6114): приоритет отдан видимым коротким прядям, а не предельному упрощению. Производительность в игре не проверена.
- Один собственный материал; diffuse2048×1024, normal1024×512. Новые PNG-мастера и исходная сгенерированная фактура волокон находятся в `texture_sources/female_wraith/`.
- **Hawke остаётся V10 без изменений.** Родные головы/лица/глаза, исходные причёски Hair0–6, все меши уборов и отдельные копии под внешние волосы, кобуры, повязки, другие персонажи, FIX04 и мужчины не менялись.66 принятых ремней повторно проверены SHA256. Референсы01/02/04/06/07 не редактировались.
- Нет новых состояний или числовых body-множителей по сравнению с V10. Обновлены только подписи Wraith Hair7 и путь её собственного материала.

## Состояния и совместимость
`headwear`:0 — без убора;1/2/3 — базовые фуражка/кепи/берет;4/5/6 — реальные отдельные копии под внешние волосы. Эти комплекты не подменены дубликатами причёсок.

**Hair7 Wraith — новая короткая база V11, Hair7 Hawke — сохранённая короткая база V10. Это не отклонённые гладкие лысые скальпы.** Имя `fix05_bare_scalp.smd` оставлено исторически ради структуры. База не совмещается с внешней причёской. Унаследованные пустые Hair-состояния остаются наследием и не заменяют полную голову Hair7.

Старые числовые body-сохранения FIX04/ранних FIX05 всё ещё несовместимы с ранее изменёнными количествами групп. Между V10 и V11 новых изменений body-счётчиков нет. Используйте каталоги и миграции из архива.

## Проверки / открытые вопросы
- Все66 QC: входные пути, материалы и фактические состояния согласованы. Максимум48 материальных слотов на полную модель; совместимость целевого компилятора со старым лимитом32 **не подтверждена**.
- Перед упаковкой5108 опубликованных файлов, не входящих в разрешённые9 изменений Wraith/каталогов, совпали SHA256; при упаковке меши/текстуры/мастера не менялись. Все файлы Hawke и66 принятых ремней сохранены.
- Шов Wraith:129 выборок,6 исходных скелетных поз, максимум ошибки LBS ~7.05e-8 SU. Нулевые/дублированные треугольники не обнаружены. Это не доказательство корректности native flex или всех игровых анимаций.
- Текущий PDF5 страниц и14 отдельных видов:4 сравнения V10/V11,2 портрета на исходной форме,6 видов посадки FG-уборов и2 диагностических поворота/наклона головы.
- **StudioMDL/GMod/native flex: NOT RUN.** Общие проблемы берета03, кромок внешних волос04/Hawke, проверки Party/всех сочетаний всей коллекции остаются открыты. Погоны в движении остаются **FAILED**. Раскрытое восстановление звёзд09–12 из ранга07 не получило новой приёмки.

## Важно о глазах и изображениях
В Blender теперь упрощённо показана **родная синяя радужка EyeRefract**, по исходной текстуре и центрам глаз из исходного QC, одинаково для старой и новой причёски. Раньше предпросмотр показывал белые глаза. **Файлы глаз/лица/головы и их исходные UV не редактировались.** Это улучшение только рендера, не заявление о полном воспроизведении игрового шейдера. Исходные особенности шеи/лица Wraith сохранены, не ретушировались. Изображения — рендеры изменённого меша, не перерисованные скриншоты и не запись GMod.

## Где что находится
- `modelsrc/`, `addon/materials/`: полные66 моделей и материалы, включая новую Wraith и неизменённую Hawke V10.
- `texture_sources/female_wraith/short_crop_v11_*.png`: новые редактируемые мастера; `v11_art/`: исходная фактура волокон.
- `review/wraith_short_crop_v11/`: актуальный лист, PDF5 страниц и14 отдельных видов.
- `qa_reports/wraith_short_crop_v11/`: текущий статус и доказательства; `build_provenance/`: исходные локальные записи ДО запроса публикации, включая прежние NOT_PUBLISHED/TRIAL статусы как историю.
- `tools/wraith_v11/`: автономный проверенный PNG→VTF экспортёр. `tools/wraith_v11_reference/`: реальные зависимые от среды скрипты и поддерживающие данные, не обещание one-click генератора.
- V10/V9/V8c review/QA и `docs/history/`: история для Wraith, не текущий внешний вид. Hawke V10 при этом сохранена.

Целостность: `python verify_sources.py` (Python3.11+). Текстуры: `python tools/wraith_v11/rebuild_texture_masters.py --verify-only` (NumPy/Pillow). Команды автономны и не запускают игровой компилятор.
''';put(K/'README.md',readme)
status={'artifact_type':'FULL_STANDALONE_EDITABLE_SOURCE_WORKING_SNAPSHOT','revision':REV,'previous_publication':BASE,'current_update_model':'female_wraith','Hawke':'V10_GEOMETRY_AND_MATERIALS_UNCHANGED','final_release_accepted':False,'hairstyle_user_visual_accepted':False,'rank_motion_status':'FAILED_UNCHANGED','StudioMDL':'NOT_RUN','GMod':'NOT_RUN','native_flex':'NOT_RUN','max_material_slots':48,'old_32_slot_compiler_compatibility':'UNVERIFIED','accepted_belts_all66_unchanged':True,'bodygroup_counts_and_numeric_multipliers_changed_since_V10':False,'review':'review/wraith_short_crop_v11/WRAITH_SHORT_CROP_V11_REVIEW.pdf','current_QA':'qa_reports/wraith_short_crop_v11','publication_status':'See external GITHUB_PUBLICATION_WRAITH_V11.json beside ZIP; publication is not native or visual acceptance'}
js(K/'NATIVE_ACCEPTANCE.json',status);js(K/'WRAITH_V11_LOCAL_SCOPE.json',status);js(Q/'CURRENT_SNAPSHOT_STATUS.json',status);put(K/'WRAITH_SHORT_CROP_V11_LOCAL.md','# Wraith V11 source snapshot\nThis historically named local note is superseded by the root README and qa_reports/wraith_short_crop_v11/CURRENT_SNAPSHOT_STATUS.json. Local build records are retained under build_provenance. Current publication status is the external GITHUB_PUBLICATION_WRAITH_V11.json beside the complete ZIP. No final visual/native acceptance is implied.\n')
put(K/'KNOWN_LIMITATIONS.md','''# Current limitations — women FIX05 / Wraith V11

FULL WORKING EDITABLE SOURCE SNAPSHOT. Final visual acceptance: FALSE. StudioMDL/GMod/native flex: NOT_RUN. Performance and full native animation collision tests: NOT_RUN.

Only Wraith Hair7 was rebuilt after V10, with11537 triangles including1320 real short strand bundles. This is more geometry than V10, intentionally prioritizing hairstyle over maximal simplification. Hawke V10 and all other original character/hat/belt/holster/band files are unchanged. The existing Wraith neck/face atlas geometry was not cosmetically repainted. Eye display is an approximation of the original EyeRefract material in Blender only; source face/eyes were not edited.

All prior collection-wide blockers remain open:03 beret contact,04/Hawke external-hair rim details, remaining owner-by-owner headwear/Party/all-combination pose checks, rank motion FAILED. Rank09–12 restoration from the actual rank07 template remains disclosed/unapproved. Max48 material slots; compatibility with the old32-slot compiler limit is UNVERIFIED.

Hair7 Wraith means V11 short crop, not bald scalp. Hair7 Hawke remains V10. Old filenames/blank Hair states/preset names are retained as legacy metadata. No extra numeric body incompatibility since V10; earlier FIX04/early FIX05 numeric save incompatibility remains.

Local NOT_PUBLISHED/TRIAL receipts are historical build events before publication request; root README/current status and the external GitHub receipt supersede their publication wording. Neither publication nor analytic source QA equals final visual/game acceptance.
''');put(K/'COMPILE_DRY_RUN.txt','NOT RUN: StudioMDL / GMod / native flex / game performance. Source integrity, all66 structure, PNG-to-VTF and six analytic Wraith seam poses only. Max48 material slots; old compiler compatibility unverified.\n')
pre=json.loads((K/'PACKAGE_PREFLIGHT.json').read_text());pre.update(revision=REV,latest_all66_structure=structure,rank_geometry_recheck='Previously verified rank fingerprints; rank source bytes unchanged in V11',rank_motion_acceptance='FAILED_UNCHANGED',native_acceptance=False,overall_release_acceptance=False,headwear_visual_acceptance=False);js(K/'PACKAGE_PREFLIGHT.json',pre);js(K/'qa_reports/PACKAGE_PREFLIGHT.json',pre);js(Q/'PACKAGE_PREFLIGHT.json',pre)
inside={'archive':NAME,'revision':REV,'kind':'FULL_STANDALONE_EDITABLE_SOURCES_WORKING_NOT_FINAL','previous_publication':BASE,'external_hash_receipt':'DELIVERY_RECEIPT_WRAITH_V11.json beside ZIP','external_publication_receipt':'GITHUB_PUBLICATION_WRAITH_V11.json beside ZIP','native_acceptance':False,'user_visual_acceptance':False};js(K/'DELIVERY_RECEIPT.json',inside)
allowed=set(metadata+['qa_reports/PACKAGE_PREFLIGHT.json'])
for rel,h in before.items():
 if rel not in allowed:assert sha(K/rel)==h,('SOURCE_DRIFT_DURING_PACKAGING',rel)
for r in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']:assert sha(K/r['file'])==r['sha256']
rows=[]
for p in sorted(K.rglob('*')):
 if not p.is_file() or p==K/'FILES_SHA256.json':continue
 rel=p.relative_to(K);assert not any(x in ['.git','.ssh','.gr-github-auth','.env','node_modules'] for x in rel.parts);assert p.suffix.lower() not in ['.pem','.key']
 if p.suffix.lower() in ['.py','.json','.md','.txt','.sh','.ini','.cfg']:
  b=p.read_bytes();assert not any(t in b for t in [b'-----BEGIN OPENSSH PRIVATE KEY-----',b'-----BEGIN RSA PRIVATE KEY-----',b'github_pat_',b'__REDACTED_AUTH_DIRECTORY__/']),('SENSITIVE_TEXT',str(rel))
 rows.append({'file':rel.as_posix(),'bytes':p.stat().st_size,'sha256':sha(p)})
js(K/'FILES_SHA256.json',{'revision':REV,'files':rows});subprocess.run([sys.executable,str(K/'verify_sources.py')],check=True);print('WRAITH_V11_PUBLICATION_SOURCE_READY',len(rows),'manifest entries',flush=True)
a=O/NAME;tmp=a.with_suffix('.partial');assert not a.exists();members=sorted(p for p in K.rglob('*') if p.is_file())
with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
 for p in members:z.write(p,p.relative_to(K).as_posix())
print('WRAITH_V11_ZIP_WRITTEN_VERIFYING_ALL_MEMBERS',len(members),flush=True)
with zipfile.ZipFile(tmp) as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(members)
 for row in rows:
  h=hashlib.sha256();n=0
  with z.open(row['file']) as f:
   while chunk:=f.read(1048576):h.update(chunk);n+=len(chunk)
  assert h.hexdigest()==row['sha256'] and n==row['bytes'],row['file']
 assert z.read('FILES_SHA256.json')==(K/'FILES_SHA256.json').read_bytes()
tmp.rename(a);receipt={'archive':NAME,'transient_archive_path':str(a),'bytes':a.stat().st_size,'sha256':sha(a),'members':len(members),'manifest_files':len(rows),'duplicate_members':0,'all_source_member_hashes_verified':True,'complete_standalone_editable_sources':True,'geometry_material_and_PNG_sources_unchanged_during_packaging':True,'Hawke_original_heads_eyes_hairstyles_hats_holsters_and_bands_unchanged':True,'accepted_belts_66_sha256_unchanged':True,'source_preflight_pass':True,'max_material_slots':48,'portable_PNG_VTF_exact_rebuilds_verified':2,'current_review_PDF_pages':5,'individual_final_review_views':14,'user_visual_acceptance':False,'native_acceptance':False,'rank_motion_status':'FAILED_UNCHANGED','artifact_label':'WORKING_SOURCE_SNAPSHOT_NOT_FINAL','source_parent_commit':BASE};js(P/'DELIVERY_RECEIPT_WRAITH_V11.json',receipt);cp(P/'DELIVERY_RECEIPT_WRAITH_V11.json',O/'DELIVERY_RECEIPT_WRAITH_V11.json')
for name in ['README.md','KNOWN_LIMITATIONS.md','NATIVE_ACCEPTANCE.json','FILES_SHA256.json','PACKAGE_PREFLIGHT.json','verify_sources.py']:cp(K/name,O/name)
print('WRAITH_V11_FULL_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
