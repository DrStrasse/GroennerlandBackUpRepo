"""Full V35 source ZIP: semantic short names + line-oriented QC bodygroups.
All sources are read from V34 without editing originals. SMD vertex/bone data,
VTA, VTF bytes unchanged; references rewritten as a closed consistent graph.
"""
from pathlib import Path,PurePosixPath
import re,json,hashlib,zipfile,io,csv,copy,sys
from v35_naming import *
from qc_order_v35 import reorder
from v35_vrd import fix_vrd_references
R=Path('/home/user');B=R/'compile/v34';D=R/'compile/v35';T=Path('/tmp/groennerland-v35-delivery');D.mkdir(exist_ok=True);T.mkdir(exist_ok=True);Z=T/'sources_v35.zip';assert not Z.exists(),'V35 ZIP exists; inspect before rerun'
idx=json.loads((B/'index.json').read_text());plans={};texts={};filemap={};rows_by_folder={};matmap={};texmap={};maprows=[]
def add(old,new,mode='raw',row=None):
 assert new.lower() not in {x.lower() for x in plans},('Name collision',old,new)
 plans[new]={'source':old,'mode':mode,'row':row};filemap[old]=new;maprows.append((old,new))
def digest(b):return hashlib.sha256(b).hexdigest()
# Rename the entire material/texture graph first, so every text reference is exact.
for p in sorted((B/'addon/materials').rglob('*')):
 if not p.is_file():continue
 old=p.relative_to(B).as_posix();runtime=p.relative_to(B/'addon/materials').as_posix();newdir=assetdir(str(PurePosixPath(runtime).parent)+'/');short=material_stem(runtime) if p.suffix=='.vmt' else stem(p.stem);assert re.fullmatch('[a-z0-9_]+',short),(old,short);new='addon/materials/'+newdir+short+p.suffix;add(old,new,'vmt' if p.suffix=='.vmt' else 'raw')
 if p.suffix=='.vmt':matmap[runtime[:-4]]=new[len('addon/materials/'):-4]
 elif p.suffix=='.vtf':texmap[runtime[:-4]]=new[len('addon/materials/'):-4]
assert len({PurePosixPath(v).name for v in matmap.values()})==len(matmap),'VMT basenames must stay unique across all search paths'
# Every source filename/namespace changes via a context-aware map.
for row in idx['variants']:
 oldfolder=row['folder'];newfolder=folder(oldfolder);rows_by_folder[oldfolder]=row
 for name in row['local_files']:
  old=oldfolder+'/'+name;new=newfolder+'/'+sourcefile(name);add(old,new,'qc' if name.endswith('.qc') else 'smd' if name.endswith('.smd') else 'vrd' if name.endswith('.vrd') else 'raw',row['variant'])
# Fail on accidentally omitted source files.
assert set(filemap).issuperset(p.relative_to(B).as_posix() for p in (B/'modelsrc').rglob('*') if p.is_file())
mat_by_variant={};old_search={}
for row in idx['variants']:
 search=row.get('cdmaterials_search_paths',[row['cdmaterials']]);old_search[row['variant']]=search;names={}
 for runtime,newruntime in matmap.items():
  parent=str(PurePosixPath(runtime).parent)+'/'
  if parent in search:
   name=PurePosixPath(runtime).name
   # Respect Source's first matching search directory.
   if name not in names or search.index(parent)<search.index(names[name][0]):names[name]=(parent,PurePosixPath(newruntime).name)
 mat_by_variant[row['variant']]={k:v[1] for k,v in names.items()}
# Texture and skin references only; no blind renaming of bones/controllers/flexes.
def vmt(data):
 text=data.decode('utf-8')
 def replace(m):
  v=m[1]
  if v in texmap:return '"'+texmap[v]+'"'
  if v in matmap:return '"'+matmap[v]+'"'
  assert not v.startswith(OLD),('Unmapped VMT reference',v)
  return m[0]
 return re.sub(r'"([^"\n]+)"',replace,text).encode()
def qc(data,row):
 text=data.decode();local={n:sourcefile(n) for n in row['local_files']};paths={row['modelname']:modelname(row['modelname']),**{x:assetdir(x) for x in old_search[row['variant']]}}
 text=re.sub(r'"([^"\n]+)"',lambda m:'"'+local.get(m[1],paths.get(m[1],m[1]))+'"',text)
 materials=mat_by_variant[row['variant']]
 def eye(m):
  line=m[0];spans=list(re.finditer(r'"([^"\n]+)"',line));assert len(spans)>=3;hit=spans[2];assert hit[1] in materials;return line[:hit.start()]+'"'+materials[hit[1]]+'"'+line[hit.end():]
 text=re.sub(r'(?m)^\s*eyeball\s+[^\n]+',eye,text)
 # Locate complete outer skin blocks by braces, then only rename their material strings.
 hits=list(re.finditer(r'\$texturegroup\s+"[^"]+"\s*\{',text))
 for m in reversed(hits):
  start=m.end()-1;depth=1;end=start+1
  while depth:
   if text[end]=='{':depth+=1
   elif text[end]=='}':depth-=1
   end+=1
  body=text[start:end]
  def mat(m):assert m[1] in materials,('Unknown skin material',m[1]);return '"'+materials[m[1]]+'"'
  text=text[:start]+re.sub(r'"([^"\n]+)"',mat,body)+text[end:]
 text=reorder(bodygroups(text));return text.encode()
def smd(data,row,name):
 if name=='physics.smd':return data
 lines=data.splitlines(keepends=True);tri=False;left=0;names=mat_by_variant[row['variant']]
 for i,line in enumerate(lines):
  s=line.strip()
  if not tri:
   if s==b'triangles':tri=True
   continue
  if left:left-=1;continue
  if s==b'end':break
  old=s.decode();assert old in names,('Unresolved SMD material',row['variant'],name,old);ending=b'\r\n' if line.endswith(b'\r\n') else b'\n' if line.endswith(b'\n') else b'';lines[i]=names[old].encode()+ending;left=3
 return b''.join(lines)
# New full index, preserving bodygroup/skin semantics and identities.
newidx=copy.deepcopy(idx);newidx['version']='v35';newidx['stage']='SHORT_NAMES_QC_SYNTAX_SOURCE_TEST_NOT_RUNTIME_ACCEPTED'
for old,new in zip(idx['variants'],newidx['variants']):
 new['folder']=folder(old['folder']);new['qc']=filemap[old['qc']];new['modelname']=modelname(old['modelname']);new['cdmaterials']=assetdir(old['cdmaterials']);new['local_files']=[sourcefile(n) for n in old['local_files']]
 if 'cdmaterials_search_paths' in old:new['cdmaterials_search_paths']=[assetdir(x) for x in old['cdmaterials_search_paths']]
texts['index.json']=(json.dumps(newidx,ensure_ascii=False,indent=2)+'\n').encode()
for name in ['compile_all.py','check_compiled_set.py','collect_compiled.py','install_materials.py','validate_inputs.py']:
 text=(B/name).read_text().replace('groennerland/v34','gr/v35').replace("'v34'","'v35'").replace('"v34"','"v35"')
 if name=='validate_inputs.py':
  text=text.replace('p=argparse.ArgumentParser()', (R/'scripts/v35_vrd.py').read_text()+'\np=argparse.ArgumentParser()',1)
  text=text.replace(' skin=re.search(', " vrd_errors,vrd_checks=vrd_source_errors(root,r,text);errors.extend(vrd_errors)\n skin=re.search(",1)
  for old in ['part_knee.smd','part_knee_jackboots.smd','part_knee_combatboots.smd','physics.smd']:text=text.replace(old,sourcefile(old))
 texts[name]=text.encode()
texts['KNOWN_ISSUES.md']=('''# V35: известные ограничения

Сокращены имена и пути, переписаны ссылки и нормализованы bodygroup-блоки QC. Пользовательский лог V34 показывал остановку `unknown command "studio"` после нижних частей; V35 удаляет однострочные bodygroup-записи. Настоящий StudioMDL и игра здесь не запускались, устранение всех ошибок компиляции не подтверждено.

Геометрия не ремонтировалась переименованием: прежние дефекты подкладки/ремней и прочие ограничения остаются.

'''+(B/'KNOWN_ISSUES.md').read_text()).encode()
texts['README.md']='''# V35 — короткие имена, обычная компиляция

Один полный архив. V30/V32/V33/V34 отдельно не нужны, патчи накладывать не нужно.

1. Распакуйте в короткую папку, например `D:\\gr35`.
2. Скопируйте `v35/addon/materials/` в `GarrysMod/garrysmod/materials/`.
3. В Crowbar выберите нужный `model.qc` из `v35/modelsrc/`. StudioMDL — ваш подходящий компилятор Garry’s Mod, Game directory — папка с `gameinfo.txt`.

Пример SEC male_04 service: `modelsrc/h/m04/sec/svc/model.qc`. Полевой вариант: `modelsrc/h/m04/army/fld/model.qc`. Киборг: `modelsrc/cyb/model.qc`.

Результат SEC: `models/gr/v35/h/m04/sec/svc.mdl`. Материалы: `materials/models/gr/v35/`. Не проверяйте старую модель V34 вместо новой V35.

Обозначения: h — человек; m04/m07/m09 — личность; svc — служебный комплект; fld — поле; of/par — офис/парад; cyb — киборг. lo — низ; sh/jb/cb — туфли/сапоги/берцы; std/off/gen — обычные/офицерские/генеральские лампасы. pal — палитра; legs — низ; eye_l/r — глаза; face_n — нормаль лица. Таблица всех переименований — `names.csv`.

QC упорядочены: настройки, базовая геометрия/мимика, все бодигруппы подряд, скины, привязки/процедурные кости, анимации, физика. Порядок вариантов и номера бодигрупп сохранены. В QC каждая запись `studio`/`blank` находится на отдельной строке внутри своего `$bodygroup`. Прежние однострочные группы uniform/cap/belt развёрнуты. SMD/VMT/VTF и все их ссылки согласованно переименованы. Вершины, UV, веса, скелеты, VTA и байты VTF сохранены.

Наколенники male_04 army field: lowerbody 0–2 → knee 0; 3–5 → knee 1; 6–8 → knee 2; knee 3 — снять. Автоматической связи бодигрупп нет. Новые наколенники остальных личностей не создавались.

Это исходники для тестовой компиляции. Геометрические дефекты V34 не устранены переименованием. Native StudioMDL и игра здесь не запускались. Читайте `KNOWN_ISSUES.md`; при следующей ошибке нужен полный лог.

Python для Crowbar не нужен. Необязательная проверка: `python validate_inputs.py --hashes`. Материалы можно установить штатным `install_materials.py --game "ПАПКА_С_gameinfo.txt"`.
'''.encode()
buf=io.StringIO();w=csv.writer(buf);w.writerow(['v34_path','v35_path']);w.writerows(maprows);texts['names.csv']=buf.getvalue().encode();buf=io.StringIO();w=csv.writer(buf);w.writerow(['variant','qc','modelname'])
for row in newidx['variants']:w.writerow([row['variant'],row['qc'],row['modelname']])
texts['paths.csv']=buf.getvalue().encode()
(D/'index.json').write_bytes(texts['index.json']);(D/'README.md').write_bytes(texts['README.md']);(D/'KNOWN_ISSUES.md').write_bytes(texts['KNOWN_ISSUES.md']);(D/'names.csv').write_bytes(texts['names.csv']);(D/'paths.csv').write_bytes(texts['paths.csv'])
# Names and limits are verified before any file enters the ZIP.
resources=[n for n in plans if PurePosixPath(n).suffix in ['.smd','.vmt','.vtf']];maxbase=max(len(PurePosixPath(n).name.encode('ascii')) for n in resources);assert maxbase<=31
maxruntime=max(len(n[len('addon/materials/'):].removesuffix('.vmt').removesuffix('.vtf').encode()) for n in plans if n.startswith('addon/materials/'));assert maxruntime<=63
assert all(len(r['modelname'].encode())<=63 for r in newidx['variants'])
print('V35_NAMES',len(plans),'max_resource_basename',maxbase,'max_runtime_material_texture_path',maxruntime,flush=True)
oldrows={r['variant']:r for r in idx['variants']};manifest=[];SMD=VTF=0
with zipfile.ZipFile(Z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for i,(new,plan) in enumerate(sorted(plans.items())):
  old=plan['source'];p=B/old;mode=plan['mode']
  if mode=='raw':
   z.write(p,'v35/'+new)
   with p.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
   size=p.stat().st_size
   if p.suffix=='.vtf':VTF+=1
  else:
   data=p.read_bytes()
   if mode=='vmt':out=vmt(data)
   elif mode=='vrd':out=fix_vrd_references(data)
   elif mode=='qc':out=qc(data,oldrows[plan['row']])
   else:out=smd(data,oldrows[plan['row']],p.name);SMD+=1
   z.writestr('v35/'+new,out);h=digest(out);size=len(out)
  manifest.append({'path':new,'bytes':size,'sha256':h})
  if i%200==0:print('V35_PACK_PROGRESS',i,flush=True)
 for new,data in sorted(texts.items()):z.writestr('v35/'+new,data);manifest.append({'path':new,'bytes':len(data),'sha256':digest(data)})
 meta={'version':'v35','qc_sets':16,'compiler_executed_here':False,'runtime_accepted':False,'files':manifest};mb=(json.dumps(meta,indent=2)+'\n').encode();z.writestr('v35/manifest.json',mb)
(D/'manifest.json').write_bytes(mb)
report={'version':'v35','archive_temporary_path':str(Z),'resource_basename_max_bytes':maxbase,'runtime_material_texture_path_max_bytes':maxruntime,'modelname_max_bytes':max(len(r['modelname']) for r in newidx['variants']),'source_smd_files':SMD,'vtf_files':VTF,'vmt_files':len(matmap),'qc_sets':16,'file_map_count':len(maprows),'compiled':False,'runtime_accepted':False};(D/'BUILD_REPORT.json').write_text(json.dumps(report,indent=2)+'\n');print('V35_FULL_ZIP_BUILT',Z.stat().st_size,flush=True)
