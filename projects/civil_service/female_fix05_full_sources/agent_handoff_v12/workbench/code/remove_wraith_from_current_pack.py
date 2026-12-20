"""Exclude Wraith from the ACTIVE full source distribution, preserve immutable history.
No edits to any retained character SMD/QC/material/texture/rig/belt/holster asset.
"""
from pathlib import Path
import sys,json,re,csv,io,hashlib,shutil,collections,subprocess
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');K=R/'candidate';B=R/'published_V11';BASE='027415a1fb2cdf765831f13e3f505f2519c48504';OWNER='female_wraith'
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data.encode() if isinstance(data,str) else data)
def js(p,d):put(p,json.dumps(d,ensure_ascii=False,indent=2))
assert not B.exists(),'Do not overwrite immutable history';assert json.loads((K/'FILES_SHA256.json').read_text())['revision']=='FIX05_WRAITH_SHORT_CROP_V11_WORKING_NOT_FINAL'
subprocess.run([sys.executable,str(K/'verify_sources.py')],check=True);K.rename(B);shutil.copytree(B,K,copy_function=__import__('os').link);before=json.loads((B/'FILES_SHA256.json').read_text())['files'];before_sha={r['file']:r['sha256'] for r in before};oldmods=json.loads((B/'MODELS.json').read_text());mods=[m for m in oldmods if m['model']!=OWNER];ids=sorted(set(m['model'] for m in mods));assert len(mods)==60 and len(ids)==10;deps=json.loads((R/'without_wraith_retained_dependencies.json').read_text());gone_deps=json.loads((R/'without_wraith_removed_owner_dependencies.json').read_text());assert not deps['retained_inputs_in_wraith_paths'] and not deps['retained_users_of_wraith_named_materials']
# Conservative quoted/unquoted VMT resource closure; do not remove shared textures.
registry={p.relative_to(B/'addon/materials').as_posix().lower():p for p in (B/'addon/materials').rglob('*') if p.is_file()}
def close(paths):
 found=set(paths);todo=[p for p in found if p.endswith('.vmt')];seen=set()
 while todo:
  rel=todo.pop()
  if rel in seen:continue
  seen.add(rel);p=B/rel
  for match in re.finditer(r'"([^"\r\n]+)"|([A-Za-z0-9_./\\-]+)',p.read_text(errors='replace')):
   token=(match[1] or match[2]).replace('\\','/').strip('/').lower()
   for key in [token,token+'.vmt',token+'.vtf']:
    if key in registry:
     new='addon/materials/'+key
     if new not in found and key.endswith('.vmt'):todo.append(new)
     found.add(new)
 return found
retain_assets=close(deps['reachable_material_assets']);retired_assets=close(gone_deps['reachable_material_assets']);only_retired=retired_assets-retain_assets;assert not any('wraith' in p.lower() for p in retain_assets)
removed={};changed=set()
def erase(p,reason):
 if p.is_file():removed[p.relative_to(K).as_posix()]=reason;p.unlink()
def erase_tree(p,reason):
 if p.exists():
  for f in list(p.rglob('*')):
   if f.is_file():erase(f,reason)
  shutil.rmtree(p)
# Original historical QA/docs are not current roster data; old complete versions stay in Git history.
for name in ['qa_reports','docs']:erase_tree(K/name,'obsolete mixed-character history retained in previous GitHub publication, not in current distribution')
# Preserve individual previews of retained characters, exclude all mixed/Wraith reviews.
selected=[]
for p in (B/'review').rglob('*'):
 if p.is_file() and p.suffix.lower() in ['.jpg','.jpeg','.png'] and 'wraith' not in p.relative_to(B).as_posix().lower() and any(ident in p.name.lower() for ident in ids):selected.append(p)
erase_tree(K/'review','old mixed-character review removed from current distribution')
for p in selected:
 target=K/'review/history_retained_individuals'/p.relative_to(B/'review');target.parent.mkdir(parents=True,exist_ok=True);__import__('os').link(p,target)
# Drop obsolete environment-specific generators that included the removed owner.
for p in list((K/'tools').iterdir()):
 if p.is_dir() and ('reference' in p.name or 'wraith' in p.name.lower()):erase_tree(p,'obsolete owner/mixed reference generator; historical version preserved externally')
for p in list((K/'tools').rglob('*')):
 if p.is_file() and p.suffix.lower() in ['.py','.md'] and 'wraith' in p.read_text(errors='ignore').lower():erase(p,'historical helper contains removed owner; current compile_all and generic source helpers retained')
# Remove every owner-named file and unused owner-only material dependency, including old versions.
for p in list(K.rglob('*')):
 if p.is_file() and 'wraith' in p.relative_to(K).as_posix().lower():erase(p,'removed character unique source/art/tool/status asset')
for rel in sorted(only_retired):
 erase(K/rel,'material dependency unique to removed character')
 if rel.endswith('.vtf'):
  mirror=K/'textures'/Path(rel).relative_to('addon/materials').with_suffix('.png');erase(mirror,'editable mirror of unique removed material')
# Remove now-empty directories, including the former owner source tree.
for p in sorted(K.rglob('*'),key=lambda p:len(p.parts),reverse=True):
 if p.is_dir() and not any(p.iterdir()):p.rmdir()
# Filter all active per-model catalogs, preserving every retained record exactly.
arrays=['MODELS.json','FIX05_PRESETS.json','FIX05_BODY_MIGRATION.json','FIX05_PUBLISHED_CANDIDATE_BODY_MIGRATION.json','FIX05_HAIR_HAT_COMPATIBILITY.json','FIX05_FULL_SOURCE_ASSEMBLY.json','HEADWEAR_DUAL_INSTALL.json']
for name in arrays:
 data=json.loads((B/name).read_text());assert isinstance(data,list);keep=[row for row in data if row.get('model')!=OWNER];assert len(keep)==60;js(K/name,keep);changed.add(name)
reader=csv.DictReader(io.StringIO((B/'BODYGROUPS_ALL.csv').read_text()));fields=reader.fieldnames;rows=[r for r in reader if r['model']!=OWNER];buf=io.StringIO(newline='');writer=csv.DictWriter(buf,fieldnames=fields,lineterminator='\n');writer.writeheader();writer.writerows(rows);put(K/'BODYGROUPS_ALL.csv',buf.getvalue());changed.add('BODYGROUPS_ALL.csv')
# The portable V10 exporter now describes only the retained Hawke masters.
mp=K/'tools/short_hair_v10/TEXTURE_MASTER_MAPPING.json';mapping=json.loads(mp.read_text());mapping=[r for r in mapping if 'wraith' not in json.dumps(r).lower()];assert len(mapping)==2;js(mp,mapping);changed.add(mp.relative_to(K).as_posix());rp=mp.parent/'README.md';put(rp,'# Retained Hawke V10 texture-master exporter\nOnly the retained Hawke diffuse/normal mappings are active. From source root: python tools/short_hair_v10/rebuild_texture_masters.py --verify-only. Requires Python3.11+, NumPy, Pillow. No model compiler or game test is run. Generic source files/PNG/VTF assets are unchanged.\n');changed.add(rp.relative_to(K).as_posix())
# Rebuild the character index; no retained ID, state ordering or numeric multiplier changes.
put(K/'INDEX.md','# FIX05 —10 персонажей /60 самостоятельных QC\n\nПолные рабочие исходники, не скомпилированный аддон.\n\n'+'\n'.join(f"- {m['model']} / {m['department']}: `{m['qc']}` → `{m['mdl']}`; {m['raw_independent_combinations']} независимых комбинаций." for m in mods)+'\n');changed.add('INDEX.md')
# Historical mixed scope is not current configuration.
erase(K/'SHORT_BASE_V10_WORKING_SCOPE.json','obsolete mixed-character scope superseded by current roster');put(K/'reference/FIX04_README.md','# Historical reference\nFIX04 and earlier11-character source snapshots remain unchanged in prior repository history. They are not the current distribution roster. The authoritative current membership is MODELS.json:10 retained characters,60 QC. Do not regenerate membership from an old external baseline.\n');changed.add('reference/FIX04_README.md')
put(K/'tools/README_CURRENT_DISTRIBUTION.md','# Current distribution tools\ncompile_all.py and MODELS.json at the root are authoritative for the60 current character QC. verify_sources.py checks the current integrity manifest. tools/smd_io_v26.py is generic source I/O. The retained tools/fix05 helpers are historical workspace utilities, not a certified portable regeneration pipeline or roster definition. Obsolete mixed-owner reference generators are not shipped; previous complete publications retain them as history.\n')
# Locked belts for remaining characters only; no surviving mesh is modified.
belts=[r for r in json.loads((P/'USER_ACCEPTED_BELTS_LOCK.json').read_text())['files'] if OWNER not in r['file']];assert len(belts)==60
for row in belts:assert sha(K/row['file'])==row['sha256']
qa=K/'qa_reports/without_removed_character_v12';qa.mkdir(parents=True,exist_ok=True);js(qa/'USER_ACCEPTED_BELTS_RETAINED.json',{'status':'USER_ACCEPTED_UNCHANGED_RETAINED_CHARACTERS_ONLY','files':belts})
# Keep rank-motion failure evidence where it concerns retained characters; do not reclassify it as passed.
rankpath=next(B.rglob('RANK_REPRESENTATIVE_MOTION_AUDIT.json'),None)
if rankpath:
 data=json.loads(rankpath.read_text())
 def keep_data(x):
  if isinstance(x,list):return [keep_data(v) for v in x if not isinstance(v,dict) or v.get('model')!=OWNER]
  if isinstance(x,dict):return {k:keep_data(v) for k,v in x.items() if OWNER not in k}
  return x
 js(qa/'RETAINED_RANK_MOTION_HISTORY_UNCHANGED_FAILED.json',keep_data(data))
# All runtime model files, shared dependencies, and surviving image/texture assets must be identical.
for rel in deps['reachable_model_inputs']:assert (K/rel).is_file() and sha(K/rel)==before_sha[rel],('RETAINED_INPUT_DRIFT',rel)
for rel in retain_assets:assert (K/rel).is_file() and sha(K/rel)==before_sha[rel],('SHARED_MATERIAL_DRIFT',rel)
for ident in ids:
 for p in (B/'modelsrc'/ident).rglob('*'):
  if p.is_file():assert (K/p.relative_to(B)).is_file() and sha(K/p.relative_to(B))==before_sha[p.relative_to(B).as_posix()]
for rel,h in before_sha.items():
 if rel in removed or rel in changed or rel in ['FILES_SHA256.json','README.md','KNOWN_LIMITATIONS.md','NATIVE_ACCEPTANCE.json','COMPILE_DRY_RUN.txt','PACKAGE_PREFLIGHT.json','DELIVERY_RECEIPT.json']:continue
 assert (K/rel).is_file() and sha(K/rel)==h,('UNEXPECTED_RETAINED_CHANGE',rel)
# No character source/art files with the retired name remain anywhere in this archive.
asset_ext={'.smd','.qc','.vta','.vmt','.vtf','.png','.jpg','.jpeg','.webp','.mdl','.vvd','.vtx'}
assert not [p for p in K.rglob('*') if p.is_file() and p.suffix.lower() in asset_ext and 'wraith' in p.relative_to(K).as_posix().lower()]
assert not (K/'modelsrc'/OWNER).exists();assert json.loads((K/'MODELS.json').read_text())==mods
removed_by_reason=collections.Counter(removed.values());report={'status':'OWNER_EXCLUDED_FROM_ACTIVE_PACK_SOURCE_AUDIT_PASS_NATIVE_NOT_RUN','starting_publication':BASE,'removed_character':OWNER,'removed_department_variants':6,'retained_characters':ids,'character_count':10,'character_QC_count':60,'departments':dict(collections.Counter(m['department'] for m in mods)),'removed_files':len(removed),'removed_file_reasons':dict(removed_by_reason),'retained_model_inputs_sha_verified':len(deps['reachable_model_inputs']),'retained_reachable_material_assets_sha_verified':len(retain_assets),'unused_owner_only_material_assets_removed':len(only_retired),'surviving_character_geometry_QC_materials_rigs_and_textures_changed':False,'surviving_model_records_presets_group_counts_and_multipliers_changed':False,'remaining_accepted_belts_sha_verified':60,'source_holsters_bands_and_Hawke_assets_unchanged':True,'retained_individual_historical_review_images':len(selected),'old_full_publication_preserved_in_Git_history':True,'native_compilation_GMod':'NOT_RUN'};js(P/'WITHOUT_WRAITH_V12_REMOVAL.json',report);js(qa/'REMOVAL_SOURCE_AUDIT.json',report);js(R/'without_wraith_v12_removed_file_list.json',removed);js(R/'without_wraith_v12_unchanged_reference.json',{'material_assets':sorted(retain_assets),'inputs':sorted(deps['reachable_model_inputs'])})
# Placeholder current docs/manifest are refreshed by the package step after structure checks.
put(K/'REMOVAL_MIGRATION.md','# Удалённый персонаж\n\nWraith полностью исключена из текущего дистрибутива во всех6 ведомствах. Модели, её уникальные материалы/текстуры и записи каталогов/пресетов/сборки удалены. Другие10 персонажей не изменялись и не перенумеровывались. Старые общие обзоры и инструменты, включавшие её, не выдаются за текущий состав; они доступны в истории предыдущих публикаций.\n\nЕсли ранее устанавливался скомпилированный старый аддон, удалите/отключите его отдельно: новый исходный архив не удаляет старые игровые файлы и записи чужого Lua/spawnmenu с вашего компьютера. Нельзя выбирать удалённый ID в compile_all.py; сборщик отвергает его. Для остальных моделей числовые body-множители прежние, прежняя несовместимость ранних FIX04/FIX05 сохранений остаётся.\n')
print('REMOVAL_COMPLETE',json.dumps(report),flush=True)
