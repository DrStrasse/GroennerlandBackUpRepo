"""User-requested human output basenames only; full ordinary archive, not patch.
Keep folders/materials/all meshes/rig/skins untouched. All other QC bytes exact.
"""
from pathlib import Path
import sys,os,re,json,csv,io,shutil,hashlib,zipfile,subprocess
R=Path('/home/user');B=Path('/var/tmp/gr40/release/v35');Q=Path('/var/tmp/gr41');D=Q/'release/v35';Z=Q/'sources_v35.zip';REV='approved_officers_named_models';Q.mkdir(parents=True,exist_ok=True);assert not D.exists() and not Z.exists();D.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(B,D,copy_function=os.link)
def write(path,data):
 path.parent.mkdir(parents=True,exist_ok=True)
 if path.exists():path.unlink()
 path.write_bytes(data) if isinstance(data,bytes) else path.write_text(data)
def cp(a,b):write(b,a.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
index=json.loads((B/'index.json').read_text());changes=[]
for row in index['variants']:
 if not row['folder'].startswith('modelsrc/h/'):continue
 folder=Path(row['folder']);who,dept,role=folder.parts[2:5];base='m'+str(int(who[1:]))+'_'+dept+'_'+role+'.mdl';old=row['modelname'];new=str(Path(old).parent/base);rel=row['qc'];text=(B/rel).read_text();pattern=r'(?m)^(\$modelname\s+")([^"\n]+)("[^\n]*)$';m=re.search(pattern,text);assert m and m[2]==old;newtext=text[:m.start(2)]+new+text[m.end(2):];assert re.sub(pattern,r'\1MODEL_PLACEHOLDER\3',newtext)==re.sub(pattern,r'\1MODEL_PLACEHOLDER\3',text);write(D/rel,newtext);row['modelname']=new;changes.append({'variant':row['variant'],'qc':rel,'old':old,'new':new,'basename':base,'all_other_QC_bytes_exact':True})
assert len(changes)==15 and len({x['basename'] for x in changes})==15;index.update(revision=REV,human_output_basename_pattern='m{4|7|9}_{army|fg|orpo|sec}_{svc|fld}.mdl');write(D/'index.json',json.dumps(index,ensure_ascii=False,indent=2)+'\n')
s=io.StringIO();w=csv.writer(s);w.writerow(['variant','qc','old_modelname','new_modelname'])
for row in changes:w.writerow([row['variant'],row['qc'],row['old'],row['new']])
write(D/'MODELNAME_CHANGES.csv',s.getvalue())
s=io.StringIO();w=csv.writer(s);w.writerow(['variant','qc','modelname'])
for row in index['variants']:w.writerow([row['variant'],row['qc'],row['modelname']])
write(D/'paths.csv',s.getvalue())
# Independent narrow-scope audit BEFORE changing descriptive package metadata.
allowed={x['qc'] for x in changes}|{'index.json','paths.csv'};difference=[]
for old in B.rglob('*'):
 if not old.is_file():continue
 rel=str(old.relative_to(B));new=D/rel;assert new.is_file()
 if sha(old)!=sha(new):assert rel in allowed,('Unexpected source change',rel);difference.append(rel)
assert len(difference)==17
oldzip=Path('/var/tmp/gr40/sources_v35.zip');assert sha(oldzip)=='ca4002fe9b63fa90e5c7157a0624b2c4f5e4b23ee94b3e428b117d0e9a383332'
with zipfile.ZipFile(oldzip) as z:
 for item in z.infolist():
  if item.is_dir():continue
  rel=Path(item.filename).relative_to('v35');assert sha(B/rel)==hashlib.sha256(z.read(item)).hexdigest(),('Previous full source tree mutated',str(rel))
qa={'status':'PASS_HUMAN_MODELNAME_ONLY_SOURCE_CHANGE','revision':REV,'human_QC_changed':15,'unique_human_basenames':15,'changes':changes,'all_SMD_VTF_VMT_VTA_VRD_physics_animation_files_byte_exact':True,'all_other_QC_bytes_exact':True,'all_material_search_paths_unchanged':True,'old_bodygroup_and_skin_indices_unchanged':True,'cyborg_modelname_and_all_cyborg_inputs_unchanged':True,'collector_and_compile_tools_follow_updated_index':True,'previous_archive_sha256':sha(oldzip),'compiler_executed':False,'runtime_accepted':False};write(D/'MODELNAME_QA.json',json.dumps(qa,ensure_ascii=False,indent=2)+'\n');write(Q/'MODELNAME_QA.json',json.dumps(qa,ensure_ascii=False,indent=2)+'\n')
intro='''# V35 — понятные имена скомпилированных человеческих моделей

**Текущая ревизия `approved_officers_named_models`. Полный обычный архив, не патч.** Распаковать в новую пустую папку, старые архивы не нужны.

По просьбе пользователя изменён только basename в `$modelname` пятнадцати человеческих QC. Вместо одинакового `svc.mdl` или `fld.mdl` теперь видны лицо, ведомство и комплект:

```text
m4_army_svc.mdl    m7_army_svc.mdl    m9_army_svc.mdl
m4_fg_svc.mdl      m7_fg_svc.mdl      m9_fg_svc.mdl
m4_orpo_svc.mdl    m7_orpo_svc.mdl    m9_orpo_svc.mdl
m4_sec_svc.mdl     m7_sec_svc.mdl     m9_sec_svc.mdl
m4_army_fld.mdl    m7_army_fld.mdl    m9_army_fld.mdl
```

Например, теперь `$modelname "gr/v35/h/m04/army/m4_army_svc.mdl"`. **Папки не переносились, `$cdmaterials` не менялся.** Пути материалов, скелеты, все меши, ткань, очки, повязки, кобура (+4 мм), скины, bodygroup и плита киборга оставлены побайтно прежними. Имя киборга не менялось.

Полная таблица — `MODELNAME_CHANGES.csv`; `paths.csv` и `index.json` обновлены. `compile_all.py` / `collect_compiled.py` берут выходные пути из обновлённого index, поэтому ожидают новые имена и соответствующие `.vvd` / `.vtx` / `.phy`. Если вы уже прописывали старые MDL-пути в Lua или спавнлистах, замените их по таблице. Старые скомпилированные `svc.mdl` / `fld.mdl` в папке игры не являются новой сборкой.

По сравнению с предыдущей полной поставкой только 15 `$modelname` и описательная метаинформация изменены; все исходные SMD/VTF/VMT/VTA/VRD/физика/анимации побайтно сохранены. Нативный StudioMDL и игра здесь НЕ запускались. По-прежнему требуется современный GMod StudioMDL с лимитом64 материалов.

---

## Содержимое и инструкция предыдущей полной ревизии

'''
write(D/'README.md',intro+(B/'README.md').read_text());write(D/'FINAL_CHANGES.md',intro+(B/'FINAL_CHANGES.md').read_text())
final=json.loads((B/'FINAL_QA.json').read_text());final.update(revision=REV,human_modelname_QC_changed=15,unique_human_model_basenames=15,modelname_changes='MODELNAME_CHANGES.csv',all_original_SMD_materials_animations_byte_exact_vs_previous_release=True);write(D/'FINAL_QA.json',json.dumps(final,indent=2)+'\n')
# Real delivered validator, no hashes until the new metadata/manifest is finalized.
proc=subprocess.run([sys.executable,str(D/'validate_inputs.py'),'--report',str(Q/'DEPENDENCY_VALIDATION.json')],capture_output=True,text=True);write(Q/'dependency_validator.log',proc.stdout+proc.stderr);assert proc.returncode==0,proc.stdout[-5000:]+proc.stderr;cp(Q/'DEPENDENCY_VALIDATION.json',D/'SOURCE_VALIDATION.json');cp(Q/'dependency_validator.log',D/'SOURCE_VALIDATION.log')
entries=[{'path':str(f.relative_to(D)),'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(D.rglob('*')) if f.is_file() and f.name!='manifest.json'];write(D/'manifest.json',json.dumps({'version':'v35','revision':REV,'qc_sets':16,'compiler_executed_here':False,'runtime_accepted':False,'files':entries},indent=2)+'\n')
proc=subprocess.run([sys.executable,str(D/'validate_inputs.py'),'--hashes','--report',str(Q/'FINAL_DELIVERED_VALIDATION.json')],capture_output=True,text=True);write(Q/'FINAL_DELIVERED_VALIDATOR.log',proc.stdout+proc.stderr);assert proc.returncode==0,proc.stdout[-5000:]+proc.stderr
with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for f in sorted(D.rglob('*')):
  if f.is_file():z.write(f,'v35/'+str(f.relative_to(D)))
expected={'v35/'+x['path']:x for x in entries}
with zipfile.ZipFile(Z) as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(expected)+1
 for info in z.infolist():
  with z.open(info) as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  if info.filename=='v35/manifest.json':assert h==sha(D/'manifest.json')
  else:e=expected[info.filename];assert h==e['sha256'] and info.file_size==e['bytes']
receipt={'version':'v35','revision':REV,'archive_temporary_path':str(Z),'bytes':Z.stat().st_size,'sha256':sha(Z),'archive_members':len(expected)+1,'all_archive_members_independently_hashed':True,'source_sets':16,'source_validation':'PASS','requires_older_package':False,'compiler_executed':False,'runtime_accepted':False,'status':'PASS_READY_FOR_GITHUB_PUBLICATION'};write(Q/'PACKAGE_VERIFICATION.json',json.dumps(receipt,indent=2)+'\n')
C=R/'compile/v35'
for name in ['README.md','FINAL_CHANGES.md','FINAL_QA.json','MODELNAME_QA.json','MODELNAME_CHANGES.csv','paths.csv','index.json','manifest.json','SOURCE_VALIDATION.json','SOURCE_VALIDATION.log']:cp(D/name,C/name)
cp(Q/'PACKAGE_VERIFICATION.json',C/'FINAL_PACKAGE_VERIFICATION.json');cp(Q/'FINAL_DELIVERED_VALIDATOR.log',C/'FINAL_DELIVERED_VALIDATOR.log');write(C/'SHA256SUMS.txt',receipt['sha256']+'  sources_v35.zip\n');print('NAMED_MODELS_FULL_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
