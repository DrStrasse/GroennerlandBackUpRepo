"""One-shot targeted V35 full-archive revision. No SMD/QC/material edits.
Keep output namespace gr/v35 and conventional ZIP layout. Preserve original
archive, including LFS hardlink, and historical commit. No native compiler run.
"""
from pathlib import Path
import sys,json,zipfile,hashlib,copy
sys.path.insert(0,str(Path(__file__).parent));from v35_vrd import fix_vrd_references
R=Path('/home/user');D=R/'compile/v35';OLD=Path('/tmp/groennerland-v35-delivery/sources_v35.zip');OUT=Path('/tmp/groennerland-v35-fix1/sources_v35.zip');OUT.parent.mkdir(exist_ok=True);assert not OUT.exists()
with OLD.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()=='c90773cda9de50e4c70948b2671268834f7bc476ebef41b0deeb4092b30103d3'
NOTE='''## Исправление VRD — ревизия 1

Первоначальный V35 остановился у пользователя с `Missing control bone "GroenKnee_Shoes_L" for procedural bone "ValveBiped.Bip01_L_Calf"`. Это реальный неуспех компиляции; предыдущие проверки исходников не проверяли правила поиска VRD/XSI и пропустили его.

В `modelsrc/h/m04/army/fld/knee.vrd` исправлены только 12 ссылок на штатные кости в четырёх строках `<helper>`: `ValveBiped.Bip01_L/R_Thigh` → `Bip01_L/R_Thigh`, `ValveBiped.Bip01_L/R_Calf` → `Bip01_L/R_Calf`. Имена и порядок костей в SMD не меняются. Имена `GroenKnee_*`, порядок полей VRD, родительские связи, числовые триггеры и basepos сохранены. Все QC, SMD, VTA, VTF и VMT остались побайтно такими же, как в первоначальном V35.

Причина: поиск `IsGlobalBoneXSI` для костей с точкой использует суффикс после точки, а не полное имя. Кроме того, найденный код диагностики печатает имя helper и имя driver в обратном порядке относительно подписи ошибки — менять местами поля `<helper>` нельзя.

Добавлена проверка VRD в `validate_inputs.py`: однозначное разрешение ссылок по этому правилу, родители helper/driver, количество и конечность триггеров, отсутствие циклов. Отдельный регрессионный тест должен отклонять исходный VRD и принимать исправленный. Это проверка исходников/алгоритма поиска, **не запуск StudioMDL**. Успешная компиляция и поведение наколенников в игре пока не подтверждены.

Распакуйте этот полный архив в новую пустую папку, чтобы не перепутать с прежним V35. Пути, материалы и выходные модели по-прежнему `gr/v35`; другие версии/патчи не нужны.

'''
with zipfile.ZipFile(OLD) as src:
 replacements={};vrd='modelsrc/h/m04/army/fld/knee.vrd';before=src.read('v35/'+vrd);after=fix_vrd_references(before);assert before!=after
 assert len([1 for a,b in zip(before.splitlines(),after.splitlines()) if a!=b])==4
 replacements[vrd]=after
 validator=src.read('v35/validate_inputs.py').decode();validator=validator.replace('p=argparse.ArgumentParser()', (R/'scripts/v35_vrd.py').read_text()+'\np=argparse.ArgumentParser()',1)
 needle=' skin=re.search(';assert validator.count(needle)>=1
 validator=validator.replace(needle,' vrd_errors,vrd_checks=vrd_source_errors(root,r,text);errors.extend(vrd_errors)\n'+needle,1)
 compile(validator,'validate_inputs.py','exec');replacements['validate_inputs.py']=validator.encode()
 for name in ['README.md','KNOWN_ISSUES.md']:
  text=src.read('v35/'+name).decode();header,rest=text.split('\n',1);replacements[name]=(header+'\n\n'+NOTE+rest).encode()
 manifest=json.loads(src.read('v35/manifest.json'));manifest['revision']='vrd_fix1';manifest['native_compile_success_claimed']=False
 for row in manifest['files']:
  if row['path'] in replacements:
   data=replacements[row['path']];row.update(bytes=len(data),sha256=hashlib.sha256(data).hexdigest())
 replacements['manifest.json']=(json.dumps(manifest,indent=2)+'\n').encode()
 with zipfile.ZipFile(OUT,'w',compression=zipfile.ZIP_DEFLATED,compresslevel=6) as dst:
  for i,info in enumerate(src.infolist()):
   rel=info.filename.removeprefix('v35/');assert info.filename=='v35/'+rel
   if rel in replacements:dst.writestr(info.filename,replacements[rel])
   else:
    with src.open(info) as rf,dst.open(copy.copy(info),'w') as wf:
     while True:
      block=rf.read(1024*1024)
      if not block:break
      wf.write(block)
   if i%200==0:print('V35_VRD_REPACK',i,flush=True)
 for name,data in replacements.items():
  if name.endswith(('.md','.json')) or name=='validate_inputs.py':(D/name).write_bytes(data)
report={'version':'v35','revision':'vrd_fix1','archive_temporary_path':str(OUT),'baseline_sha256':'c90773cda9de50e4c70948b2671268834f7bc476ebef41b0deeb4092b30103d3','changed_members':list(replacements),'only_asset_changed':vrd,'changed_helper_lines':4,'shortened_bone_references':12,'qc_changes':0,'smd_changes':0,'vmt_vtf_vta_changes':0,'compiler_executed':False};(D/'VRD_FIX_BUILD.json').write_text(json.dumps(report,indent=2)+'\n');print('V35_VRD_FIXED_ARCHIVE_BUILT',OUT.stat().st_size,flush=True)
