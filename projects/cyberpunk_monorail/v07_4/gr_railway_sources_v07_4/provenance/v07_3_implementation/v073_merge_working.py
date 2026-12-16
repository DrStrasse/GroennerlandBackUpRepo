from pathlib import Path
import json,shutil,hashlib
Q=Path('/var/tmp/gr_rail_v07_3');R=Q/'release';E=Q/'exports';old=json.loads((R/'metadata/models.json').read_text());new={x['name']:x for x in json.loads((E/'metadata/models.json').read_text())}
for row in old:
 if row['name'] in new:
  fresh=new[row['name']];assert fresh['ports_m_radians']==row['ports_m_radians'];p=Path(row['qc']).parent
  shutil.rmtree(R/p);shutil.copytree(E/p,R/p)
  for k in ['triangles_lod1','triangles_lod2','material_count']:row.pop(k,None)
  row.update(fresh);row['optimization_revision']='v07.3_working_pending_exact_front_emblem'
(R/'metadata/models.json').write_text(json.dumps(old,indent=2))
mats=json.loads((R/'metadata/materials.json').read_text());mats.update(json.loads((E/'metadata/materials.json').read_text()));(R/'metadata/materials.json').write_text(json.dumps(mats,indent=2))
for p in (E/'texture_sources').glob('*.png'):shutil.copyfile(p,R/'texture_sources'/p.name)
# One unambiguous active source scene in the working checkpoint, old releases remain immutable.
for p in (R/'native_scene').glob('*'):
 if p.name!='railway_cab_mounted_controls_v07_3.blend':p.unlink()
for name in ['ALL_ASSET_OPTIMIZATION_V07_2.json','COLLISION_REGRESSION_V07_2.json','SOURCE_VALIDATION.json']:
 p=R/'metadata'/name
 if p.exists():
  h=R/'metadata/historical_v07_2';h.mkdir(exist_ok=True);shutil.move(str(p),h/name)
for file in ['RELEASE_OVERVIEW.html','FIX_INT24_RU.md']:(R/file).unlink(missing_ok=True)
for file in ['README_RU.md','BUILD_GUIDE_RU.md','GAME_TEST_CHECKLIST_RU.md']:
 p=R/file;s=p.read_text();p.write_text('# V07.3 — РАБОЧАЯ КОНТРОЛЬНАЯ ТОЧКА, НЕ ФИНАЛЬНЫЙ РЕЛИЗ\n\nПульты пересобраны. Эмблема на носу ещё не добавлена: оригиналы двух вложений отсутствуют в рабочем хранилище. Не публиковать как завершённый вариант. Native StudioMDL/game здесь не запускались.\n\nНиже сохранены справочные инструкции V07.2; новые числа смотрите в metadata/models.json.\n\n'+s)
prov={'revision':'v07.3_working','previous_release_v07_2_unchanged':True,'compile_scene':'native_scene/railway_cab_mounted_controls_v07_3.blend','compile_scene_sha256':hashlib.sha256((R/'native_scene/railway_cab_mounted_controls_v07_3.blend').read_bytes()).hexdigest(),'front_emblem':'pending_original_attachment_binary','native_compiler_executed':False,'game_executed':False}
(R/'provenance/PROVENANCE.json').write_text(json.dumps(prov,indent=2));print('MERGED',len(old),'MODELS;',len(mats),'MATERIALS')
