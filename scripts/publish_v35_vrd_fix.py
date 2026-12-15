"""Publish checked V35 as one complete ordinary source archive, keeping history.
Requires source-only QA; never represents that QA as native StudioMDL success.
Temporary LFS storage uses a hardlink, avoiding another large archive copy.
"""
from pathlib import Path
import os,json,hashlib,shutil,subprocess,urllib.request,urllib.parse,zipfile
R=Path('/home/user');S=R/'.cache/groennerland-github-v10-stage';D=R/'compile/v35';P=R/'backup/V35_VRD_FIX_PUBLICATION.json';L=Path('/tmp/groennerland-v35-fix1-lfs');REPO='DrStrasse/GroennerlandBackUpRepo'
SSH=['ssh','-i','/tmp/groennerland-v24-github-key','-o','IdentitiesOnly=yes','-o','UserKnownHostsFile=/tmp/groennerland-v24-known-hosts','-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443'];env=os.environ.copy();env.update(GIT_SSH_COMMAND=' '.join(SSH+['-o','Hostname=ssh.github.com']),GIT_TERMINAL_PROMPT='0',GIT_LFS_SKIP_SMUDGE='1',PATH=str(R/'.local/bin')+':'+env.get('PATH',''));state={'version':'v35','revision':'vrd_fix1','scope':'One complete short-name source/material archive; ordered QC sections; no patch layering','published':False,'remote_archive_verified':False,'compiler_executed':False,'runtime_accepted':False}
def save(phase,**kw):
 state.update(phase=phase,**kw);P.write_text(json.dumps(state,ensure_ascii=False,indent=2)+'\n');print('V35_PUBLICATION',phase,flush=True)
def git(*args):
 p=subprocess.run(['git','-c','gc.auto=0','-c','lfs.storage='+str(L),*args],cwd=S,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('Git '+str(args[:2])+' failed: '+p.stderr[-2600:])
 return p.stdout.strip()
def sha(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
try:
 assert not P.exists(),'One-shot publication has receipt; inspect/resume instead of repeating'
 assert not git('status','--porcelain');before=git('rev-parse','HEAD');assert before=='6532444f8651c8d02b034e0d043292fae45b13b1';assert git('ls-remote','origin','refs/heads/main').split()[0]==before
 qa=json.loads((D/'QA_REPORT.json').read_text());build=json.loads((D/'BUILD_REPORT.json').read_text())
 assert qa['status']=='PASS_ARCHIVE_SOURCE_REFERENCES_AND_QC_LINT_ONLY' and qa['qc_sets']==16 and qa['qc_section_order_and_original_directive_content_checked']==16 and qa['material_resolution_identity_preserved'] and not qa['compiler_executed']
 assert qa['revision']=='vrd_fix1' and qa['vrd_helper_tables_checked']==4 and qa['vrd_reference_resolution_and_parentage_passed']
 regression=json.loads((D/'VRD_REGRESSION.json').read_text());assert regression['cpp_matches_python'] and regression['all_16_qc_byte_identical']
 assert 'LOCAL_INPUT_VALIDATION_PASSED 16' in (D/'DELIVERED_VALIDATOR.log').read_text()
 archive=Path(build['archive_temporary_path']);assert archive.name=='sources_v35.zip' and archive.is_file();oid=sha(archive);size=archive.stat().st_size
 receipt={'version':'v35','revision':'vrd_fix1','baseline_native_compile':'FAILED: Missing control bone; corrected archive requires native retest','archive':'sources_v35.zip','bytes':size,'sha256':oid,'archive_members':qa['archive_files_verified'],'source_qc_sets_passed':16,'qc_sections_ordered':True,'material_resolution_identity_preserved':True,'geometry_and_rig_unchanged':True,'requires_older_package':False,'compiler_executed':False,'runtime_accepted':False}
 (D/'PACKAGE_VERIFICATION.json').write_text(json.dumps(receipt,indent=2)+'\n');(D/'SHA256SUMS.txt').write_text(oid+'  sources_v35.zip\n');save('preflight',previous_commit=before,archive=receipt)
 cache=L/'objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True);assert not cache.exists();os.link(archive,cache)
 out=S/'compile/v35';assert out.is_dir()
 for name in ['README.md','KNOWN_ISSUES.md','index.json','manifest.json','names.csv','paths.csv','QA_REPORT.json','BUILD_REPORT.json','DELIVERED_VALIDATOR.log','PACKAGE_VERIFICATION.json','SHA256SUMS.txt','VRD_FIX_BUILD.json','VRD_REGRESSION.json']:
  if name in ['BUILD_REPORT.json','VRD_FIX_BUILD.json']:(out/name).write_text(json.dumps({k:v for k,v in json.loads((D/name).read_text()).items() if k!='archive_temporary_path'},indent=2)+'\n')
  else:copy(D/name,out/name)
 with zipfile.ZipFile(archive) as z:
  for name in ['validate_inputs.py','compile_all.py','install_materials.py','check_compiled_set.py','collect_compiled.py']:(out/name).write_bytes(z.read('v35/'+name))
 (out/'sources_v35.zip').write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(size)+'\n')
 scripts=['v35_naming.py','qc_order_v35.py','build_v35.py','verify_v35.py','publish_v35.py','v35_vrd.py','repair_v35_vrd.py','test_v35_vrd_fix.py','publish_v35_vrd_fix.py']
 for name in scripts:copy(R/'scripts'/name,S/'scripts'/name)
 copy(R/'USER_QC_RULES.md',S/'USER_QC_RULES.md')
 rootreadme=(S/'README.md').read_text();assert rootreadme.startswith('# V35 —')
 note='\n## Исправленная ревизия V35: VRD fix 1\n\n**Первоначальный V35 завершился у пользователя ошибкой `Missing control bone`.** В текущем полном архиве исправлены 12 VRD-ссылок на кости голени/бедра: для XSI-поиска убран префикс `ValveBiped.` только из ссылок файла `knee.vrd`. Имена костей SMD, все QC, геометрия, материалы, триггеры и basepos сохранены. Поля helper/driver НЕ переставлялись.\n\nДобавлены отрицательная регрессия исходной ошибки, проверка уникального разрешения VRD-ссылок и родителей и самостоятельный C++-тест функции поиска. [Отчёт регрессии](compile/v35/VRD_REGRESSION.json). Это не реальная компиляция StudioMDL: **исправленная ревизия ещё требует проверки компилятором пользователя**.\n\nСкачайте заново тот же полный `sources_v35.zip` по ссылке ниже и распакуйте в новую пустую папку. Ничего накладывать поверх старой поставки не нужно. Выходные пути остаются `gr/v35`.\n\n'
 first,rest=rootreadme.split('\n',1);rootreadme=first+'\n'+note+rest;rootreadme=rootreadme.replace('226 854 008',f'{size:,}'.replace(',',' '));(S/'README.md').write_text(rootreadme)
 git('add','README.md','USER_QC_RULES.md','compile/v35',*['scripts/'+n for n in scripts]);save('committing');git('commit','-m','V35 VRD fix 1: correct XSI parent/driver references; preserve every QC/SMD/material; add negative regression');commit=git('rev-parse','HEAD');assert 'oid sha256:'+oid in git('show','HEAD:compile/v35/sources_v35.zip');save('pushing',commit=commit);git('push','origin','main');assert git('ls-remote','origin','refs/heads/main').split()[0]==commit;save('verifying_remote',published=True)
 authproc=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':size}]}).encode()
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
 obj=batch['objects'][0];assert obj['oid']==oid and not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();remote_size=0
 with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=240) as f:
  for b in iter(lambda:f.read(1024*1024),b''):h.update(b);remote_size+=len(b)
 assert h.hexdigest()==oid and remote_size==size;assert not git('status','--porcelain');save('complete',remote_archive_verified=True,remote_bytes=remote_size,remote_sha256=h.hexdigest(),commit_url='https://github.com/'+REPO+'/commit/'+commit,archive_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v35/sources_v35.zip',readme_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v35/README.md');print('V35_COMPLETE_ARCHIVE_PUBLISHED_AND_VERIFIED',commit,flush=True)
except Exception as e:save('failed',error=str(e));raise
