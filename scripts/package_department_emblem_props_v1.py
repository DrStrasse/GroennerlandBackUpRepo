"""Finalize 4 separate source addons, independently audit their real SMD/VTF,
validate each shipped user build tool, and hash every archived member.
"""
from pathlib import Path
import sys,os,json,hashlib,subprocess,zipfile,math,struct,re,collections
import numpy as np
R=Path('/home/user');Q=Path('/var/tmp/gr_emblems_v1');P=Q/'packages';O=Q/'archives';O.mkdir(exist_ok=True);sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
report=json.loads((Q/'EMBLEM_PROJECT_REPORT.json').read_text());releases=[]
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,s):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(s) if isinstance(s,bytes) else p.write_text(s)
for dept in report['departments']:
 key=dept['id'];D=P/('gr_emblem_'+key);index=json.loads((D/'build_index.json').read_text());put(D/'build.py',(R/'scripts/emblem_addon_build_tool.py').read_bytes());sourcechecks=[]
 for row in index['variants']:
  qc=D/row['qc'];text=qc.read_text();assert qc.stem=='emblem_'+key+'_'+str(row['height_cm'])+'cm';assert '$staticprop' in text and '$modelname "'+row['model'].removeprefix('models/')+'"' in text
  for name in row['source_files']:
   p=qc.parent/name;d=read_smd(p);assert d['nodes']=={0:('emblem_root',-1)} and d['frames']=={0:{0:[0.]*6}};edges=collections.Counter();positions=[];by_mat=collections.defaultdict(set);vol=0.
   for mat,vs in d['triangles']:
    assert mat in {key+'_enamel',key+'_edge'};a=np.array([[float(x) for x in v[1:4]] for v in vs]);n=np.cross(a[1]-a[0],a[2]-a[0]);assert np.linalg.norm(n)>1e-9,(name,'zero-area');vol+=float(a[0]@np.cross(a[1],a[2]))/6
    for v in vs:
     vals=list(map(float,v[1:9]));assert all(math.isfinite(x) for x in vals);assert abs(np.linalg.norm(vals[3:6])-1)<1e-5;assert weights(v)==[(0,1.)];by_mat[mat].add(tuple(v));positions.append(vals[:3])
    ps=[tuple(np.round(v,6)) for v in a]
    for a,b in zip(ps,ps[1:]+ps[:1]):edges[tuple(sorted((a,b)))]+=1
   edgecounts=collections.Counter(edges.values());assert set(edgecounts)=={2},(key,name,edgecounts);assert vol>0,(key,name,'nonpositive signed volume');a=np.array(positions);height=float(np.ptp(a[:,2]));assert abs(height-row['height_SU'])<.02,(height,row['height_SU']);assert max(map(len,by_mat.values()))<32768,(name,{k:len(v) for k,v in by_mat.items()});sourcechecks.append({'SMD':name,'triangles':len(d['triangles']),'all_geometric_edges_incidence_2':True,'positive_signed_volume_SU3':vol,'height_cm':height*2.54,'max_unique_vertices_per_material':max(map(len,by_mat.values())),'single_root_rigid_weights':True})
  # Pure source assets for user native compilation; NO prebuilt binary models supplied.
  assert not (D/row['model']).exists()
 vtfchecks=[]
 for p in (D/'materials').rglob('*.vtf'):
  b=p.read_bytes();assert b[:4]==b'VTF\0';w,h=struct.unpack_from('<HH',b,16);flags=struct.unpack_from('<I',b,20)[0];mips=b[56];assert mips==int(math.log2(max(w,h)))+1 and flags&0x300==0;expected=80+sum(max(1,w>>i)*max(1,h>>i)*4 for i in range(mips));assert len(b)==expected;vtfchecks.append({'path':str(p.relative_to(D)),'width':w,'height':h,'mips':mips,'complete_payload':True,'mip_flags_consistent':True})
 note='''# Groennerland · '''+dept['title']+''' — самостоятельный аддон пропов

**Исходники для вашей компиляции в Garry’s Mod. Готовых MDL здесь нет.** Это отдельный проект: персонажи V35 и пользовательская кобура не изменялись.

## Модели

'''
 for row in index['variants']:note+='- **'+str(row['height_cm'])+' см по высоте:** `'+row['qc']+'` → `'+row['model']+'`.\n'
 note+='''
Размер рассчитан как 1 Source unit = 1 дюйм: 1м ≈39.3701SU, 2м ≈78.7402SU. Ширина сохраняет пропорции исходного логотипа. Ось +X направлена от стены к лицу эмблемы, +Z вверх; origin — посередине нижнего края, на задней поверхности. Ставьте origin на стену и поворачивайте весь проп.

## Что сделано

- Настоящая геометрия по внешнему **альфа-контуру оригинального логотипа**, без добавленного прямоугольного щита/таблички. Табличка с надписью, присутствующая в самом логотипе, сохранена как его часть. Исходные чёрные поля — тёмная эмаль корпуса, а не удалённые пустоты.
- Несколько уровней литого рельефа: основной корпус18мм, выступающие цветные элементы24–32мм от тыльной поверхности для версии1м; у2м все размеры удвоены. Географический рисунок, буквы и символы взяты с исходного изображения: никакой замены шрифтов или перерисовки. Пороговая векторизация и упрощение контура — менее1пикселя в основном LOD.
- Фаски на лицевых краях, закрытая обратная сторона, раздельные материалы эмали и металлических боковин, три LOD. Слои — замкнутые пересекающиеся литые объёмы, без открытых геометрических рёбер.
- Коллизия — **одна упрощённая выпуклая оболочка** всего силуэта. Это НЕ точная коллизия каждой буквы/выемки. Для настенного декора нормально; замораживайте проп physgun. Настоящее поведение VPhysics проверяется в игре.
- Материалы VTF7.2RGBA8888 с полной цепочкой mipmap, без NoMIP/NoLOD. Нет внешних текстурных зависимостей.
- Никаких Lua-скриптов не требуется. После сборки модели доступны через Browse/Addons либо папку `models/gr/emblems/'''+key+'''/`; также поставлен spawnlist в `settings/spawnlist/`.

## Рекомендуемая сборка

Распакуйте эту папку в место без кириллицы и специальных символов в пути. Python3 и актуальный StudioMDL из Garry’s Mod. Сначала:

```text
python build.py --dry-run
```

Затем (замените пути своими):

```text
python build.py --studiomdl "D:/STEAM/steamapps/common/GarrysMod/bin/studiomdl.exe" --game "D:/STEAM/steamapps/common/GarrysMod/garrysmod" --install-materials
```

Скрипт проверяет исходные хеши, копирует и сверяет материалы в **реальной папке игры**, компилирует оба QC, сохраняет логи, проверяет свежесть MDL/VVD/VTX/PHY и общий checksum MDL/VVD/VTX. Затем собирает бинарники в `models/` этого аддона. Для одного размера добавьте `--size 100` или `--size 200`. Статус нативной сборки записывается в `compile_logs/runs.json` только после вашего запуска.

После успешной сборки скопируйте **всю папку этого аддона** в `garrysmod/addons/`. Для игры необходимы `models/`, `materials/`, `settings/`, `addon.json`; исходники можно хранить отдельно. Не удаляйте companion-файлы `.vvd`, `.dx90.vtx`, `.phy` рядом с MDL.

## Через Crowbar

1. Скопируйте содержимое `materials/` в `garrysmod/materials/` с заменой до компиляции.
2. Выберите нужный **именованный QC** из списка выше; Game directory — реальный `garrysmod` с `gameinfo.txt`.
3. Используйте актуальный GMod StudioMDL. Скомпилируйте оба размера.
4. Скопируйте выходные MDL и companion-файлы, сохраняя `models/gr/emblems/'''+key+'''/`, в этот аддон.

## Проверки и ограничения

`SOURCE_QA.json` — проверки геометрии/массивов/файлов. `source_manifest.json` — размер и SHA256 каждого поставленного файла. `reference/` — оригинальное изображение. Поставка не требует других аддонов.

**Нативный StudioMDL и Garry’s Mod здесь не запускались.** Blender-рендеры, проверки исходников и тест dry-run не доказывают успешную нативную компиляцию/работу физики. После вашей сборки проверьте: ориентацию, размер, тени, материалы и блики, spawnlist, physgun, столкновения и переключение LOD. Это первая версия для визуальной проверки, а не уже утверждённый пользователем финальный вид.
'''
 put(D/'README_RU.md',note);qa={'status':'PASS_SOURCE_ONLY','department':key,'QC_count':2,'models_ready_for_user_compilation':2,'native_compiler_executed':False,'game_executed':False,'character_release_modified':False,'source_geometry_checks':sourcechecks,'VTF_checks':vtfchecks,'original_logo_sha256':dept['source_image_sha256'],'original_logo_bytes_preserved':sha(D/'reference'/dept['source_image'])==dept['source_image_sha256'],'collision_envelope_only':True};put(D/'SOURCE_QA.json',json.dumps(qa,indent=2)+'\n')
 entries=[{'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(D.rglob('*')) if p.is_file() and p.name!='source_manifest.json'];put(D/'source_manifest.json',json.dumps({'addon':D.name,'native_compiler_executed':False,'files':entries},indent=2)+'\n')
 proc=subprocess.run([sys.executable,str(D/'build.py'),'--dry-run'],capture_output=True,text=True);assert proc.returncode==0,proc.stdout+proc.stderr;assert json.loads(proc.stdout)['source_validation']=='PASS';put(Q/(key+'_dry_run.json'),proc.stdout)
 Z=O/(D.name+'_sources_v1.zip');assert not Z.exists()
 with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
  for p in sorted(D.rglob('*')):
   if p.is_file():z.write(p,D.name+'/'+str(p.relative_to(D)))
 with zipfile.ZipFile(Z) as z:
  assert len(z.namelist())==len(set(z.namelist()))==len(entries)+1
  for info in z.infolist():
   with z.open(info) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha(D/Path(info.filename).relative_to(D.name))
 releases.append({'department':key,'addon':D.name,'archive':str(Z),'bytes':Z.stat().st_size,'sha256':sha(Z),'members':len(entries)+1,'native_compiler_executed':False,'game_executed':False,'source_QA':'PASS','dry_run':'PASS'});print('ADDON_SOURCE_ARCHIVE_VERIFIED',key,Z.stat().st_size,flush=True)
put(Q/'PACKAGE_VERIFICATION.json',json.dumps({'status':'PASS_FOUR_SOURCE_ADDONS','addons':releases,'QC_total':8,'native_compiler_executed':False,'game_executed':False,'character_sources_modified':False},indent=2)+'\n');print('FOUR_INDEPENDENT_EMBLEM_ADDONS_READY',flush=True)
