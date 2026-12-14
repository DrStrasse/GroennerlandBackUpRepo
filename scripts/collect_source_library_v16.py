"""Verified existing/downloaded Drive project sources and flattened original model input sets.
Does not claim receipt of archives beyond the connector's 100 MiB private-download limit.
"""
from pathlib import Path
import hashlib,json,re,zipfile,shutil
R=Path(__file__).resolve().parents[1];O=R/'sources/v16';O.mkdir(parents=True,exist_ok=True);Q=R/'reports/v16';Q.mkdir(parents=True,exist_ok=True)
# IDs and MD5 values are from actual Drive list results, not inferred from filenames.
rows=[
('1MoQsJBDjHRcLzCjIqCFsPtd0QKPjUT3N','CWTC SuperSoldier.zip','c3a31f073830b2a65f77c0834425c6aa','google_drive/CWTC SuperSoldier.zip'),
('1fRqEL2p0W9BHtleI-6P5DGZ3wgP312R4','Groenner.zip','9daa667e150f29b2621384b9a7a722f5','google_drive/Groenner.zip'),
('1v91LIRtqt8bYHTA5KxRGKjUWv_gZatM0','GroennerOfficersUndScientists.zip','ddaf086f26a59ac0e65ff1687a6cc2c2','google_drive/GroennerOfficersUndScientists.zip'),
('1_j2Z8VhF5t-ecqFyuLj03_NYcjRA35WG','Groennerland OrdnungPolizei.zip','2b0ff151ba203da826b87620aa3d9211','google_drive/Groennerland OrdnungPolizei.zip'),
('1MfL5UqAcTcP6IYpuuM-Bl9_VoMAGtKMK','Groennerland Wehrmacht.zip','74378059f7f11108ec25752c57f4d7bf','google_drive/Groennerland Wehrmacht.zip'),
('1vPDK8M6sTqJUoH7eTIC2rKLPXo9excu0','males_dec.zip','644f9eaca7b082767aa4c482b1ac6688','google_drive/males_dec.zip'),
('1SE0Yvsl5xbDVsBFou9myZ9Dp9C246471','AGroenner_workbench.blend','ee4f4f21f0950a523c6c4b7b200b807d','groenner_output/AGroenner_workbench.blend'),
('1IAuVBxP25w4MgkWqFQQxzQPC8LOqFlQJ','Army_workbench.blend','bdcd74178562d5fa027203ebfa146079','forces_output/army/army_workbench.blend'),
('1gqpgDWTAFPzEHXNCVMsrso5qUOHRzLqa','CWTC_workbench.blend','c5d8c6f3f0e8bd2cabf106f513962409','forces_output/cwtc/cwtc_workbench.blend'),
('1JT7b8VpRm0JIVhtUMuKqdqXaKgXtdj52','Groenner_SMD_workbench.blend','369e60957171fed968220691aa65146d','output/Groenner_SMD_workbench.blend'),
('1Te77BlTzGrGvv1ndDj1rmHMTSda5Ipce','ORPO_workbench.blend','7426cfc9ce2097ecb935df4e9b201f31','forces_output/orpo/orpo_workbench.blend'),
('1wMPqMJp5OkOvq9BmKHkvBW6dZxZV2fvM','Military police.7z','3b51d6b1052c954ddfd6e2bdc32eb032','google_drive/Military police.7z'),
('1PZShBELvJMNbNx2Sx-dUVWfUfvJzFHKr','Lobsta Berets.zip','545100f40813491da7e7d2a1b40b8410','google_drive/Lobsta Berets.zip'),
('1nZz3DHA_doetxJQOEC18FSDVq14oUflG','Police Baton.7z','94160b589f93ffd0da8f5b2873719900','google_drive/Police Baton.7z'),
('1trxO5T2ZBBwLYNNiwKcnJYs7nj9v7jRU','Police Baton.zip','1aa4476f2a74113e1cc6ed8186e71e0f','google_drive/Police Baton.zip'),
('1UHYqmb0LJId_6X8AHKg7imMc7Y997OeY','PAC3_KGB_ANAL_CMB_MP.zip','31550766ac4abac8382070beb666e8af','google_drive/PAC3_KGB_ANAL_CMB_MP.zip'),
('1LxmhdpkjWQ9TpE8kWTeV1B-whMXU3OYz','36t1_body.tga','5d6e0e559e9526c19d4dba0d9378e0dd','google_drive/36t1_body.tga'),
('1S-731AxB1aWCiVx5VKcw_PoACraJthck','mp armband.txt','68ebbbdca263b82b148e3adc04be5e29','google_drive/mp armband.txt'),
('1c-SHpkmtjgvYgYZjoumM55xa52y5WNr_','nagrudnii zheton.txt','c4ca19ea6a7bf412a896d6b301809412','google_drive/nagrudnii zheton.txt')]
verified=[]
for id,name,md5,local in rows:
 p=R/local;assert p.is_file(),local;assert hashlib.md5(p.read_bytes()).hexdigest()==md5,local;verified.append({'drive_id':id,'name':name,'local':local,'bytes':p.stat().st_size,'md5':md5,'status':'LOCAL_BYTES_MATCH_DRIVE_MD5'})
p=R/'google_drive/GROENNERLAND 2036'
if p.exists():p.rename(p.with_name('GROENNERLAND 2036.docx'))
verified.append({'drive_id':'1TB-Om9I5QCeOthg0FiSh4l0r83TFh3cQ6SXuJ2fpWno','name':'GROENNERLAND 2036.docx','local':'google_drive/GROENNERLAND 2036.docx','status':'EXPORTED_FROM_NATIVE_DOC_AS_DOCX'})
missing=[{'drive_id':id,'name':n,'bytes':b,'md5':m,'status':'NOT_DOWNLOADED_PRIVATE_BINARY_OVER_CONNECTOR_100_MIB_LIMIT','link':'https://drive.google.com/file/d/'+id+'/view'} for id,n,b,m in [('1JQDwZ5J4M-wqVSn4FI77K6cs2Z7zN-Rc','KGB_Groenner.zip',204402039,'541b7366820c456bfea6071470ef84f2'),('1OSnZB1U1zSzJ0Fia9MPrr4AxtnpH8YsT','GroennerlandPart1.7z',162097324,'fabacc7134680bdfbd8d9e0412c04639'),('1aCKzKD0sX0sKCuq0HXPnA935tOW0v9vF','Male09FG.zip',120986593,'7f5666d194860bdef14ca35f30dce863')]]
inv={'verified_or_exported_project_sources':verified,'missing_project_archives':missing,'scope':'Relevant model project archives/workbenches/accessories and author notes. Unrelated music, GTA installers, software archives and personal documents are intentionally not copied or published. Other ambiguously named archives are not silently claimed as collected.'};(O/'DRIVE_SOURCES.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2));(Q/'drive_sources.json').write_text(json.dumps(inv,ensure_ascii=False,indent=2))
# Flatten ALL sixteen original QC input folders, including the identity-blocked male06 source.
roots=[R/'decompiled',R/'forces_source',R/'groenner_source'];native=[]
for root in roots:
 for qc in sorted(root.rglob('*.qc')):
  rel=qc.relative_to(root).as_posix();name=re.sub('[^a-z0-9]+','_',str(qc.parent.relative_to(root)).lower()).strip('_');D=O/'original_modelsrc'/root.name/name;D.mkdir(parents=True,exist_ok=True);text=qc.read_text();index={p.relative_to(qc.parent).as_posix().lower():p for p in qc.parent.rglob('*') if p.is_file() and p.suffix.lower() in ['.smd','.vta','.qci']};mapped={};usednames={};missingrefs=[]
  for k,p in index.items():
   base=p.name.lower()
   if base in usednames and usednames[base]!=p:base=p.parent.name.lower()+'_'+base
   usednames[base]=p;mapped[k]=base;shutil.copy2(p,D/base)
  def sub(m):
   path=m[1].replace('\\','/');k=path.lower()
   if Path(k).suffix not in ['.smd','.vta','.qci']:return m[0]
   if k not in mapped:missingrefs.append(path);return m[0]
   return '"'+mapped[k]+'"'
  text=re.sub(r'"([^"\n]+)"',sub,text);(D/'model.qc').write_text(text);native.append({'source_qc':qc.relative_to(R).as_posix(),'flat_folder':D.relative_to(O).as_posix(),'files':sorted(p.name for p in D.iterdir()),'missing_local_refs':missingrefs,'identity_warning':'male06 source declares male07; preserved but not promoted as a genuine male06' if 'male06_dec' in str(qc) else None});assert not missingrefs,(qc,missingrefs)
(O/'ORIGINAL_MODELS.json').write_text(json.dumps(native,indent=2))
(O/'README.md').write_text('''# Собранные оригинальные исходники / V16

Это отдельная библиотека, не папка компиляции текущей формы. Оригиналы сохранены, а не примешаны как мусор к новым QC.

- `original_modelsrc/`: все 16 обнаруженных исходных модельных QC. SMD, VTA, анимации и physics-файлы лежат рядом с соответствующим QC; относительные ссылки переписаны. Содержимое геометрии/VTA не менялось. Внешние `$includemodel` — отдельные game/addon зависимости оригиналов, не локальные SMD; см. ORIGINAL_MODELS.json и QC.
- `source_library_v16.zip`: полные имеющиеся исходные архивы, пять Blender workbench, дополнительные аксессуары и авторские заметки. Старые двоичные модели — только оригиналы, не новые скомпилированные результаты.
- `DRIVE_SOURCES.json`: проверка MD5 против Google Drive и список реально НЕ полученных файлов.

Не все файлы Drive получены: KGB_Groenner.zip, GroennerlandPart1.7z, Male09FG.zip приватные и превышают лимит подключённого скачивания 100 МиБ. Обычные URL требуют входа. Эти три файла не подменены пустышками. Музыка, чужие проекты, установщики игр/ПО и личные документы с диска в проект не включены.

Новые чистые сборки текущей формы находятся отдельно в ../../compile/v16/.
''')
with zipfile.ZipFile(O/'source_library_v16.zip','w',zipfile.ZIP_DEFLATED,compresslevel=4) as z:
 for a in verified:
  p=R/a['local'];z.write(p,'originals/'+a['name'])
 for p in sorted((O/'original_modelsrc').rglob('*')):
  if p.is_file():z.write(p,p.relative_to(O))
 for p in [O/'DRIVE_SOURCES.json',O/'ORIGINAL_MODELS.json',O/'README.md']:z.write(p,p.name)
with zipfile.ZipFile(O/'source_library_v16.zip') as z:assert z.testzip() is None
print('V16_SOURCE_LIBRARY_COMPLETE',len(verified),len(native),'MISSING',len(missing),flush=True)
