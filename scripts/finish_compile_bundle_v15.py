"""Assemble path-checked manual compilation candidates. Never labels them production ready."""
from pathlib import Path
from PIL import Image
import json,struct,re,hashlib,shutil,csv,zipfile,math
R=Path(__file__).resolve().parents[1];O=R/'compile/v15';ns={};exec((R/'scripts/validate_source_v11.py').read_text().split('allreports=[]')[0],ns);parse=ns['parse'];rows=[]
def encode(src,dst):
 im=Image.open(src).convert('RGBA');w,h=im.size;levels=[im]
 while levels[-1].size!=(1,1):
  a,b=levels[-1].size;levels.append(levels[-1].resize((max(1,a//2),max(1,b//2)),Image.Resampling.LANCZOS))
 header=bytearray(80);struct.pack_into('<4sIIIHHIHH',header,0,b'VTF\0',7,2,80,w,h,0,1,0);struct.pack_into('<3f',header,32,.2,.2,.2);struct.pack_into('<fIBI',header,48,1.,0,len(levels),0xffffffff);struct.pack_into('<BBH',header,61,0,0,1);dst.write_bytes(header+b''.join(i.tobytes() for i in reversed(levels)));return {'file':dst.name,'width':w,'height':h,'mips':len(levels)}
for P in sorted((O/'modelsrc').rglob('export_report.json')):
 D=P.parent;er=json.loads(P.read_text());rel=er['layout']['rel'];runtime=er['layout']['runtime'];qcpath=D/'uniform_diagnostic.qc';qc=qcpath.read_text();errors=[];warnings=[];rep=[];names=set();nodes0=sk0=None
 # Normalize exporter decimal rounding and >3 weights, preserving first nine geometric/UV fields.
 if not er.get('export_scene_coordinate_checks') or not all(c['pass'] for c in er['export_scene_coordinate_checks']):errors.append('Missing/failed scene-to-SMD transform checks')
 fixes=0;removed_degenerate={}
 for p in sorted((D/'mesh').glob('*.smd')):
  lines=p.read_text().splitlines();i=lines.index('triangles')+1
  while lines[i]!='end':
   for j in range(1,4):
    x=lines[i+j].split();pairs=list(zip(map(int,x[10::2]),map(float,x[11::2])));best=sorted(pairs,key=lambda a:-a[1])[:3];tot=sum(w for _,w in best)
    if not best or tot<=0:errors.append('Unweighted SMD corner '+p.name);continue
    if len(pairs)>3 or abs(tot-1)>1e-6:
     micro=[round(w/tot*1000000) for _,w in best];micro[0]+=1000000-sum(micro);tail=[str(len(best))]
     for (b,_),w in zip(best,micro):tail.extend([str(b),f'{w/1000000:.6f}'])
     lines[i+j]=' '.join(x[:9]+tail);fixes+=1
   i+=4
  start=lines.index('triangles')+1;clean=lines[:start];k=start;removed=0
  while lines[k]!='end':
   pts=[list(map(float,lines[k+j].split()[1:4])) for j in range(1,4)];ab=[pts[1][i]-pts[0][i] for i in range(3)];ac=[pts[2][i]-pts[0][i] for i in range(3)];cross=[ab[1]*ac[2]-ab[2]*ac[1],ab[2]*ac[0]-ab[0]*ac[2],ab[0]*ac[1]-ab[1]*ac[0]]
   if sum(x*x for x in cross)<1e-16:removed+=1
   else:clean.extend(lines[k:k+4])
   k+=4
  clean.extend(lines[k:]);removed_degenerate[p.name]=removed;p.write_text('\n'.join(clean)+'\n')
 for p in sorted(list((D/'mesh').glob('*.smd'))+list((D/'anim').glob('*.smd'))):
  rr,nodes,sk=parse(p)
  if nodes0 is None:nodes0,sk0=nodes,sk
  if nodes!=nodes0 or sk!=sk0:errors.append('Skeleton mismatch '+p.name)
  for k in ['bad_weights','bad_bone_indices','degenerate_triangles','nonfinite']:
   if rr.get(k):errors.append(p.name+': '+k+'='+str(rr[k]))
  if rr.get('split_vertices_upper_bound',0)>65536 or rr['triangles']>65536:errors.append('Per-SMD review budget exceeded: '+p.name)
  if rr.get('degenerate_uv_triangles'):warnings.append(p.name+': UV-degenerate triangles '+str(rr['degenerate_uv_triangles']))
  names.update(rr.get('materials',[]));rep.append(rr)
 refs=re.findall(r'"([^"\n]+\.smd)"',qc)
 for ref in refs:
  if not (D/ref).is_file():errors.append('Missing QC input '+ref)
 expected=17 if er.get('independent_rank_bodygroups') else 0;groups=re.findall(r'\$bodygroup\s+"epaulette_(\d+)"',qc)
 if len(groups)!=expected:errors.append('Rank bodygroup mismatch')
 if len(nodes0 or [])>128:errors.append('Skeleton exceeds 128-bone reference review limit')
 if len(names)>32:errors.append('Material count exceeds 32-material reference review limit')
 texsrc=O/'materialsrc'/rel;stage=O/'addon/materials'/runtime;stage.mkdir(parents=True,exist_ok=True);textures=[]
 for p in sorted(texsrc.glob('*.png')):textures.append(encode(p,stage/(p.stem+'.vtf')))
 for p in sorted(texsrc.glob('*.vmt')):shutil.copy2(p,stage/p.name)
 for name in sorted(names):
  vmt=stage/(name+'.vmt')
  if not vmt.exists():errors.append('Missing material '+name);continue
  matches=re.findall(r'"\$basetexture"\s+"([^"]+)"',vmt.read_text(),re.I)
  if len(matches)!=1 or not (O/'addon/materials'/(matches[0]+'.vtf')).exists():errors.append('Missing VMT basetexture '+name)
 split=sum(r.get('split_vertices_upper_bound',0) for r in rep);tris=sum(r['triangles'] for r in rep)
 if split>65536:warnings.append('Aggregate all-state split vertices exceed conservative 65536 review target; branch/compiler evaluation needed')
 if tris>65536:warnings.append('Aggregate all-state triangles exceed conservative 65536 review target; not a universal per-MDL cap')
 blockers=['Static reference sequence only; no production locomotion/activity set','No integrated flex/VTA or game eye tracking in these diagnostic QCs','No newly validated ragdoll / PHY','Diagnostic palette and braid reduction, not final normal bake / LOD','Compiler execution and game tests not performed here']
 if not er.get('independent_rank_bodygroups') and rel.startswith('humans/'):blockers.append('Field gear category bodygroups are an initial fit-check split; contact/LOD and full 17 new rank groups remain pending' if er.get('field_parts') else 'Field armor / gear / rank variants currently exported merged for fit-check, not final separate gear bodygroups')
 if rel.startswith('cyborgs/'):blockers.append('Core cyborg design only; departmental variants not fabricated')
 status={'variant':er['variant'],'source_master':er['source_master'].replace(str(R)+'/', ''),'qc':str(qcpath.relative_to(O)),'modelname':er['layout']['modelname'],'cdmaterials':runtime+'/','expected_runtime_companions':['models/'+er['layout']['modelname'], 'models/'+er['layout']['modelname'].removesuffix('.mdl')+'.vvd','models/'+er['layout']['modelname'].removesuffix('.mdl')+'.dx90.vtx'],'static_inputs_pass':not errors,'errors':errors,'warnings':warnings,'blockers':blockers,'production_ready':False,'compiled':False,'rank_bodygroups':expected,'bones':len(nodes0 or []),'aggregate_all_states_triangles':tris,'aggregate_all_states_split_vertices_upper_bound':split,'export_scene_coordinate_checks':er.get('export_scene_coordinate_checks',[]),'field_gear_bodygroups':er.get('field_parts',[]),'export_zero_area_triangles_removed':removed_degenerate,'weight_corners_normalized':fixes,'textures':textures,'meshes':rep}
 (D/'status.json').write_text(json.dumps(status,ensure_ascii=False,indent=2));rows.append({k:v for k,v in status.items() if k not in ['textures','meshes']});print('V15_PATH_CHECK',er['variant'],not errors,errors,flush=True)
assert len(rows)==13,('Expected thirteen real exports, not spec placeholders',len(rows))
(O/'index.json').write_text(json.dumps({'stage':'MANUAL_DIAGNOSTIC_COMPILATION_INPUTS','variants':rows,'production_ready_models':[],'compiled_models':[],'note':'No original MDL copied and relabeled as a new compiled result. New candidates have actual SMD and real mipmapped VTF files.'},ensure_ascii=False,indent=2))
with (O/'paths.csv').open('w',newline='') as f:
 fields=['variant','qc','modelname','cdmaterials','static_inputs_pass','production_ready','compiled'];w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore');w.writeheader();w.writerows(rows)
readme='''# Ручная компиляция · V15

Это реальные актуальные SMD/QC и текстуры для **пробной ручной компиляции**, не готовые игровые модели. Производственно готовых наборов здесь пока нет: анимации, лицо/VTA, движущиеся глаза, физика, финальный bake/LOD ещё требуют работы. Не выдавать reference-idle за полный NPC/игровой набор. Полные статусы — index.json и status.json возле каждого QC.

## Что есть
- male04: FG / ORPO / ARMY / SEC, office и parade — 8 обновлённых V15 наборов, не старые V11 экспорты.
- male07 и male09: настоящие разные головы, FG parade на общем проверяемом риге одежды — 2 первых варианта. Это не все ведомства/формы для этих лиц.
- male04 ARMY field — текущая V04 боевая основа, 1 диагностический набор. Броня/снаряжение разделены на переключаемые категории на общем скелете; финальный fit/contact/LOD и полный rank-переключатель ещё не приняты.
- cyborg core: field на основе V01 с исправлением весов V15 и parade V05 — 2 текущие основы, не выдуманные копии пяти ведомств. Офисной киборг-формы не добавлено.

Всего 13 существующих наборов, а не 25 готовых моделей из спецификаций. Предыдущие исходники/версии сохранены. V13 фуражка и V14 воротник/китель сохранены; в V15 ромб утолщён назад до контакта с тканью, передняя поверхность не двигалась. Там, где ромба/фуражки нет (полевая каска, нынешние киборги), он не добавлялся без основания.

## Структура
modelsrc/humans/male_04/<department>/<role>/uniform_diagnostic.qc
modelsrc/humans/male_07/fg/parade/...
modelsrc/humans/male_09/fg/parade/...
modelsrc/cyborgs/core/<field|parade>/...
  mesh/body.smd и при наличии mesh/rank_00.smd ... rank_16.smd
  anim/idle.smd
materialsrc/<та же модельная ветка>/ — редактируемые PNG
addon/materials/models/groennerland/<та же модельная ветка>/ — VMT/VTF
paths.csv — точные $modelname и $cdmaterials для каждой модели

17 отдельных независимых bodygroups погон в office/parade сохранены; обе стороны в каждой группе. Их взаимоисключительность в игре ещё не проверена. Полевая основа пока не имеет полного нового rank-переключателя; её vest/knee/helmet/belt/gear вынесены в отдельные SMD/bodygroups. Это начальное категорийное разделение, не финальная приёмка контакта. Геометрическое плетение упрощено **только в экспортной копии**, master не изменён; финальный bake не подменён этим decimate. VTF содержат полную цепочку mipmaps; shader — диагностический VertexLitGeneric, не финальное воспроизведение всех Blender материалов.

## На вашем компьютере
1. Распаковать архив с сохранением структуры. Нужен законный matching studiomdl и DLL/среда целевой игры. Crowbar — оболочка, не компилятор.
2. Для отдельной модели открыть её uniform_diagnostic.qc в Crowbar, указать установленный Garry’s Mod / совместимый compiler game path. Папки SMD/anim рядом с QC не перемещать.
3. Либо запустить Python 3: `python compile_all.py --studiomdl "C:/path/to/studiomdl.exe" --game "C:/path/to/garrysmod" --acknowledge-diagnostic`. Это примеры параметров, не существующие sandbox пути. Скрипт компилирует только наборы со static_inputs_pass=true, сохраняет реальные логи. Сначала рекомендуется один QC вручную.
4. studiomdl обычно пишет в `<game>/models/<значение $modelname>`. Точный путь каждой модели — paths.csv. Для коллекции результатов выполнить `python collect_compiled.py --game "C:/path/to/garrysmod"`. После ручного запуска через Crowbar добавить `--allow-manual` (происхождение сборки будет явно отмечено как непроверенное). Без этого флага нужен успешный receipt от compile_all.py. Скрипт копирует только реально существующие MDL/VVD/DX90.VTX с согласованными build checksums в addon/models; физику не выдумывает.
5. Перенести собранную папку addon в `garrysmod/addons/groennerland/`, чтобы внутри были `models/groennerland/...` и `materials/models/groennerland/...`. Сейчас addon содержит **только материалы**: новых скомпилированных MDL здесь нет. До компиляции это не рабочий addon.

`static_inputs_pass` — проверены локальные ссылки QC/SMD/VMT/VTF, веса, кости и per-SMD review budgets, не гарантия успеха конкретного studiomdl. Его версия/ветка может потребовать корректировок. Полный VTA/flex и настоящие активности/коллизия не включены в эти диагностические QC. Исходные авторские VTA и QC не удалялись из проекта, но наличие оригиналов рядом не означает их интеграцию с новым экспортом.

Дальнейшая готовая выдача должна быть отдельным проверенным production-набором, а не переименованием этой папки. Canonical record: GROENNERLAND_MEMORY.md в корне проекта.
'''
(O/'README.md').write_text(readme);(O/'SOURCE_STATUS.md').write_text(readme)
# QC's status comment resolves relative to its own directory too.
for row in rows:(O/row['qc']).parent.joinpath('SOURCE_STATUS.md').write_text('Diagnostic candidate, NOT production ready. Read root README.md / index.json. Static reference only; face, eyes, motion, physics and final bake/LOD pending.\n')
(O/'addon/README.md').write_text('Only real candidate VMT/VTF materials are present initially. No newly compiled model. Compile on your machine, then collect actual model companions. Not a ready addon before compilation.\n')
with zipfile.ZipFile(O/'manual_sources_v15.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for p in sorted(O.rglob('*')):
  if p.is_file() and p.name not in ['manual_sources_v15.zip','manifest.json'] and 'export_logs' not in p.parts:z.write(p,p.relative_to(O))
manifest=[{'path':str(p.relative_to(O)),'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()} for p in sorted(O.rglob('*')) if p.is_file() and p.name!='manifest.json'];(O/'manifest.json').write_text(json.dumps(manifest,indent=2));print('V15_MANUAL_BUNDLE_COMPLETE',len(rows),sum(r['static_inputs_pass'] for r in rows),flush=True)
