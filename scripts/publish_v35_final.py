"""Publish ONE verified complete ordinary V35 archive; keep history.
Uses existing authorized SSH transport; credentials never copied/shipped.
Remote LFS bytes are streamed back and SHA-256 checked. One-shot receipt.
"""
from pathlib import Path
import os,json,hashlib,shutil,subprocess,urllib.request,urllib.parse,zipfile
R=Path('/home/user');S=Path('/var/tmp/gr36/publish_work');D=R/'compile/v35';Q=Path('/var/tmp/gr36/reports');P=R/'backup/V35_FINAL_PUBLICATION.json';L=Path('/var/tmp/gr36/lfs');REPO='DrStrasse/GroennerlandBackUpRepo'
SSH=['ssh','-i','/tmp/groennerland-v24-github-key','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=/tmp/groennerland-v24-known-hosts','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443'];env=os.environ.copy();env.update(GIT_SSH_COMMAND=' '.join(SSH+['-o','Hostname=ssh.github.com']),GIT_TERMINAL_PROMPT='0',GIT_LFS_SKIP_SMUDGE='1',PATH=str(R/'.local/bin')+':'+env.get('PATH',''));state={'version':'v35','revision':'final_fittings2','scope':'One complete ordinary source archive; requested refinements only; accepted VRD and three earlier repairs preserved','published':False,'remote_archive_verified':False,'compiler_executed':False,'runtime_accepted':False}
def save(phase,**kw):
 state.update(phase=phase,**kw);P.parent.mkdir(exist_ok=True);P.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n');print('V35_FINAL_PUBLICATION',phase,flush=True)
def git(*args):
 p=subprocess.run(['git','-c','gc.auto=0','-c','lfs.storage='+str(L),*args],cwd=S,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('Git '+str(args[:2])+' failed: '+p.stderr[-2600:])
 return p.stdout.strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
if __name__=='__main__':
 try:
  assert not P.exists(),'Publication receipt exists; inspect/resume, never rerun unchanged'
  assert not git('status','--porcelain');before=git('rev-parse','HEAD');assert before=='57dc9e3ef4f4fc3040a7851d8611e671a44a2bcb';assert git('ls-remote','origin','refs/heads/main').split()[0]==before
  receipt=json.loads((D/'FINAL_PACKAGE_VERIFICATION.json').read_text());qa=json.loads((D/'FINAL_QA.json').read_text());assert receipt['status']=='PASS_READY_FOR_GITHUB_PUBLICATION' and receipt['all_archive_members_hashed'] and receipt['source_sets']==16;assert qa['source_skeletons_nodes_parents_bind_preserved'] and qa['old_boot_laces_field_belts_lower_power_vrd_preserved'] and qa['mesh_pose_combinations']==2162 and qa['faces_below_one_percent_rest_area']==0;assert not qa['compiler_executed'] and not qa['runtime_accepted'];assert 'LOCAL_INPUT_VALIDATION_PASSED 16' in (D/'FINAL_DELIVERED_VALIDATOR.log').read_text()
  archive=Path(receipt['archive_temporary_path']);oid=sha(archive);size=archive.stat().st_size;assert oid==receipt['sha256'] and size==receipt['bytes'];save('preflight',previous_commit=before,archive={k:v for k,v in receipt.items() if k!='archive_temporary_path'})
  cache=L/'objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True);assert not cache.exists();os.link(archive,cache)
  out=S/'compile/v35';assert out.is_dir()
  for name in ['README.md','KNOWN_ISSUES.md','FINAL_CHANGES.md','index.json','manifest.json','names.csv','paths.csv','ADDITIONS.csv','FINAL_QA.json','SCOPE_AUDIT.json','CYBORG_REFINEMENT.json','HUMAN_REFINEMENT.json','POSE_TESTS.json','SOURCE_VALIDATION.log','SOURCE_VALIDATION.json','FINAL_PREVIEW.jpg','FINAL_DELIVERED_VALIDATOR.log','SHA256SUMS.txt']:
   copy(D/name,out/name)
  publicreceipt={k:v for k,v in receipt.items() if k!='archive_temporary_path'}
  for name in ['PACKAGE_VERIFICATION.json','FINAL_PACKAGE_VERIFICATION.json']:(out/name).write_text(json.dumps(publicreceipt,indent=2)+'\n')
  # Replace stale latest-summary reports; historical proof files keep explicit names.
  (out/'QA_REPORT.json').write_text(json.dumps(qa,ensure_ascii=False,indent=2)+'\n');(out/'BUILD_REPORT.json').write_text(json.dumps(publicreceipt,indent=2)+'\n')
  with zipfile.ZipFile(archive) as z:
   for name in ['validate_inputs.py','compile_all.py','install_materials.py','check_compiled_set.py','collect_compiled.py']:(out/name).write_bytes(z.read('v35/'+name))
  (out/'sources_v35.zip').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(size)+'\n')
  scripts=['v35_final_common.py','refine_v35_cyborg.py','refine_v35_humans.py','test_v35_final_poses.py','audit_v35_final.py','assemble_v35_final.py','preview_v35_final.py','package_v35_final.py','publish_v35_final.py','fit_v35_requested.py','refine_requested_belt.py','test_v35_requested_scope.py','package_v35_requested.py','verify_v35_requested_archive.py','smd_io_v26.py','qc_order_v35.py']
  for name in scripts:copy(R/'scripts'/name,S/'scripts'/name)
  for name in ['USER_QC_RULES.md','GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md']:copy(R/name,S/name)
  (S/'README.md').write_text('''# V35 — полный архив с финальной подгонкой

**[Скачать полный sources_v35.zip](compile/v35/sources_v35.zip)** · [Инструкция и выбор QC](compile/v35/README.md) · [Известные ограничения](compile/v35/KNOWN_ISSUES.md)

Одна обычная поставка: `v35/modelsrc/` и `v35/addon/materials/`. Распакуйте в новую пустую папку. Патчи и старые архивы не нужны. Пути моделей/материалов — прежние `gr/v35`.

## В этой ревизии

- Сохранены правки полевого ремня/кобуры, нижнего power и всех офицерских/генеральских шнурков.
- Киборг: мягкие переходы весов тела/обуви, посадка нагрудной плиты и устройств, бедренного терминала и гибкого провода. Исходные имена костей, родители и bind-позы сохранены.
- Верхние слои офицерских/генеральских погон подняты на **3 мм**, не вся сборка целиком.
- Полевая человеческая форма: **skin 0 — однотонный; skin 1 — существующий woodland киборга**. Только ткань, без перекраски обуви/снаряжения.
- Служебные комплекты: отдельный последний **bodygroup holster: 0 off / 1 on**. Старые состояния/индексы и office/parade скины сохранены; belt включается отдельно.
- Строгое многострочное оформление QC и принятое исправление VRD сохранены.

[Превью фактических исходных мешей](compile/v35/FINAL_PREVIEW.jpg) · [Итог QA](compile/v35/FINAL_QA.json) · [Пробы поз](compile/v35/POSE_TESTS.json) · [SHA256](compile/v35/SHA256SUMS.txt)

Проверка исходников/зависимостей: **16/16 комплектов**. FK/LBS: **47 мешей × 46 проб = 2162 сочетания**, пять авторских движений по девять кадров плюс rest. Это не штатные игровые клипы, не полная объёмная коллизия и не подтверждение engine-acceptance.

**Нативный StudioMDL и игра здесь НЕ запускались.** Исправленная VRD-ревизия требует настоящей компиляции пользователя; предыдущий `Missing control bone` не объявлен проверенным нативно. Исторические ограничения наколенников/налокотников/физики перечислены отдельно. История прежних принятых поставок не удалена.

Размер архива: '''+str(size)+''' байт. SHA-256: `'''+oid+'''`.
''')
  git('add','README.md','USER_QC_RULES.md','GROENNERLAND_MEMORY.md','toolchain/NEXT_AGENT.md','compile/v35',*['scripts/'+n for n in scripts]);save('committing');git('commit','-m','V35 final fitting: preserve belt/power/laces and VRD; refine cyborg skin/mounts, lift upper boards, add field camo and separate holsters');commit=git('rev-parse','HEAD');assert 'oid sha256:'+oid in git('show','HEAD:compile/v35/sources_v35.zip');save('pushing',commit=commit);git('push','origin','main');assert git('ls-remote','origin','refs/heads/main').split()[0]==commit;save('verifying_remote',published=True)
  authproc=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':size}]}).encode()
  with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
  obj=batch['objects'][0];assert obj['oid']==oid and not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();remote_size=0
  with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=240) as f:
   for b in iter(lambda:f.read(1024*1024),b''):h.update(b);remote_size+=len(b)
  assert h.hexdigest()==oid and remote_size==size;assert not git('status','--porcelain');save('complete',remote_archive_verified=True,remote_bytes=remote_size,remote_sha256=h.hexdigest(),commit_url='https://github.com/'+REPO+'/commit/'+commit,archive_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v35/sources_v35.zip',readme_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v35/README.md');print('V35_FINAL_COMPLETE_ARCHIVE_PUBLISHED_AND_REMOTE_VERIFIED',commit,flush=True)
 except Exception as e:save('failed',error=str(e));raise
