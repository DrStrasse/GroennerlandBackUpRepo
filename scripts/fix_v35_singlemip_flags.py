"""Fix actual one-mip VTF header flags, not warning suppression.
Only flags bytes20..23 may change in eight VTFs; image/alpha bytes exact.
Rebuild one full ordinary source archive and add regression tests to validator.
"""
from pathlib import Path
import os,sys,json,re,struct,hashlib,shutil,subprocess,zipfile,ast
R=Path('/home/user');B=Path('/var/tmp/gr41/release/v35');Q=Path('/var/tmp/gr42');D=Q/'release/v35';Z=Q/'sources_v35.zip';REV='named_models_vtf_singlemip_flags_fix1';Q.mkdir(parents=True,exist_ok=True);assert not D.exists() and not Z.exists();D.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(B,D,copy_function=os.link)
def write(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data) if isinstance(data,bytes) else p.write_text(data)
def cp(a,b):write(b,a.read_bytes())
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
NOMIP=0x100;NOLOD=0x200;fixes=[];files=sorted((B/'addon/materials').rglob('*.vtf'));levels={}
for src in files:
 old=src.read_bytes();assert old[:4]==b'VTF\0' and len(old)>=80;flags=struct.unpack_from('<I',old,20)[0];mips=old[56];levels[str(mips)]=levels.get(str(mips),0)+1
 if mips!=1 or flags&(NOMIP|NOLOD)==NOMIP|NOLOD:continue
 new=bytearray(old);struct.pack_into('<I',new,20,flags|NOMIP|NOLOD);new=bytes(new);assert old[:20]==new[:20] and old[24:]==new[24:];header_size=struct.unpack_from('<I',old,12)[0];assert old[header_size:]==new[header_size:];rel=src.relative_to(B);write(D/rel,new);fixes.append({'path':str(rel),'mip_levels':1,'flags_before':hex(flags),'flags_after':hex(flags|NOMIP|NOLOD),'only_flags_field_changed':True,'all_bytes_outside_20_23_identical':True,'image_alpha_payload_sha256':hashlib.sha256(old[header_size:]).hexdigest(),'full_old_sha256':hashlib.sha256(old).hexdigest(),'full_new_sha256':hashlib.sha256(new).hexdigest()})
assert len(fixes)==8
helper='''def vtf_mip_header_errors(head):
 """Source VTF header/one-mip flag consistency; no payload mutation."""
 if len(head)<80 or head[:4]!=b'VTF\\0':return ['Invalid/truncated VTF header']
 w,h=struct.unpack_from('<HH',head,16)
 if not w or not h:return ['Invalid VTF dimensions']
 flags=struct.unpack_from('<I',head,20)[0];mips=head[56];out=[]
 if not mips:out.append('VTF has zero mip levels')
 if mips==1:
  if not flags&0x100:out.append('Single-mip VTF missing NoMIP flag')
  if not flags&0x200:out.append('Single-mip VTF missing NoLOD flag')
 return out

'''
validator=(B/'validate_inputs.py').read_text();marker='p=argparse.ArgumentParser();';assert validator.count(marker)==1;validator=validator.replace(marker,helper+marker,1)
scan='''# Whole archive VTF scan, including unreferenced swatches and shared accessories.
vtf_scan={'files_checked':0,'single_mip_files':0,'errors':[]}
for vf in sorted((root/'addon/materials').rglob('*.vtf')):
 with vf.open('rb') as f:vh=f.read(80)
 vtf_scan['files_checked']+=1
 if len(vh)>=80 and vh[56]==1:vtf_scan['single_mip_files']+=1
 for ve in vtf_mip_header_errors(vh):
  msg=str(vf.relative_to(root))+': '+ve;allerrors.append(msg);vtf_scan['errors'].append(msg)
print('VTF_HEADER_AUDIT',vtf_scan['files_checked'],'files,',vtf_scan['single_mip_files'],'single-mip,',len(vtf_scan['errors']),'errors',flush=True)
'''
assert validator.count('if a.hashes:')==1;validator=validator.replace('if a.hashes:',scan+'\nif a.hashes:',1);validator=validator.replace("'hashes_checked':a.hashes,","'hashes_checked':a.hashes,'vtf_header_audit':vtf_scan,");write(D/'validate_inputs.py',validator)
# Run the EXACT delivered helper in isolated tests (no CLI validator execution).
ns={'struct':struct};exec(compile(helper,'delivered_vtf_header_helper','exec'),ns);check=ns['vtf_mip_header_errors'];tests=[]
for label,mips,flags,expected in [('missing_both',1,0,2),('missing_NoLOD',1,NOMIP,1),('missing_NoMIP',1,NOLOD,1),('both_correct',1,NOMIP|NOLOD,0),('both_correct_with_alpha',1,0x2000|NOMIP|NOLOD,0),('normal_preserved',1,0x80|NOMIP|NOLOD,0),('real_mip_chain',10,0,0),('zero_levels',0,0,1)]:
 head=bytearray(80);head[:4]=b'VTF\0';struct.pack_into('<HHI',head,16,16,16,flags);head[56]=mips;errors=check(bytes(head));assert len(errors)==expected,(label,errors);tests.append({'test':label,'passed':True,'expected_errors':expected})
assert len(check(b'VTF\0'))==1;tests.append({'test':'truncated_header','passed':True,'expected_errors':1})
for src in files:
 new=(D/src.relative_to(B)).read_bytes();assert not check(new[:80]),str(src)
# Narrow-source audit: all QC, model data, materials definitions, names and all
# unaffected textures are byte exact. Existing mip-chain textures not touched.
allowed={x['path'] for x in fixes}|{'validate_inputs.py'}
for src in B.rglob('*'):
 if not src.is_file():continue
 rel=str(src.relative_to(B));assert (D/rel).is_file()
 if sha(src)!=sha(D/rel):assert rel in allowed,rel
oldzip=Path('/var/tmp/gr41/sources_v35.zip');assert sha(oldzip)=='5e67870c2d36a7dd367cea407c2d2b36a01a1843cf7aa4004f86d77d64806915'
with zipfile.ZipFile(oldzip) as z:
 for info in z.infolist():
  if info.is_dir():continue
  rel=Path(info.filename).relative_to('v35');assert sha(B/rel)==hashlib.sha256(z.read(info)).hexdigest(),('Previous tree modified',str(rel))
report={'status':'PASS_SINGLE_MIP_VTF_HEADER_FIX_AND_REGRESSION_TESTS','revision':REV,'total_VTF_checked':len(files),'mip_level_histogram':levels,'fixed_VTF':fixes,'fixed_count':len(fixes),'remaining_single_mip_flag_errors':0,'regression_tests':tests,'all_image_alpha_payload_bytes_unchanged':True,'all_QC_modelnames_SMD_VMT_VRD_VTA_physics_animations_byte_exact':True,'existing_multimip_VTF_byte_exact':True,'not_specific_to_m07_m09_shared_accessories':True,'native_compiler_executed':False,'game_executed':False,'warning_absence_in_native_log_not_claimed':True};write(D/'VTF_SINGLE_MIP_FIX_REPORT.json',json.dumps(report,indent=2)+'\n');write(Q/'VTF_SINGLE_MIP_FIX_REPORT.json',json.dumps(report,indent=2)+'\n')
index=json.loads((B/'index.json').read_text());index['revision']=REV;write(D/'index.json',json.dumps(index,ensure_ascii=False,indent=2)+'\n');final=json.loads((B/'FINAL_QA.json').read_text());final.update(revision=REV,vtf_files_audited=len(files),single_mip_VTF_header_flags_fixed=8,remaining_single_mip_flag_errors=0,all_texture_image_alpha_payload_bytes_preserved=True,vtf_regression_tests_passed=9);write(D/'FINAL_QA.json',json.dumps(final,indent=2)+'\n')
intro='''# V35 — исправление флагов одномиповых VTF

**Ревизия `named_models_vtf_singlemip_flags_fix1`. Полный обычный архив, не патч.** Имена `m4_… / m7_… / m9_…` сохранены.

Пользователь обнаружил предупреждения StudioMDL `VTF with 1 mip level and without NoLOD/NoMIP flag! Fixing..`. Это реальный дефект заголовков наших одномиповых файлов, а не причина менять лица M07/M09. Аудит всех **262 VTF** нашёл **8** таких файлов: четыре очковых, три общих повязки и прежнюю однотонную полевую текстуру.

В этих восьми VTF выставлены **NoMIP (0x100)** и **NoLOD (0x200)**. Сохранены все остальные флаги; разрешены изменения только байтов20–23 поля flags. Пиксели, альфа, размер, формат, единственный mip и все данные за пределами поля flags побайтно прежние. Текстуры с полноценными mip-цепочками, в том числе принятое сукно, не изменялись. Это приведение заголовка в соответствие фактической структуре, а не отключение предупреждений.

`validate_inputs.py` теперь проверяет **каждый VTF**, включая неиспользуемые напрямую; такие файлы приводят к FAIL, а не пропускаются. Девять регрессионных тестов покрывают отсутствие обоих/каждого флага, корректные флаги, альфа/normal-флаги, настоящую mip-цепочку, нулевое число уровней и обрезанный заголовок. Отчёт: `VTF_SINGLE_MIP_FIX_REPORT.json`.

## ВАЖНО: обновите материалы в папке игры перед компиляцией

Недостаточно заменить только QC/распаковать исходники. StudioMDL загружает VTF из настроенного `-game`; старые копии в `garrysmod/materials/models/gr/v35` могут остаться от предыдущей установки.

Из новой папки `v35` запустите:

```text
python install_materials.py --game "ПУТЬ_К_GarrysMod/garrysmod"
python install_materials.py --game "ПУТЬ_К_GarrysMod/garrysmod" --verify-only
```

Скрипт заменяет только материалы namespace `models/gr/v35`, сверяет содержимое по SHA-256. Альтернатива — скопировать содержимое `addon/materials/` в `garrysmod/materials/` **с заменой файлов**, сохранив подпапки. Перезапустите компиляцию после обновления.

**Нативный StudioMDL здесь НЕ запускался.** Исходниковая проверка доказывает исправление указанной несогласованности; отсутствие предупреждений в новом нативном логе подтвердит ваша компиляция. Если они сохранятся после `--verify-only`, нужен полный лог с контекстом путей материалов.

Все QC, модели, исходные имена, пути материалов, геометрия, очки, повязки, ткань, кобура, скины, скелеты и плита киборга сохранены относительно предыдущего комплекта.

---

## Предыдущий состав и инструкция

''';write(D/'README.md',intro+(B/'README.md').read_text());write(D/'FINAL_CHANGES.md',intro+(B/'FINAL_CHANGES.md').read_text())
write(D/'KNOWN_ISSUES.md','''# Текущее исправление VTF

Все262VTF проверены, восемь одномиповых файлов получили согласованные NoMIP/NoLOD. Перед повторной компиляцией ОБЯЗАТЕЛЬНО обновить материалы в папке самой игры (см. README), не только исходники QC. Нативное отсутствие предупреждений здесь не проверялось. Остальные унаследованные ограничения сохранены ниже.

'''+(B/'KNOWN_ISSUES.md').read_text())
p=subprocess.run([sys.executable,str(D/'validate_inputs.py'),'--report',str(Q/'DEPENDENCY_VALIDATION.json')],capture_output=True,text=True);write(Q/'dependency_validator.log',p.stdout+p.stderr);assert p.returncode==0,p.stdout[-5000:]+p.stderr;cp(Q/'DEPENDENCY_VALIDATION.json',D/'SOURCE_VALIDATION.json');cp(Q/'dependency_validator.log',D/'SOURCE_VALIDATION.log')
entries=[{'path':str(f.relative_to(D)),'bytes':f.stat().st_size,'sha256':sha(f)} for f in sorted(D.rglob('*')) if f.is_file() and f.name!='manifest.json'];write(D/'manifest.json',json.dumps({'version':'v35','revision':REV,'qc_sets':16,'compiler_executed_here':False,'runtime_accepted':False,'files':entries},indent=2)+'\n')
p=subprocess.run([sys.executable,str(D/'validate_inputs.py'),'--hashes','--report',str(Q/'FINAL_DELIVERED_VALIDATION.json')],capture_output=True,text=True);write(Q/'FINAL_DELIVERED_VALIDATOR.log',p.stdout+p.stderr);assert p.returncode==0,p.stdout[-5000:]+p.stderr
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
receipt={'version':'v35','revision':REV,'archive_temporary_path':str(Z),'bytes':Z.stat().st_size,'sha256':sha(Z),'archive_members':len(expected)+1,'all_archive_members_independently_hashed':True,'source_sets':16,'source_validation':'PASS','vtf_files_audited':len(files),'vtf_flag_errors_remaining':0,'regression_tests_passed':9,'requires_older_package':False,'compiler_executed':False,'runtime_accepted':False,'status':'PASS_READY_FOR_GITHUB_PUBLICATION'};write(Q/'PACKAGE_VERIFICATION.json',json.dumps(receipt,indent=2)+'\n')
C=R/'compile/v35'
for name in ['README.md','FINAL_CHANGES.md','KNOWN_ISSUES.md','FINAL_QA.json','VTF_SINGLE_MIP_FIX_REPORT.json','validate_inputs.py','index.json','manifest.json','SOURCE_VALIDATION.json','SOURCE_VALIDATION.log']:cp(D/name,C/name)
cp(Q/'PACKAGE_VERIFICATION.json',C/'FINAL_PACKAGE_VERIFICATION.json');cp(Q/'FINAL_DELIVERED_VALIDATOR.log',C/'FINAL_DELIVERED_VALIDATOR.log');write(C/'SHA256SUMS.txt',receipt['sha256']+'  sources_v35.zip\n');print('FULL_VTF_FLAGS_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
