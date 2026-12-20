"""Prepare a standalone full women FIX05 working-source publication, V10.
No geometry changes. Preserve historical publication, immutable heads/hair/belts/holsters.
"""
from pathlib import Path
import sys,json,hashlib,zipfile,subprocess,shutil,os
from PIL import Image
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';O=R/'publication_short_hair_v10';O.mkdir(exist_ok=True);NAME='CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_SHORT_HAIR_V10_FULL_SOURCES_WORKING.zip';REV='FIX05_SHORT_HAIR_V10_WORKING_NOT_FINAL';BASE='9db453fe8fd081ba97299338f5aee3564ca919cd'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def cp(src,dst):put(dst,src.read_bytes())
def js(p,obj):put(p,json.dumps(obj,ensure_ascii=False,indent=2))
assert json.loads((K/'FILES_SHA256.json').read_text())['revision']=='SHORT_BASE_V10_WORKING_NOT_FINAL_NOT_PUBLISHED','Requires current verified V10, not an older or already repackaged candidate'
subprocess.run([sys.executable,str(K/'verify_sources.py')],check=True)
before=json.loads((K/'FILES_SHA256.json').read_text())['files'];before_sha={r['file']:r['sha256'] for r in before};(O/'prepublication_source_manifest.json').write_text(json.dumps(before,indent=2));install=json.loads((P/'SHORT_BASE_V10_INSTALL.json').read_text());assert install['unchanged_published_files_SHA256_verified']==4960
for r in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']:assert sha(K/r['file'])==r['sha256']
# Preserve overwritten top-level status as explicitly historical documents, never silent edits.
history=K/'docs/history/published_9db453f_before_short_hair_v10';history.mkdir(parents=True,exist_ok=True)
metadata=['README.md','KNOWN_LIMITATIONS.md','NATIVE_ACCEPTANCE.json','COMPILE_DRY_RUN.txt','PACKAGE_PREFLIGHT.json','DELIVERY_RECEIPT.json']
for name in metadata:
 if (K/name).is_file():cp(K/name,history/name)
put(history/'README_HISTORY.md','# Historical V8c publication metadata\nThese documents describe commit9db453f before the local V9/V10 hair refinement. Root README and qa_reports/short_hair_v10 supersede them. They are not acceptance of the rejected smooth caps.\n')
Q=K/'qa_reports/short_hair_v10';Q.mkdir(parents=True,exist_ok=True)
cp(K/'SHORT_BASE_V10_WORKING_SCOPE.json',Q/'build_provenance/LOCAL_SCOPE_BEFORE_PUBLICATION_REQUEST.json')
reports=['SHORT_BASE_V10_USER_SCOPE.json','SHORT_BASE_V10_COMPLETION_RECEIPT.json','SHORT_BASE_V10_INSTALL.json','SHORT_BASE_V10_CONTINUOUS_MESH.json','SHORT_BASE_V10_CONTINUOUS_UV_BAKE.json','SHORT_BASE_V10_FINAL_GEOMETRY_AUDIT.json','SHORT_BASE_V10_FINE_FIBRE_FINISH.json','SHORT_BASE_V10_SEAM_POSE_DIAGNOSTIC.json','SHORT_BASE_V10_TEXTURE_BUILD.json','SHORT_BASE_V10_PERSISTENT_INPUTS.json','SHORT_BASE_V9_LOCAL_OWNER_HAT_FIT.json','USER_ACCEPTED_BELTS_LOCK.json']
for name in reports:cp(P/name,Q/'build_provenance'/name)
put(Q/'build_provenance/README.md','# Build-time provenance\nLocal-build receipts preserve their original NOT_PUBLISHED status as a historical event before the user requested publication. The current published artifact status is root README/NATIVE_ACCEPTANCE and the external GitHub publication receipt. Trial texture/QEM reports are provenance only; final selected geometry is SHORT_BASE_V10_CONTINUOUS_MESH and SHORT_BASE_V10_FINAL_GEOMETRY_AUDIT.\n')
put(K/'qa_reports/dual_headwear_scalps_v8c/SUPERSEDED_FOR_TWO_OWNERS_BY_V10.md','# Historical V8c checks\nHawke/Wraith scalp/base and native-role hats were changed after these reports. Do not apply their old mesh hashes or fit claims to the new two-owner geometry. Other nine owners and prior rank-motion limitations were not reworked in V10. Current two-owner evidence: ../short_hair_v10.\n')
review=K/'review/short_hair_v10';review.mkdir(parents=True,exist_ok=True)
for name in ['HAWKE_WRAITH_SHORT_HAIR_V10_REVIEW.jpg','HAWKE_WRAITH_SHORT_HAIR_V10_REVIEW.pdf']:cp(P/name,review/name)
views=[]
for root,folder,pattern in [(R/'short_base_v10_final_review','head_views','*.png'),(R/'short_base_v10_wire_clean','wire_views','*.png'),(R/'head_dual_review','hat_and_pose_views','short_base_v10_final_*.png')]:
 for src in sorted(root.glob(pattern)):
  dst=review/folder/(src.stem+'.jpg');dst.parent.mkdir(parents=True,exist_ok=True);Image.open(src).convert('RGB').save(dst,quality=91,subsampling=0);views.append(dst.relative_to(review).as_posix())
assert len(views)==42,len(views)
put(review/'README.md','# Current V10 review\nMain JPG shows NEW V10 only. PDF has11 pages: final views, source triangle-edge density, editable diffuse/normal masters, FG/Army/Party hat seating, head-turn/tilt diagnostics.\n\nThe8 development head views include V9 / V10 / original external hairstyle, left to right. They are material-development previews, not a controlled native-game benchmark; older renderer normal-map support differs. Geometry edge overlays are actual SMD edges. Hat views check seating, not native shader fidelity. White eyes and pre-existing Wraith face/neck atlas shapes are unchanged preview/native-source limitations, not new V10 edits. No image is a GMod screenshot.\n\nNo claim of final visual acceptance, complete rank-motion correctness, flex acceptance or compiler compatibility.\n')
# Local V9 visual checkpoint is useful history, not the current two-owner result.
for name in ['HAWKE_WRAITH_SHORT_BASE_V9_REVIEW.jpg','HAWKE_WRAITH_SHORT_BASE_V9_REVIEW.pdf']:cp(P/name,K/'review/history_local_v9_before_v10'/name)
put(K/'review/history_local_v9_before_v10/README.md','# Historical local V9\nRetained for provenance only. Superseded by review/short_hair_v10.\n')
# Include geometry/texture/render scripts, but NOT upload/auth/restore tooling.
tools=K/'tools/short_hair_v10_reference';scripts=['refine_short_base_v10_meshes.py','refine_short_base_v10_textures.py','short_base_v10_texture_seams.py','bake_short_base_v10_continuous_uv.py','build_short_base_v10_continuous_mesh.py','finish_short_base_v10_fibres.py','audit_short_base_v10_continuous_mesh.py','audit_short_base_v10_seams.py','render_short_base_v10.py','compose_short_base_v10_review.py','build_short_hair_bases_v9.py','prepare_short_base_hair_masks.py','fit_short_base_v9_owner_hats.py','render_headwear_dual.py','diagnostic_poses.py','fit_headwear_dual.py']
for name in scripts:cp(P/name,tools/name)
put(tools/'README.md','# Reference geometry and art-development scripts\nThese are the actual workspace scripts used for development. They intentionally retain environment-specific paths and neighbouring helper dependencies. They are NOT certified portable one-click regeneration tools. Some named V10b scripts generate intermediate inputs for the selected V10c pipeline, not the final installed hair sheet.\n\nSelected final pipeline: native-source texture preparation -> bake_short_base_v10_continuous_uv.py -> finish_short_base_v10_fibres.py -> build_short_base_v10_continuous_mesh.py. Immutable native heads and the weighted cranial boundary are read-only. The full archive already contains every resulting SMD/QC/VMT/VTF and the editable PNG masters; no prior archive is required to obtain model inputs.\n\nFor portable PNG-to-VTF export use ../short_hair_v10/rebuild_texture_masters.py.\n')
# Portable, offline exact PNG-master exporter, verified here without rewriting sources.
portable=K/'tools/short_hair_v10';portable.mkdir(parents=True,exist_ok=True);mapping=[]
for ident in ['female_hawke','female_wraith']:
 for suffix,kind,normal in [('', 'diffuse',False),('_n','normal',True)]:
  rel=f'addon/materials/models/gr/female_fix05/short_base_v10/{ident}_v10_short_base{suffix}.vtf';mapping.append({'png':f'texture_sources/{ident}/short_base_v10_{kind}.png','vtf':rel,'normal':normal,'original_working_sha256':sha(K/rel)})
js(portable/'TEXTURE_MASTER_MAPPING.json',mapping);src=(P/'refine_short_base_v10_textures.py').read_text();vtf=src[src.index('def vtf('):src.index('from short_base_v10_texture_seams')]
program='''from pathlib import Path
import argparse,json,hashlib,struct
import numpy as np
from PIL import Image
'''+vtf+'''
def main():
 ap=argparse.ArgumentParser(description='Offline V10 PNG-master to VTF export. No game compiler or network access.');ap.add_argument('--root',type=Path,default=Path(__file__).resolve().parents[2]);ap.add_argument('--verify-only',action='store_true');args=ap.parse_args();root=args.root.resolve();rows=json.loads((Path(__file__).parent/'TEXTURE_MASTER_MAPPING.json').read_text());errors=[]
 for r in rows:
  source=root/r['png'];dest=root/r['vtf'];data=vtf(Image.open(source),r['normal']);digest=hashlib.sha256(data).hexdigest()
  if args.verify_only:
   if digest!=r['original_working_sha256'] or not dest.is_file() or hashlib.sha256(dest.read_bytes()).hexdigest()!=digest:errors.append(r['vtf'])
  else:
   dest.parent.mkdir(parents=True,exist_ok=True)
   if dest.exists():dest.unlink()
   dest.write_bytes(data)
  print(('VERIFY ' if args.verify_only else 'EXPORTED ')+r['vtf']+' '+digest)
 if errors:raise SystemExit('Mismatch: '+', '.join(errors))
 print('PNG/VTF functional export verified. This is not StudioMDL or GMod acceptance.')
if __name__=='__main__':main()
''';put(portable/'rebuild_texture_masters.py',program);put(portable/'requirements.txt','numpy\nPillow\n');put(portable/'README.md','# Editable V10 texture masters\nPython3.11+ with NumPy and Pillow. From the source root: `python tools/short_hair_v10/rebuild_texture_masters.py --verify-only`. Without --verify-only exports VTFs after intentional PNG edits; update your file-integrity manifest after editing.\n\nDiffuse PNGs are2048x1024, normal PNGs1024x512. Hair and owner-skin underlayer share one padded atlas/material. Exact archived working VTFs were regenerated from these PNGs and hash-checked. This tool does not compile models, edit original shared face textures or access the network.\n')
subprocess.run([sys.executable,str(portable/'rebuild_texture_masters.py'),'--verify-only'],check=True)
readme='''# Женские модели FIX05 — полные исходники, короткие волосы V10

**РАБОЧИЙ СНИМОК ИСХОДНИКОВ. Не финальная визуальная/игровая приёмка.**

11 персонажей ×6 ведомств =66 самостоятельных QC: FG, ORPO, Gestapo, Komitet, Army, Party. Полный самостоятельный набор SMD/QC/VTA/VMT/VTF, каталогов и PNG-мастеров новых текстур. Это **не патч** и **не скомпилированный аддон**. Для получения всех входных файлов моделей предыдущий архив не требуется.

## Новое после опубликованного9db453f
Изменения последней доработки относятся только к **Hawke/Wraith** и их ранее добавленной съёмной базе Hair7. Female01/02/04/06/07 служили только read-only примерами. Мужчины, FIX04 и киборги не менялись.

- Вместо отклонённых гладких вытянутых скальпов — анатомически скорректированные тонкие короткие волосы. Финальная сетка волос — одна радиальная поверхность с единой UV-развёрткой, без наложения исходных островов. Закрывающая подложка сохраняет родной взвешенный шов головы.
- Hawke: **6076 треугольников** =1950 подложка+4126 волосы (локальный V9:17498). Wraith: **6114** =1935+4179 (V9:16502). Сокращение65.28% и62.95%; более агрессивный QEM-тест не выбран ради качества стыков.
- Diffuse2048×1024 и normal1024×512: перенос реальных прядей с референсов, согласование цветов швов, перевод нормалей между касательными базисами, поля цвета под прозрачностью, альфа/mip-обработка и тонкие волокна. **Один собственный материал вместо двух на базу.** PNG-мастера: `texture_sources/`.
- Включены точные локальные подгонки V9h/V9i **36 базовых уборов только двух владельцев**. Без общего подъёма или масштаба всего убора. Отдельные копии уборов под внешние причёски не менялись.
- Родные головы, лица, основные причёски/Hair0–6, кобуры, повязки и принятые66 ремней не изменялись. Все66 ремней повторно проверены SHA256.

## Выбор состояний / совместимость
`headwear`:0 — без убора,1/2/3 — базовые фуражка/кепи/берет,4/5/6 — реальные отдельные копии под внешние волосы. Эти комплекты не подменены дубликатами причёсок.

**Hawke/Wraith Hair7 теперь означает съёмную короткую базу волос, НЕ гладкую лысую голову.** Наследуемое имя файла `fix05_bare_scalp.smd` и старые названия некоторых пресетов оставлены ради структуры; внешний вид заменён на V10. Компонент не совмещается с внешней причёской. Старые пустые Hair-состояния сохранены как наследие и не дают новой полной короткой базы.

Порядок групп, количество состояний и числовые body-множители **не изменились относительно9db453f**. Несовместимость старых числовых сохранений FIX04/ранних FIX05 с ранее введённой структурой по-прежнему действует; смотрите миграции и `FIX05_PRESETS.json`. Формальная совместимость нового вида с нативными flex/анимациями не подтверждена.

## Проверки и оставшиеся ограничения
- Структурная проверка:66 QC,55 семейств по17 различных рангов,2835 защищённых файлов FIX04. Максимум48 материальных слотов на полную модель; совместимость целевого компилятора со старым лимитом32 **не подтверждена**.
- Новый слой: нет вырожденных/дублированных треугольников волос, нулевых нормалей или рёбер волос с более чем2 гранями. Шов130/129 выборок,12 проверок модель/поза: максимальная ошибка скелетного LBS ~7.05e-8 SU. Это не доказательство корректности flex/игры.
- В текущих изображениях:4 ракурса обеих новых баз, реальные рёбра SMD, diffuse/normal,24 проверки посадки FG/Army/Party и8 видов поворота/наклона головы. Не объявлять этим закрытой подгонку всех11 владельцев/всех сочетаний.
- **Открыты прежние проблемы**: участок боковины берета03; кромки внешних волос04/Hawke и другие точечные посадки; полная проверка Party/поз для всей коллекции. Проверка погон в движении остаётся **FAILED**. Восстановление звёзд09–12 из ранга07 раскрыто в старых отчётах и не получило новой приёмки.
- **StudioMDL / GMod: NOT RUN.** Нет утверждения о готовом игровом релизе. Исходные особенности лица/шеи Wraith сохранены. Белые глаза/часть шейдеров в Blender — ограничения предпросмотра, а не повод менять лицо.

## Состав
- `modelsrc/`, `addon/materials/`: полный набор66 моделей и материалов.
- `texture_sources/`: редактируемые PNG-мастера двух новых баз.
- `review/short_hair_v10/`: актуальный лист JPG, PDF11 страниц,42 отдельных вида.
- `qa_reports/short_hair_v10/`: текущий статус и отчёты; `build_provenance/` — исходные локальные записи ДО запроса публикации.
- `tools/short_hair_v10/`: проверенный автономный PNG→VTF экспортёр; `tools/short_hair_v10_reference/`: реальные, но зависимые от среды скрипты разработки, не обещание one-click генератора.
- `docs/history/`, `review/history_*`, старые V8c-отчёты: история. Их старые скальпы/хеши/формулировки приёмки не являются текущим результатом Hawke/Wraith.

Проверка целостности: `python verify_sources.py` (Python3.11+). Проверка PNG→VTF: `python tools/short_hair_v10/rebuild_texture_masters.py --verify-only` (NumPy, Pillow). Обе команды автономные и **не запускают игровой компилятор**.
''';put(K/'README.md',readme)
limits='''# Ограничения текущего снимка FIX05 / V10

WORKING FULL EDITABLE SOURCE SNAPSHOT. Final visual acceptance: FALSE. StudioMDL/GMod: NOT_RUN. Native flex acceptance: NOT_RUN.

Последняя доработка только Hawke/Wraith Hair7 и графики коротких волос; все остальные прежние открытые вопросы FIX05 остаются открыты. Сохранённые V9h/V9i подгонки36 базовых уборов двух владельцев не равны приёмке всех11 персонажей.

03 beret local contact;04/Hawke external-hair rear rim details; remaining owner-by-owner seating, Party and all-combination poses require completion. Rank motion remains FAILED. Rank09–12 restoration from the actual rank07 template remains disclosed/unapproved. Max48 material slots; old32-slot compiler compatibility unverified.

Hawke/Wraith Hair7 is SHORT HAIR BASE, not the rejected smooth bald cap. Native faces, heads, original hairstyles, external-hair hat copies, belts, holsters, bands and Army no-band were preserved. Original Wraith neck/face atlas shapes and Blender eye/shader limitations were not repainted. No claim of compiled addon or gameplay compatibility.

Old numeric FIX04/early FIX05 body values remain incompatible with the earlier group-count changes. V10 does not further change numeric body counts/multipliers compared to9db453f.

Historical build receipts with NOT_PUBLISHED describe the local build before this publication request; current publication status is the external GitHub receipt beside the ZIP. Historical review/QA is retained for provenance, not new visual/native acceptance.
''';put(K/'KNOWN_LIMITATIONS.md',limits)
status={'artifact_type':'FULL_STANDALONE_EDITABLE_SOURCE_WORKING_SNAPSHOT','revision':REV,'previous_publication':BASE,'final_release_accepted':False,'two_owner_short_hair_user_accepted':False,'all_headwear_visual_accepted':False,'rank_motion_status':'FAILED_UNCHANGED','StudioMDL':'NOT_RUN','GMod':'NOT_RUN','native_flex':'NOT_RUN','accepted_belts_all66_unchanged':True,'max_material_slots':48,'old_32_slot_compiler_compatibility':'UNVERIFIED','current_review':'review/short_hair_v10/HAWKE_WRAITH_SHORT_HAIR_V10_REVIEW.pdf','current_QA':'qa_reports/short_hair_v10','scope':'Hawke/Wraith short hair refinement; previous V9 owner native-role hat fits included; references and all protected originals unchanged','publication_status':'See external GITHUB_PUBLICATION_SHORT_HAIR_V10.json beside full ZIP; do not confuse acceptance with publication'}
js(K/'NATIVE_ACCEPTANCE.json',status);js(K/'SHORT_BASE_V10_WORKING_SCOPE.json',status);js(Q/'CURRENT_SNAPSHOT_STATUS.json',status);put(K/'COMPILE_DRY_RUN.txt','NOT RUN: StudioMDL / GMod / native flex. Only source integrity, structure and analytic pose diagnostics were run. Max48 materials; target compiler compatibility unverified.\n');put(Q/'README.md','# Current V10 source QA\nSee CURRENT_SNAPSHOT_STATUS.json. Build-time provenance reports retain their original event statuses, including local NOT_PUBLISHED. They do not override the external GitHub publication receipt. Final selected mesh: SHORT_BASE_V10_CONTINUOUS_MESH; zero-degeneracy/topology checks: SHORT_BASE_V10_FINAL_GEOMETRY_AUDIT; source seam poses: SHORT_BASE_V10_SEAM_POSE_DIAGNOSTIC. Do not substitute earlier QEM trial reports for final geometry evidence. No native/game acceptance.\n')
# Structure preflight does not modify source geometry.
subprocess.run([sys.executable,str(P/'preflight_dual_sources.py')],check=True);pre=json.loads((P/'FINAL_SOURCE_PREFLIGHT.json').read_text());pre.update(revision=REV,overall_release_acceptance=False,native_acceptance=False,headwear_visual_acceptance=False,rank_motion_acceptance='FAILED_UNCHANGED');js(K/'PACKAGE_PREFLIGHT.json',pre);js(K/'qa_reports/PACKAGE_PREFLIGHT.json',pre);js(Q/'SOURCE_PREFLIGHT.json',pre)
inside={'archive':NAME,'kind':'FULL_STANDALONE_EDITABLE_SOURCES_NOT_FINAL','revision':REV,'previous_publication':BASE,'external_hash_receipt':'DELIVERY_RECEIPT_SHORT_HAIR_V10.json beside ZIP','external_publication_receipt':'GITHUB_PUBLICATION_SHORT_HAIR_V10.json beside ZIP','native_acceptance':False,'user_visual_acceptance':False,'rank_motion':'FAILED_UNCHANGED'};js(K/'DELIVERY_RECEIPT.json',inside)
# No geometry/material/PNG/rigging drift during packaging, only documented publication metadata.
allowed=set(metadata+['qa_reports/PACKAGE_PREFLIGHT.json','SHORT_BASE_V10_WORKING_SCOPE.json'])
for rel,digest in before_sha.items():
 if rel not in allowed:assert sha(K/rel)==digest,('SOURCE_DRIFT_DURING_PACKAGING',rel)
for r in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files']:assert sha(K/r['file'])==r['sha256']
rows=[]
for f in sorted(K.rglob('*')):
 if not f.is_file() or f==K/'FILES_SHA256.json':continue
 rel=f.relative_to(K);assert not any(x in ['.git','.ssh','.gr-github-auth','.env','node_modules'] for x in rel.parts);assert f.suffix.lower() not in ['.key','.pem']
 if f.suffix.lower() in ['.py','.md','.txt','.json','.sh','.cfg','.ini','.yml','.yaml']:
  b=f.read_bytes();assert not any(s in b for s in [b'-----BEGIN OPENSSH PRIVATE KEY-----',b'-----BEGIN RSA PRIVATE KEY-----',b'github_pat_',b'__REDACTED_AUTH_DIRECTORY__/']),('SENSITIVE_TEXT',str(rel))
 rows.append({'file':rel.as_posix(),'bytes':f.stat().st_size,'sha256':sha(f)})
js(K/'FILES_SHA256.json',{'revision':REV,'files':rows});subprocess.run([sys.executable,str(K/'verify_sources.py')],check=True);print('V10_PUBLICATION_SOURCE_READY',len(rows),'manifest files',flush=True)
archive=O/NAME;tmp=archive.with_suffix('.partial');assert not archive.exists();members=sorted(p for p in K.rglob('*') if p.is_file())
with zipfile.ZipFile(tmp,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=3,allowZip64=True) as z:
 for f in members:z.write(f,f.relative_to(K).as_posix())
print('V10_ZIP_WRITTEN_VERIFYING_EVERY_MEMBER',len(members),flush=True)
with zipfile.ZipFile(tmp) as z:
 names=z.namelist();assert len(names)==len(set(names))==len(members)
 for row in rows:
  h=hashlib.sha256();size=0
  with z.open(row['file']) as stream:
   while chunk:=stream.read(1048576):h.update(chunk);size+=len(chunk)
  assert h.hexdigest()==row['sha256'] and size==row['bytes'],row['file']
 assert z.read('FILES_SHA256.json')==(K/'FILES_SHA256.json').read_bytes()
tmp.rename(archive);receipt={'archive':NAME,'transient_archive_path':str(archive),'bytes':archive.stat().st_size,'sha256':sha(archive),'members':len(members),'manifest_files':len(rows),'duplicate_members':0,'all_source_member_hashes_verified':True,'complete_standalone_editable_sources':True,'accepted_belts_66_sha256_unchanged':True,'geometry_material_and_PNG_sources_unchanged_during_packaging':True,'source_preflight_pass':True,'max_material_slots':48,'portable_PNG_VTF_exact_rebuilds_verified':4,'current_review_PDF_pages':11,'individual_final_review_views':42,'headwear_visual_accepted':False,'rank_motion_accepted':False,'native_acceptance':False,'artifact_label':'WORKING_SOURCE_SNAPSHOT_NOT_FINAL','source_parent_commit':BASE};js(P/'DELIVERY_RECEIPT_SHORT_HAIR_V10.json',receipt);cp(P/'DELIVERY_RECEIPT_SHORT_HAIR_V10.json',O/'DELIVERY_RECEIPT_SHORT_HAIR_V10.json')
for name in ['README.md','KNOWN_LIMITATIONS.md','NATIVE_ACCEPTANCE.json','FILES_SHA256.json','PACKAGE_PREFLIGHT.json','verify_sources.py']:cp(K/name,O/name)
print('V10_FULL_SOURCE_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
