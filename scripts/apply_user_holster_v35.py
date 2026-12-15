"""Install the user's authoritative holster, WITHOUT geometry edits.
Only target SMD header and material slots adapted for existing rigs/material paths.
Build a new full standalone archive; never mutate published historical trees.
"""
from pathlib import Path
import os,sys,json,hashlib,shutil,subprocess,zipfile,re
R=Path('/home/user');Q=Path('/var/tmp/gr44');B=Path('/var/tmp/gr43/release/v35');D=Q/'release/v35';Z=Q/'sources_v35.zip';U=Q/'user_original/holster.smd';A=R/'google_drive/holster.7z';REV='user_corrected_holster_authoritative1';sys.path.insert(0,str(R/'scripts'));from smd_io_v26 import read_smd,weights
assert not D.exists() and not Z.exists()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def put(p,data):
 p.parent.mkdir(parents=True,exist_ok=True)
 if p.exists():p.unlink()
 p.write_bytes(data) if isinstance(data,bytes) else p.write_text(data)
assert sha(A)=='ca275fdf5390f36a6c181cde867cf718ef890392496190ca889b7c7fd8955d2e';assert sha(U)=='7db494838d05a92353e1707d845828ddb8ff3c99d5e2e83b98eea1ef010bf9c8'
user=read_smd(U);assert len(user['triangles'])==548 and set(m for m,vs in user['triangles'])=={'m04_fg_s_pal'};used={bone for m,vs in user['triangles'] for v in vs for bone,w in weights(v) if w>0};assert used=={1}
D.parent.mkdir(parents=True,exist_ok=True);shutil.copytree(B,D,copy_function=os.link);rows=[];userlines=U.read_bytes().splitlines(keepends=True);ui=next(i for i,l in enumerate(userlines) if l.strip()==b'triangles');userpayload=b''.join(userlines[ui:]);vertexpayload=b''.join(l for i,l in enumerate(userlines[ui+1:-1]) if i%4!=0);vertexsha=hashlib.sha256(vertexpayload).hexdigest()
for target in sorted(D.rglob('holster.smd')):
 rel=str(target.relative_to(D));old=read_smd(B/rel);assert old['nodes']==user['nodes'];assert set(old['frames'])=={0};mats={m for m,vs in old['triangles']};assert len(mats)==1;material=next(iter(mats));lines=(B/rel).read_bytes().splitlines(keepends=True);ti=next(i for i,l in enumerate(lines) if l.strip()==b'triangles');header=b''.join(lines[:ti]);payload=b''.join((material.encode()+ (b'\r\n' if l.endswith(b'\r\n') else b'\n')) if l.strip()==b'm04_fg_s_pal' else l for l in userlines[ui:]);put(target,header+payload);new=read_smd(target)
 assert new['nodes']==old['nodes'] and new['frames']==old['frames']
 # Every user vertex token including pos/normal/UV/weights and triangle order exact.
 assert len(new['triangles'])==len(user['triangles'])
 for (m,vs),(um,uvs) in zip(new['triangles'],user['triangles']):assert m==material and vs==uvs
 # Weighted spine and its entire ancestor chain have EXACT same bind as export;
 # no retargeting / coordinate transformation is required or applied.
 chain=set();bone=next(iter(used))
 while bone!=-1:chain.add(bone);bone=old['nodes'][bone][1]
 assert all(old['frames'][0][bone]==user['frames'][0][bone] for bone in chain)
 rows.append({'path':rel,'old_sha256':sha(B/rel),'new_sha256':sha(target),'material':material,'user_triangle_vertex_tokens_exact':True,'target_skeleton_header_byte_exact':True,'weighted_bone_ancestor_binds_exact_vs_user':sorted(chain),'geometry_translation_rotation_scaling_applied':False})
assert len(rows)==12
reference=D/'reference/user_holster';put(reference/'holster.7z',A.read_bytes());put(reference/'holster.smd',U.read_bytes());canonical=R/'source_assets/user_holster';put(canonical/'holster.7z',A.read_bytes());put(canonical/'holster.smd',U.read_bytes())
provenance={'status':'APPLIED_AUTHORITATIVE_USER_GEOMETRY','revision':REV,'source_url':'https://drive.google.com/file/d/15OCSoGwGDvfjZ9JuUgSmiCcW4haZ2sWr/view','drive_file_id':'15OCSoGwGDvfjZ9JuUgSmiCcW4haZ2sWr','original_archive_name':'holster.7z','archive_bytes':A.stat().st_size,'archive_sha256':sha(A),'original_member':'holster.smd','original_SMD_bytes':U.stat().st_size,'original_SMD_sha256':sha(U),'original_SMD_stored':'reference/user_holster/holster.smd','original_archive_stored':'reference/user_holster/holster.7z','persistent_workspace_original':'source_assets/user_holster/holster.smd','user_vertex_lines_sha256':vertexsha,'triangles':548,'replacement_count':12,'all_user_vertex_tokens_exact_in_every_target':True,'no_geometry_position_UV_normals_weights_edits':True,'compatibility_only':['Preserved each target original nodes/skeleton header byte-for-byte','Remapped sole material m04_fg_s_pal to each existing target material name'],'weighted_bone_and_ancestor_bind_match_verified':True,'all_previous_assistant_holster_loop_edits_superseded':True,'do_not_reapply_previous_holster_fits':True,'native_compiler_executed':False,'game_executed':False,'files':rows};put(D/'USER_HOLSTER_PROVENANCE.json',json.dumps(provenance,ensure_ascii=False,indent=2)+'\n');put(canonical/'PROVENANCE.json',json.dumps(provenance,ensure_ascii=False,indent=2)+'\n');put(Q/'USER_HOLSTER_PROVENANCE.json',json.dumps(provenance,ensure_ascii=False,indent=2)+'\n')
# Independent no-unrelated-source-changes audit.
replaced={x['path'] for x in rows};counts={}
for p in B.rglob('*'):
 if not p.is_file():continue
 rel=str(p.relative_to(B))
 if p.suffix.lower() in {'.smd','.qc','.vtf','.vmt','.vta','.vrd'} and rel not in replaced:
  assert sha(p)==sha(D/rel),rel;counts[p.suffix]=counts.get(p.suffix,0)+1
assert counts['.qc']==16 and counts['.vtf']==262
index=json.loads((D/'index.json').read_text());index.update(revision=REV,authoritative_user_holster='USER_HOLSTER_PROVENANCE.json');put(D/'index.json',json.dumps(index,ensure_ascii=False,indent=2)+'\n')
# Older cap report is retained only as historical cap proof, never current holster QA.
for name in ['CAP_MOUNT_FIT_REPORT.json','QC_RENAME_AND_FIT_QA.json']:
 data=json.loads((D/name).read_text());data.update(holster_results_superseded_by='USER_HOLSTER_PROVENANCE.json',previous_assistant_holster_loop_changes_not_current=True);put(D/name,json.dumps(data,indent=2)+'\n')
final=json.loads((D/'FINAL_QA.json').read_text());final.update(revision=REV,user_authoritative_holster_replacements=12,user_holster_provenance='USER_HOLSTER_PROVENANCE.json',previous_assistant_holster_loop_fits_superseded=True,compiler_executed=False,runtime_accepted=False);put(D/'FINAL_QA.json',json.dumps(final,indent=2)+'\n')
intro='''# V35 — исправленная пользователем кобура, эталон

**Полный самостоятельный архив. Старые поставки и патчи не нужны.**

По прямому указанию пользователя его исправленный `holster.smd` из `holster.7z` установлен во все12актуальных комплектов (male_04/07/09 × army/fg/orpo/sec, svc). Моя предыдущая правка петель полностью заменена и не должна применяться повторно.

- Геометрия, положение, нормали, UV, веса и порядок треугольников пользователя перенесены без изменений. Никаких новых подгонок/сдвигов/масштабирования нет.
- Только техническая совместимость: оставлен прежний заголовок скелета каждого целевого файла и его имя материала вместо экспортного `m04_fg_s_pal`. Кость, используемая вершинами, и вся цепочка её родителей имеют точно совпадающий bind с пользовательским экспортом. Все строки вершин пользователя сохранены.
- Оригинальные архив и SMD сохранены без изменения в `reference/user_holster/`. Полные хеши и все12путей — `USER_HOLSTER_PROVENANCE.json`. Это новый эталон кобуры, прежние отчёты о её подгонке — только история.
- Все16QC с понятными именами, посадка фуражек07/09, тканьB, очки, повязки, плита киборга, остальные исходники и все262VTF оставлены побайтно прежними.

В Crowbar выбирайте соответствующий именованный QC из `paths.csv`. Устанавливайте материалы в реальную папку игры согласно инструкции ниже. Нативная компиляция и игра здесь не запускались; это не заявление о проверке в Source. Известные ограничения остаются.

---

## Предыдущая история (правки кобуры ниже заменены пользовательским эталоном)

''';put(D/'README.md',intro+(D/'README.md').read_text());put(D/'FINAL_CHANGES.md',intro+(D/'FINAL_CHANGES.md').read_text())
preview=(D/'CAPS_AND_MOUNTS_PREVIEW.html').read_text();preview=re.sub(r'<section><h2>Кобура.*?</section>','',preview,flags=re.S);preview=preview.replace('<main>','<main><p class="notice">АКТУАЛЬНАЯ КОБУРА — исправленная пользователем, см. USER_HOLSTER_PROVENANCE.json. Прежние сравнения кобуры удалены как неактуальные. Ниже только посадка фуражек.</p>',1);preview=re.sub(r'<li>Кобура:.*?</li>','',preview);preview=re.sub(r'<p class="notice">На присланном скриншоте.*?</p>','',preview);put(D/'CAPS_AND_MOUNTS_PREVIEW.html',preview)
for label,args in [('SOURCE_VALIDATION',[]),('FINAL_DELIVERED_VALIDATION',['--hashes'])]:
 if args:
  entries=[{'path':str(p.relative_to(D)),'bytes':p.stat().st_size,'sha256':sha(p)} for p in sorted(D.rglob('*')) if p.is_file() and p.name!='manifest.json'];put(D/'manifest.json',json.dumps({'version':'v35','revision':REV,'qc_sets':16,'compiler_executed_here':False,'runtime_accepted':False,'files':entries},indent=2)+'\n')
 proc=subprocess.run([sys.executable,str(D/'validate_inputs.py'),*args,'--report',str(Q/(label+'.json'))],capture_output=True,text=True);put(Q/(label+'.log'),proc.stdout+proc.stderr);assert proc.returncode==0,proc.stdout[-6000:]+proc.stderr
 if not args:put(D/'SOURCE_VALIDATION.json',(Q/(label+'.json')).read_bytes());put(D/'SOURCE_VALIDATION.log',proc.stdout+proc.stderr)
proc=subprocess.run([sys.executable,str(D/'compile_all.py'),'--dry-run','--include-known-blocked'],capture_output=True,text=True);assert proc.returncode==0 and json.loads(proc.stdout)['selected_count']==16;put(Q/'NAMED_QC_BUILD_PLAN.json',proc.stdout)
with zipfile.ZipFile(Z,'w',zipfile.ZIP_DEFLATED,compresslevel=6,allowZip64=True) as z:
 for p in sorted(D.rglob('*')):
  if p.is_file():z.write(p,'v35/'+str(p.relative_to(D)))
expected={'v35/'+e['path']:e for e in entries}
with zipfile.ZipFile(Z) as z:
 assert len(z.namelist())==len(set(z.namelist()))==len(expected)+1
 for info in z.infolist():
  with z.open(info) as f:h=hashlib.file_digest(f,'sha256').hexdigest()
  if info.filename=='v35/manifest.json':assert h==sha(D/'manifest.json')
  else:e=expected[info.filename];assert h==e['sha256'] and info.file_size==e['bytes']
# Verify prior full published tree remained immutable, not merely all unedited SMD.
with zipfile.ZipFile('/var/tmp/gr43/sources_v35.zip') as z:
 for info in z.infolist():
  with z.open(info) as f:assert hashlib.file_digest(f,'sha256').hexdigest()==sha(Path('/var/tmp/gr43/release')/info.filename),info.filename
receipt={'version':'v35','revision':REV,'status':'PASS_READY_FOR_GITHUB_PUBLICATION','archive_temporary_path':str(Z),'bytes':Z.stat().st_size,'sha256':sha(Z),'archive_members':len(expected)+1,'all_archive_members_independently_hashed':True,'source_sets':16,'user_holster_replacements':12,'user_SMD_sha256':sha(U),'user_archive_sha256':sha(A),'all_user_vertex_tokens_exact_in_every_target':True,'unchanged_other_sources_by_extension':counts,'VTF_audited':262,'vtf_flag_errors_remaining':0,'previous_published_baseline_independently_verified_immutable':True,'requires_older_package':False,'native_compiler_executed':False,'game_executed':False};put(Q/'PACKAGE_VERIFICATION.json',json.dumps(receipt,indent=2)+'\n')
for name in ['README.md','FINAL_CHANGES.md','FINAL_QA.json','USER_HOLSTER_PROVENANCE.json','CAP_MOUNT_FIT_REPORT.json','QC_RENAME_AND_FIT_QA.json','CAPS_AND_MOUNTS_PREVIEW.html','index.json','manifest.json','SOURCE_VALIDATION.json','SOURCE_VALIDATION.log']:put(R/'compile/v35'/name,(D/name).read_bytes())
put(R/'compile/v35/FINAL_PACKAGE_VERIFICATION.json',(Q/'PACKAGE_VERIFICATION.json').read_bytes());put(R/'compile/v35/FINAL_DELIVERED_VALIDATOR.log',(Q/'FINAL_DELIVERED_VALIDATION.log').read_bytes());put(R/'compile/v35/SHA256SUMS.txt',receipt['sha256']+'  sources_v35.zip\n');print('USER_HOLSTER_FULL_ARCHIVE_VERIFIED',json.dumps(receipt),flush=True)
