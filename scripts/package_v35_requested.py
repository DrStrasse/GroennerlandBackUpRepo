"""One complete V35 revision containing only the three authorized mesh repairs.
Writes changed intermediates first, then frees those throwaway files to fit
limited tmpfs; published archives, originals and historical LFS objects kept.
"""
from pathlib import Path
import json,zipfile,csv,io,hashlib,copy
R=Path('/home/user');D=R/'compile/v35';A=Path('/tmp/groennerland-v35-fix1/sources_v35.zip');T=Path('/tmp/groennerland-v35-fittings');T.mkdir(exist_ok=True);Z=T/'sources_v35.zip';assert not Z.exists();G=Path('/tmp/gr-fit/modified');scope=json.loads((D/'REQUESTED_SCOPE_QA.json').read_text());assert scope['allowed_source_files']==36 and scope['all_unselected_vertex_lines_byte_identical'];recs=json.loads(Path('/tmp/gr-fit/build_report.json').read_text());assert len(recs)==36
with A.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='ed86a5eadfefc271bdfd436de30c91162fc17b5159f71245cc0f29f9b368489d'
NOTE='''## Три точечные правки по замечаниям пользователя

1. У полевого солдата исправлена посадка поясного ремня/пряжки и кобуры. Полоса ремня подогнана к поверхности формы; добавлена локальная детализация только самой полосы, чтобы длинные грани не уходили под ткань. Подсумки и прочее снаряжение сохранены.
2. У киборга подогнан только нижний резервный блок `power` вместе с его креплением/индикатором. Задние силовые элементы и остальное оборудование не изменены. Исправление перенесено на urban/woodland/winter.
3. Шнуровка офицерских и генеральских берцев выровнена по передней поверхности голенищ во всех 15 человеческих комплектах (30 SMD). Веса изменены только у шнурков, по поверхности соответствующего берца. Сами берцы, манжеты, брюки и лампасы сохранены.

**Остальное не менялось:** все 16 QC и их порядок/формат, VRD, материалы/текстуры, скелеты/позы, анимации и незатронутые компоненты исходников сохранены. Изменены только 36 SMD в указанной области. Исходные UV не перенастраивались; UV новых вершин полосы ремня интерполированы в пределах прежней ячейки палитры. Исторические версии сохранены.

Архив по-прежнему полный, с обычными `v35/modelsrc/` и `v35/addon/materials/`. Патчи не нужны. Распакуйте в новую пустую папку и используйте прежние пути QC и вывода `gr/v35`.

Проверки исходников/поверхностей и нейтральные Blender-превью не равны нативной компиляции и проверке в игре. Новая компиляция StudioMDL/игра здесь не запускались. Пользовательские игровые скриншоты относятся к предыдущей сборке, не к этой правке.

'''
with zipfile.ZipFile(A) as src:
 meta=json.loads(src.read('v35/manifest.json'));entries={r['path']:dict(r) for r in meta['files']};mapping=dict(list(csv.reader(io.StringIO(src.read('v35/names.csv').decode())))[1:]);changes={mapping['modelsrc/'+r['file']]:r for r in recs};assert len(changes)==36
 docs={}
 for name in ['README.md','KNOWN_ISSUES.md']:
  first,rest=src.read('v35/'+name).decode().split('\n',1);docs[name]=(first+'\n\n'+NOTE+rest).encode()
 docs['FITTING_FIXES.md']=('# V35 — только три запрошенные правки\n\n'+NOTE).encode();docs['FITTING_SOURCE_QA.json']=(json.dumps(scope,indent=2)+'\n').encode()
 def register(rel,data):entries[rel]={'path':rel,'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()}
 changed_records=[]
 with zipfile.ZipFile(Z,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as dst:
  for dest,r in changes.items():
   p=G/r['file'];assert p.is_file();data=p.read_bytes();assert hashlib.sha256(data).hexdigest()==r['candidate_sha256'];old=(R/'compile/v34/modelsrc'/r['file']).read_bytes()
   def materialset(blob):
    lines=blob.splitlines();i=lines.index(b'triangles')+1;return set(lines[i:-1:4])
   om=materialset(old);nm=materialset(src.read('v35/'+dest));assert len(om)==len(nm)==1;(a,),(b,)=tuple(om),tuple(nm);assert a!=b
   data=data.replace(b'\n'+a+b'\n',b'\n'+b+b'\n');dst.writestr('v35/'+dest,data);register(dest,data);changed_records.append({'path':dest,'kind':r['kind'],'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest()})
   # Disposable regenerated intermediate only, never an original/accepted file.
   p.unlink()
  for i,info in enumerate(src.infolist()):
   rel=info.filename.removeprefix('v35/')
   if rel in changes or rel in docs or rel=='manifest.json':continue
   with src.open(info) as rf,dst.open(copy.copy(info),'w') as wf:
    while True:
     b=rf.read(1024*1024)
     if not b:break
     wf.write(b)
   if i%250==0:print('V35_FITTINGS_PACK',i,flush=True)
  for rel,data in docs.items():dst.writestr('v35/'+rel,data);register(rel,data);(D/rel).write_bytes(data)
  meta['revision']='requested_fittings1';meta['files']=list(entries.values());manifest=(json.dumps(meta,indent=2)+'\n').encode();dst.writestr('v35/manifest.json',manifest);(D/'manifest.json').write_bytes(manifest)
with Z.open('rb') as f:h=hashlib.file_digest(f,'sha256').hexdigest()
report={'version':'v35','revision':'requested_fittings1','baseline_commit':'57dc9e3ef4f4fc3040a7851d8611e671a44a2bcb','baseline_archive_sha256':'ed86a5eadfefc271bdfd436de30c91162fc17b5159f71245cc0f29f9b368489d','archive_temporary_path':str(Z),'bytes':Z.stat().st_size,'sha256':h,'changed_model_assets':36,'changed_assets':changed_records,'expected_new_members':len(entries)+1,'qc_changed':0,'materials_changed':0,'vrd_changed':0,'compiler_executed':False,'runtime_accepted':False};(D/'FITTING_BUILD.json').write_text(json.dumps(report,indent=2)+'\n');print('V35_REQUESTED_FITTINGS_FULL_ARCHIVE',report['bytes'],h,flush=True)
