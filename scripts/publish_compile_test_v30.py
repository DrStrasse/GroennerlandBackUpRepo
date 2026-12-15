"""Publish ONLY the tested source delivery and reproducible helpers, not a false
full-project backup. SSH credentials are temporary/outside workspace; LFS tokens
remain in memory and are never written or printed. No force-push, no history rewrite.
"""
from pathlib import Path
import os,subprocess,json,hashlib,shutil,urllib.request,urllib.parse,time,traceback
R=Path('/home/user');S=R/'.cache/groennerland-github-v10-stage';D=R/'compile/v30_rc1';REPO='DrStrasse/GroennerlandBackUpRepo';STATUS=R/'backup/V30_PUBLICATION.json';KEY='/tmp/groennerland-v24-github-key';KNOWN='/tmp/groennerland-v24-known-hosts';SSH=['ssh','-i',KEY,'-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+KNOWN,'-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443'];env=os.environ.copy();env['GIT_SSH_COMMAND']=' '.join(SSH+['-o','Hostname=ssh.github.com']);env['GIT_TERMINAL_PROMPT']='0';env['PATH']=str(R/'.local/bin')+':'+env.get('PATH','');state={'repository':REPO,'scope':'v30_rc1 source-test archive and delivery helpers, NOT full updated project backup','published':False,'remote_archive_verified':False}
def status(phase,**kw):
 state.update(phase=phase,**kw);STATUS.write_text(json.dumps(state,ensure_ascii=False,indent=2));print('V30_PUBLICATION',phase,flush=True)
def run(args):
 p=subprocess.run(args,cwd=S,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('Command failed: '+' '.join(args[:3])+'\n'+p.stderr[-2500:])
 return p.stdout.strip()
def git(*args):return run(['git',*args])
def copy(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if src.suffix=='.zip':
  assert not dst.exists();dst.write_text('version https://git-lfs.github.com/spec/v1\n'+'oid sha256:'+receipt['sha256']+'\nsize '+str(receipt['bytes'])+'\n')
 else:shutil.copyfile(src,dst)
try:
 validation=json.loads((R/'reports/V30_LOCAL_INPUT_VALIDATION.json').read_text());assert len(validation['sets'])==16 and not validation['errors'];receipt=json.loads((R/'reports/V30_ARCHIVE_VERIFICATION.json').read_text());status('preflight',archive=receipt)
 assert Path(KEY).exists();assert not git('status','--porcelain'),'Existing staging Git tree not clean; do not overwrite'
 before=git('rev-parse','HEAD');remote=git('ls-remote','origin','refs/heads/main').split()[0];assert before==remote,'Remote changed; refusing overwrite';state['previous_commit']=before
 oldreadme=(S/'README.md').read_text();out=S/'compile/v30_rc1';out.mkdir(parents=True,exist_ok=True)
 for name in ['README.md','KNOWN_ISSUES.md','TEST_REPORT.md','index.json','paths.csv','manifest.json','compile_all.py','collect_compiled.py','install_materials.py','validate_inputs.py','check_compiled_set.py','compile_test_v30_rc1.zip','SHA256SUMS.txt']:copy(D/name,out/name)
 for name in ['expand_identities_v29.py', 'merge_service_v30.py', 'merge_cyborgs_v30.py', 'finish_unified_tree_v30.py', 'seat_generals_v30.py', 'test_general_candidates_v30.py', 'test_shoulder_motion_v30.py', 'install_general_seating_v30.py', 'import_general_seating_v30.py', 'render_general_candidates_v30.py', 'finalize_compile_test_v30.py', 'publish_compile_test_v30.py']:copy(R/'scripts'/name,S/'scripts'/name)
 for name in ['V30_ARCHIVE_VERIFICATION.json','V30_LOCAL_INPUT_VALIDATION.json','V30_HELPER_TESTS.json']:copy(R/'reports'/name,S/'reports'/name)
 banner='# Groennerland — V30 RC1: единые комплекты, генеральские эмблемы\n\n- [Скачать исходники V30](compile/v30_rc1/compile_test_v30_rc1.zip) — Download raw file или Git LFS.\n- [Инструкция, бодигруппы и матрица](compile/v30_rc1/README.md), [известные дефекты](compile/v30_rc1/KNOWN_ISSUES.md).\n- [SHA256](compile/v30_rc1/SHA256SUMS.txt), [проверка архива](reports/V30_ARCHIVE_VERIFICATION.json).\n\n**Офис+парад — одна модель на личность и ведомство. Киборги — одна модель с четырьмя конфигурациями.** Для male04/male07/male09:12служебных моделей дают24вида, плюс3поля и1киборг =16QC вместо31для полной матрицы. Общие треугольники корпуса, ранги и низ не дублируются между офисом/парадом; головы и мимика настоящие.\n\nГенеральские эмблемы13–16 опущены к поверхности погона, стойки под эмблемами удалены;48установленных состояний независимо импортированы без ошибки. Но **погоны в движении НЕ готовы**:5авторских диагностических клипов дали132PASS/498FAIL из630случаев. Дальнейшая доводка основы/весов и прочих дефектов обязательна. Компилятор и игра НЕ запускались. Поле/киборг — дополнительные незавершённые диагностические варианты.\n\nV28 и прежние версии ниже сохранены как история; V29 был локальным промежуточным деревом. Это новая поставка исходников для компиляции, НЕ готовый релиз и НЕ полный обновлённый бэкап всех design-мастеров.\n\n---\n';(S/'README.md').write_text(banner+oldreadme)
 # Archive already checked in full by finalizer. Verify again before cache linking.
 archive=D/'compile_test_v30_rc1.zip'
 with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==receipt['sha256']
 oid=receipt['sha256'];cache=S/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True)
 if not cache.exists():os.link(archive,cache)
 else:
  with cache.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==oid
 git('config','user.name','Groennerland Project Delivery');git('config','user.email','delivery@localhost');git('lfs','install','--local');git('add',*['README.md', 'compile/v30_rc1', 'scripts/expand_identities_v29.py', 'scripts/merge_service_v30.py', 'scripts/merge_cyborgs_v30.py', 'scripts/finish_unified_tree_v30.py', 'scripts/seat_generals_v30.py', 'scripts/test_general_candidates_v30.py', 'scripts/test_shoulder_motion_v30.py', 'scripts/install_general_seating_v30.py', 'scripts/import_general_seating_v30.py', 'scripts/render_general_candidates_v30.py', 'scripts/finalize_compile_test_v30.py', 'scripts/publish_compile_test_v30.py', 'reports/V30_ARCHIVE_VERIFICATION.json', 'reports/V30_LOCAL_INPUT_VALIDATION.json', 'reports/V30_HELPER_TESTS.json']);status('committing_source_test')
 git('commit','-m','V30 RC1: unified service/cyborg models, seated general emblems; explicit failed shoulder motion tests');commit=git('rev-parse','HEAD');pointer=git('show','HEAD:compile/v30_rc1/compile_test_v30_rc1.zip');assert 'oid sha256:'+receipt['sha256'] in pointer and 'size '+str(receipt['bytes']) in pointer,'LFS pointer does not match verified archive'
 status('pushing_git_and_lfs',commit=commit);git('push','origin','main');assert git('ls-remote','origin','refs/heads/main').split()[0]==commit;status('verifying_remote_archive',published=True,commit=commit)
 # Authenticate ONLY to the known project LFS endpoint. Do not log temporary headers.
 authproc=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':receipt['sha256'],'size':receipt['bytes']}]}).encode();req=urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST')
 with urllib.request.urlopen(req,timeout=90) as f:batch=json.load(f)
 obj=batch['objects'][0];assert obj['oid']==receipt['sha256'] and not obj.get('error');action=obj['actions']['download'];url=action['href'];u=urllib.parse.urlparse(url);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();size=0
 with urllib.request.urlopen(urllib.request.Request(url,headers=action.get('header',{})),timeout=180) as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block);size+=len(block)
 assert size==receipt['bytes'] and h.hexdigest()==receipt['sha256'],'Remote archive bytes do not match local tested delivery';status('complete',remote_archive_verified=True,remote_bytes=size,remote_sha256=h.hexdigest(),commit_url='https://github.com/'+REPO+'/commit/'+commit,archive_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v30_rc1/compile_test_v30_rc1.zip');print('V30_GITHUB_SOURCE_TEST_VERIFIED',commit,flush=True)
except Exception as e:
 status('failed',error=str(e));raise
