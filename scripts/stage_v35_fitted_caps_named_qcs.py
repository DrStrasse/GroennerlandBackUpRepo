"""Full self-contained revision with descriptive QC filenames and fitted caps.
Build staging only; publication is separate, after showing actual-source previews.
"""
from pathlib import Path
import sys,os,shutil,re,json,csv,io,hashlib,subprocess,zipfile
R=Path('/home/user');B=Path('/var/tmp/gr42/release/v35');Q=Path('/var/tmp/gr43');D=Q/'release/v35';W=Q/'trial_overlay';REV='individual_caps_named_qc_mounts_fit1';assert not D.exists();D.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(B,D,copy_function=os.link)
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data) if isinstance(data,bytes) else p.write_text(data)
index=json.loads((B/'index.json').read_text());mapping={};renames=[]
for row in index['variants']:
 folder=Path(row['folder']);name='_'.join(folder.parts[2:])+'.qc' if folder.parts[1]=='h' else 'cyb_core_unified.qc';old=row['qc'];new=str(folder/name);assert Path(old).name=='model.qc';mapping[old]=new;renames.append({'variant':row['variant'],'old_qc':old,'new_qc':new,'modelname_unchanged':row['modelname'],'qc_content_sha256':sha(B/old)});(D/old).rename(D/new);row['qc']=new;row['local_files']=[name if x=='model.qc' else x for x in row['local_files']]
assert len(mapping)==16 and len(set(mapping.values()))==16
# Replace full paths in active docs/indices/tables, never generic blind replacement
# of local_files. Old diagnostic records remain clearly historical in the archive.
for p in list(D.rglob('*')):
 if not p.is_file() or p.suffix not in ['.json','.csv','.md','.txt','.py','.log'] or p.name in ['index.json','manifest.json']:continue
 text=p.read_text();new=text
 for old,n in mapping.items():new=new.replace(old,n)
 if p.name=='README.md':new=new.replace('нужный `model.qc`','нужный QC с именем лица и комплекта (см. `QC_FILENAME_CHANGES.csv`)')
 if new!=text:put(p,new)
runner=D/'compile_all.py';text=runner.read_text();assert text.count("input_hashes['model.qc']")==1;text=text.replace("input_hashes['model.qc']","input_hashes[qc.name]");put(runner,text);assert "'model.qc'" not in runner.read_text()
for p in W.rglob('*'):
 if p.is_file():put(D/p.relative_to(W),p.read_bytes())
index.update(revision=REV,qc_filename_pattern='m{04|07|09}_{army|fg|orpo|sec}_{svc|fld}.qc; cyb_core_unified.qc');put(D/'index.json',json.dumps(index,ensure_ascii=False,indent=2)+'\n')
s=io.StringIO();writer=csv.writer(s);writer.writerow(['variant','qc','modelname'])
for row in index['variants']:writer.writerow([row['variant'],row['qc'],row['modelname']])
put(D/'paths.csv',s.getvalue());s=io.StringIO();writer=csv.DictWriter(s,fieldnames=list(renames[0]));writer.writeheader();writer.writerows(renames);put(D/'QC_FILENAME_CHANGES.csv',s.getvalue())
trial=json.loads((Q/'CAP_MOUNT_TRIAL_REPORT.json').read_text());trial['status']='SOURCE_CHECKED_PENDING_USER_VISUAL_REVIEW';put(D/'CAP_MOUNT_FIT_REPORT.json',json.dumps(trial,indent=2)+'\n')
# Narrow, independent source audit: all QC bytes preserved despite actual rename.
for row in renames:assert sha(D/row['new_qc'])==row['qc_content_sha256'] and not (D/row['old_qc']).exists()
assert len(list(D.rglob('*.qc')))==16 and not list(D.rglob('model.qc'))
changed_smd={str(p.relative_to(W)) for p in W.rglob('*.smd')};assert len(changed_smd)==28
counts={'unchanged_other_SMD':0,'unchanged_VTF':0,'unchanged_VMT':0,'unchanged_VRD_VTA':0}
for p in B.rglob('*'):
 if not p.is_file():continue
 rel=str(p.relative_to(B))
 if p.suffix=='.qc':continue
 if p.suffix in ['.smd','.vtf','.vmt','.vrd','.vta'] and rel not in changed_smd:
  assert sha(p)==sha(D/rel),rel
  key={'.smd':'unchanged_other_SMD','.vtf':'unchanged_VTF','.vmt':'unchanged_VMT','.vrd':'unchanged_VRD_VTA','.vta':'unchanged_VRD_VTA'}[p.suffix];counts[key]+=1
assert counts['unchanged_VTF']==262
proc=subprocess.run([sys.executable,str(D/'compile_all.py'),'--dry-run','--include-known-blocked'],capture_output=True,text=True);assert proc.returncode==0,proc.stderr;plan=json.loads(proc.stdout);assert plan['selected_count']==16 and not plan['compiler_executed'];assert {r['qc'] for r in plan['plan']}==set(mapping.values());put(Q/'NAMED_QC_BUILD_PLAN.json',proc.stdout)
# Check runtime source of qc_sha256 is no longer hardcoded, not just dry-run.
import ast
ast.parse(runner.read_text());assert "'qc_sha256':input_hashes[qc.name]" in runner.read_text()
qa={'status':'PASS_SOURCE_ONLY','revision':REV,'actual_QC_renamed':16,'duplicate_generic_model_qc_files':0,'all_16_QC_contents_byte_exact':True,'output_MDL_names_and_folders_unchanged':True,'compile_all_receipt_hash_uses_actual_QC_filename':True,'compile_all_dry_run_including_known_blocked':16,'individually_fitted_cap_SMD':16,'mounting_loop_fitted_holsters':12,'complete_holster_position_not_moved':True,'preserved_inputs':counts,'geometry_report':'CAP_MOUNT_FIT_REPORT.json','QC_map':'QC_FILENAME_CHANGES.csv','native_compiler_executed':False,'game_executed':False,'visual_approval_pending':True};put(D/'QC_RENAME_AND_FIT_QA.json',json.dumps(qa,indent=2)+'\n')
intro='''# V35 — отдельная посадка фуражек и понятные имена самих QC

Полный самостоятельный архив; распаковать в новую пустую папку. Старые архивы не нужны.

- Фуражки `cap_of` / `cap_pa` male_07 и male_09 подогнаны отдельно по верхней части каждой головы, во всех четырёх ведомствах. Male_04 не менялся. Металлический знак перенесён как жёсткая деталь, без растяжения.
- Исправлено прилегание концов двух задних петель к корпусу закрытой кобуры. В исходнике не выявлен отдельный видимый меш пистолета: это не заявление о подгонке скрытого оружия. Сама кобура, клапан и ранее согласованное положение не сдвигались.
- Переименованы **физические файлы всех16QC**: например `m07_sec_svc.qc`, `m09_fg_svc.qc`, `m04_army_fld.qc`; киборг — `cyb_core_unified.qc`. Старых дубликатов `model.qc` нет. Содержимое QC побайтно прежнее, включая читаемые имена выходных MDL. Обновлены index, пути и runner: хеш QC в квитанции компиляции теперь берётся по настоящему имени.
- Все262VTF из предыдущего исправления NoMIP/NoLOD сохранены побайтно. ТканьB, очки, повязки, скелеты, веса, skin/bodygroup индексы и плита киборга сохранены.

Таблица актуальных путей: `paths.csv`. Переименования: `QC_FILENAME_CHANGES.csv`. Геометрия: `CAP_MOUNT_FIT_REPORT.json`. Проверки: `QC_RENAME_AND_FIT_QA.json`. Старые отчёты ниже/рядом описывают исторические этапы, а не отменяют изменения этой ревизии.

В Crowbar выбирайте файл с новым именем. Например `modelsrc/h/m07/sec/svc/m07_sec_svc.qc`. Перед нативной сборкой установите материалы новой папкиv35 в реальную папку игры:

```text
python install_materials.py --game "ПУТЬ_К_GarrysMod/garrysmod"
python install_materials.py --game "ПУТЬ_К_GarrysMod/garrysmod" --verify-only
```

**Это проверки исходников и Blender-рендеры, не успешная нативная компиляция или проверка в игре.** Нужен современный GMod StudioMDL с лимитом64материалов. Известные ограничения в `KNOWN_ISSUES.md` остаются.

---

## Предыдущая история поставки

'''
put(D/'README.md',intro+(D/'README.md').read_text());put(D/'FINAL_CHANGES.md',intro+(D/'FINAL_CHANGES.md').read_text());final=json.loads((D/'FINAL_QA.json').read_text());final.update(revision=REV,qc_filename_fit_qa='QC_RENAME_AND_FIT_QA.json',individual_cap_source_files=16,rear_loop_contact_source_files=12,all_original_SMD_materials_animations_byte_exact_vs_previous_release=False,compiler_executed=False,runtime_accepted=False);put(D/'FINAL_QA.json',json.dumps(final,indent=2)+'\n')
for label,args in [('SOURCE_VALIDATION',[]),('FINAL_DELIVERED_VALIDATION',['--hashes'])]:
 if args:
  entries=[{'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(D.rglob('*')) if p.is_file() and p.name!='manifest.json'];put(D/'manifest.json',json.dumps({'version':'v35','revision':REV,'qc_sets':16,'compiler_executed_here':False,'runtime_accepted':False,'files':entries},indent=2)+'\n')
 proc=subprocess.run([sys.executable,str(D/'validate_inputs.py'),*args,'--report',str(Q/(label+'.json'))],capture_output=True,text=True);put(Q/(label+'.log'),proc.stdout+proc.stderr);assert proc.returncode==0,proc.stdout[-4000:]+proc.stderr
 if not args:put(D/'SOURCE_VALIDATION.json',(Q/(label+'.json')).read_bytes());put(D/'SOURCE_VALIDATION.log',proc.stdout+proc.stderr)
print('FITTED_CAPS_NAMED_QCS_SOURCE_STAGED_AND_VERIFIED',json.dumps(qa),flush=True)
