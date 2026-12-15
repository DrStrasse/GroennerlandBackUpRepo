"""Publish ONLY the tested source delivery and reproducible helpers, not a false
full-project backup. SSH credentials are temporary/outside workspace; LFS tokens
remain in memory and are never written or printed. No force-push, no history rewrite.
"""
from pathlib import Path
import os,subprocess,json,hashlib,shutil,urllib.request,urllib.parse,time,traceback
R=Path('/home/user');S=R/'.cache/groennerland-github-v10-stage';D=R/'compile/v28_rc1';REPO='DrStrasse/GroennerlandBackUpRepo';STATUS=R/'backup/V28_PUBLICATION.json';KEY='/tmp/groennerland-v24-github-key';KNOWN='/tmp/groennerland-v24-known-hosts';SSH=['ssh','-i',KEY,'-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+KNOWN,'-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443'];env=os.environ.copy();env['GIT_SSH_COMMAND']=' '.join(SSH+['-o','Hostname=ssh.github.com']);env['GIT_TERMINAL_PROMPT']='0';env['PATH']=str(R/'.local/bin')+':'+env.get('PATH','');state={'repository':REPO,'scope':'v28_rc1 source-test archive and delivery helpers, NOT full updated project backup','published':False,'remote_archive_verified':False}
def status(phase,**kw):
 state.update(phase=phase,**kw);STATUS.write_text(json.dumps(state,ensure_ascii=False,indent=2));print('V28_PUBLICATION',phase,flush=True)
def run(args):
 p=subprocess.run(args,cwd=S,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('Command failed: '+' '.join(args[:3])+'\n'+p.stderr[-2500:])
 return p.stdout.strip()
def git(*args):return run(['git',*args])
def copy(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if src.suffix=='.zip':
  assert not dst.exists();os.link(src,dst)
 else:shutil.copyfile(src,dst)
try:
 validation=json.loads((R/'reports/V28_LOCAL_INPUT_VALIDATION.json').read_text());assert len(validation['sets'])==15 and not validation['errors'];receipt=json.loads((R/'reports/V28_ARCHIVE_VERIFICATION.json').read_text());status('preflight',archive=receipt)
 assert Path(KEY).exists();assert not git('status','--porcelain'),'Existing staging Git tree not clean; do not overwrite'
 before=git('rev-parse','HEAD');remote=git('ls-remote','origin','refs/heads/main').split()[0];assert before==remote,'Remote changed; refusing overwrite';state['previous_commit']=before
 oldreadme=(S/'README.md').read_text();out=S/'compile/v28_rc1';out.mkdir(parents=True,exist_ok=True)
 for name in ['README.md','KNOWN_ISSUES.md','TEST_REPORT.md','index.json','paths.csv','manifest.json','compile_all.py','collect_compiled.py','install_materials.py','validate_inputs.py','check_compiled_set.py','compile_test_v28_rc1.zip','SHA256SUMS.txt']:copy(D/name,out/name)
 for name in ['package_compile_test_v28.py','finalize_compile_test_v28.py','publish_compile_test_v28.py']:copy(R/'scripts'/name,S/'scripts'/name)
 for name in ['V28_ARCHIVE_VERIFICATION.json','V28_LOCAL_INPUT_VALIDATION.json','V28_HELPER_TESTS.json']:copy(R/'reports'/name,S/'reports'/name)
 banner='# Groennerland — V28 RC1: актуальные исходники для компиляции\n\n- [Скачать новый ZIP](compile/v28_rc1/compile_test_v28_rc1.zip) (Download raw file или Git LFS).\n- [Инструкция](compile/v28_rc1/README.md), [незавершённые дефекты](compile/v28_rc1/KNOWN_ISSUES.md).\n- [SHA256](compile/v28_rc1/SHA256SUMS.txt), [проверка архива](reports/V28_ARCHIVE_VERIFICATION.json).\n\nВключены локальные HF1, V25–V28: планки/пояса, сержантские полосы, регистрация обуви, точный тёмно-синий #001278 для полос и лампасов Комитета. 15 полных наборов; 10 офисных/парадных людей — выбор по умолчанию, поле и киборги — незавершённая дополнительная диагностика. Наколенники, полная форма обуви, посадка части знаков, просветы одежды и поддержка снаряжения НЕ завершены. Отклонённые кандидаты не установлены. Компилятор/игра здесь НЕ запускались.\n\nV24 ниже сохранён как история, для новых тестов используйте V28. Вне нового ZIP старое полное дерево проекта остаётся историческим бэкапом: публикация нового пакета не означает синхронизацию всех Blender-мастеров.\n\n---\n';(S/'README.md').write_text(banner+oldreadme)
 git('config','user.name','Groennerland Project Delivery');git('config','user.email','delivery@localhost');git('lfs','install','--local');git('add','README.md','compile/v28_rc1','scripts/package_compile_test_v28.py','scripts/finalize_compile_test_v28.py','scripts/publish_compile_test_v28.py','reports/V28_ARCHIVE_VERIFICATION.json','reports/V28_LOCAL_INPUT_VALIDATION.json','reports/V28_HELPER_TESTS.json');status('committing_source_test')
 git('commit','-m','V28 RC1: publish HF1 and V25-V28 verified compile inputs; preserve explicit unresolved defects');commit=git('rev-parse','HEAD');pointer=git('show','HEAD:compile/v28_rc1/compile_test_v28_rc1.zip');assert 'oid sha256:'+receipt['sha256'] in pointer and 'size '+str(receipt['bytes']) in pointer,'LFS pointer does not match verified archive'
 status('pushing_git_and_lfs',commit=commit);git('push','origin','main');assert git('ls-remote','origin','refs/heads/main').split()[0]==commit;status('verifying_remote_archive',published=True,commit=commit)
 # Authenticate ONLY to the known project LFS endpoint. Do not log temporary headers.
 authproc=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':receipt['sha256'],'size':receipt['bytes']}]}).encode();req=urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST')
 with urllib.request.urlopen(req,timeout=90) as f:batch=json.load(f)
 obj=batch['objects'][0];assert obj['oid']==receipt['sha256'] and not obj.get('error');action=obj['actions']['download'];url=action['href'];u=urllib.parse.urlparse(url);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();size=0
 with urllib.request.urlopen(urllib.request.Request(url,headers=action.get('header',{})),timeout=180) as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block);size+=len(block)
 assert size==receipt['bytes'] and h.hexdigest()==receipt['sha256'],'Remote archive bytes do not match local tested delivery';status('complete',remote_archive_verified=True,remote_bytes=size,remote_sha256=h.hexdigest(),commit_url='https://github.com/'+REPO+'/commit/'+commit,archive_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v28_rc1/compile_test_v28_rc1.zip');print('V28_GITHUB_SOURCE_TEST_VERIFIED',commit,flush=True)
except Exception as e:
 status('failed',error=str(e));raise
