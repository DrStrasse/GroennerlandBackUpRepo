"""Publish additive V31 antenna patch, leaving all previous releases intact.
Uses existing authorized SSH; credentials/tokens never saved in deliverables.
"""
from pathlib import Path
import os,subprocess,json,hashlib,shutil,urllib.request,urllib.parse
R=Path('/home/user');S=R/'.cache/groennerland-github-v10-stage';D=R/'compile/v31_patch1';Q=R/'reports/v31';STATUS=R/'backup/V31_PATCH1_PUBLICATION.json';REPO='DrStrasse/GroennerlandBackUpRepo';KEY='/tmp/groennerland-v24-github-key';KNOWN='/tmp/groennerland-v24-known-hosts';SSH=['ssh','-i',KEY,'-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+KNOWN,'-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443'];env=os.environ.copy();env.update(GIT_SSH_COMMAND=' '.join(SSH+['-o','Hostname=ssh.github.com']),GIT_TERMINAL_PROMPT='0',PATH=str(R/'.local/bin')+':'+env.get('PATH',''));state={'scope':'V31 patch1: one parade helmet SMD over immutable V30. Failed cuff candidates excluded. Research/new user refs and tests included.','published':False,'remote_archive_verified':False}
def status(phase,**kw):state.update(phase=phase,**kw);STATUS.write_text(json.dumps(state,ensure_ascii=False,indent=2));print('V31_PATCH_PUBLICATION',phase,flush=True)
def git(*args):
 p=subprocess.run(['git',*args],cwd=S,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('Git command failed '+str(args[:2])+' '+p.stderr[-2200:])
 return p.stdout.strip()
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
try:
 assert not STATUS.exists(),'One-shot publisher already has a receipt; inspect/resume deliberately'
 receipt=json.loads((Q/'PATCH_ARCHIVE_VERIFICATION.json').read_text());assert receipt['antenna_tests_pass'] and receipt['overlay_sets_passed']==16 and receipt['boots_excluded'];assert json.loads((Q/'antenna_final_tests.json').read_text())['pass'];status('preflight',archive=receipt)
 assert Path(KEY).is_file();assert not git('status','--porcelain'),'Staging Git tree is not clean';before=git('rev-parse','HEAD');assert git('ls-remote','origin','refs/heads/main').split()[0]==before;state['previous_commit']=before
 out=S/'compile/v31_patch1';assert not out.exists();out.mkdir(parents=True)
 for name in ['README.md','PATCH_MANIFEST.json','SHA256SUMS.txt','FILES_SHA256.json','apply_patch.py']:copy(D/name,out/name)
 # One binary ZIP; no duplicate worktree binary or LFS clean-filter temporary copy.
 archive=D/'antenna_patch_v31_1.zip'
 with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==receipt['sha256']
 oid=receipt['sha256'];cache=S/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True)
 if not cache.exists():os.link(archive,cache)
 (out/archive.name).write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(receipt['bytes'])+'\n')
 scripts=['smd_io_v26.py','extract_helmet_provenance_v31.py','fit_helmet_antenna_v31.py','verify_antenna_v31.py','test_render_v31.py','fit_boot_cuffs_v31.py','apply_antenna_patch_v31.py','package_antenna_patch_v31.py','publish_antenna_patch_v31.py']
 for name in scripts:copy(R/'scripts'/name,S/'scripts'/name)
 reportfiles=['REQUIREMENTS_AND_RESEARCH.md','antenna_final_tests.json','antenna_candidate.json','cuff_serialized_and_motion_tests.json','PATCH_ARCHIVE_VERIFICATION.json','authorized_old_preview_cleanup.json','helmet_provenance.json','antenna_orientation_rejected.json','antenna_sharpbend_rejected_tests.json','antenna_uturn_rejected_tests.json']
 for name in reportfiles:copy(Q/name,S/'reports/v31'/name)
 copy(D/'qa/OVERLAY_VALIDATION.json',S/'reports/v31/OVERLAY_VALIDATION.json')
 banner='''# V31 patch 1 — крепление антенны (поверх V30 RC1)

- [Скачать патч](compile/v31_patch1/antenna_patch_v31_1.zip) — Download raw file или Git LFS.
- [Установка и ограничения](compile/v31_patch1/README.md), [SHA256](compile/v31_patch1/SHA256SUMS.txt).
- [Проверки геометрии](reports/v31/antenna_final_tests.json), [заметки и английские источники](reports/v31/REQUIREMENTS_AND_RESEARCH.md).

Только парадный шлем в объединённой модели киборга: опора по поверхности шлема, разъём к проводке, новый кабель, антенна +5,5 см и закрытые торцы. Независимый BST-импорт без ошибки координат; новое замкнутое железо/кабель прошли проверку геометрии; 16 наборов входных файлов после наложения патча прошли проверку зависимостей. **Компилятор и игра не запускались.**

Первый кандидат сужения сапог отклонён (0/222 контактных тестов) и НЕ входит в патч. Колени/локти и остальные запросы не объявлены исправленными. Это добавка к V30, не полный новый релиз. Исходный V30 и история ниже сохранены.

---

'''
 (S/'README.md').write_text(banner+(S/'README.md').read_text());git('add','README.md','compile/v31_patch1','reports/v31',*['scripts/'+n for n in scripts]);status('committing');git('commit','-m','V31 patch1: seated rear helmet comms, side connector and antenna +5.5cm; reject failed boot fit');commit=git('rev-parse','HEAD');assert 'oid sha256:'+oid in git('show','HEAD:compile/v31_patch1/'+archive.name)
 status('pushing',commit=commit);git('push','origin','main');assert git('ls-remote','origin','refs/heads/main').split()[0]==commit;status('verifying_remote',published=True,commit=commit)
 authproc=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':receipt['bytes']}]}).encode()
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
 obj=batch['objects'][0];assert obj['oid']==oid and not obj.get('error');action=obj['actions']['download'];url=action['href'];u=urllib.parse.urlparse(url);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();size=0
 with urllib.request.urlopen(urllib.request.Request(url,headers=action.get('header',{})),timeout=180) as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block);size+=len(block)
 assert h.hexdigest()==oid and size==receipt['bytes'];status('complete',remote_archive_verified=True,remote_bytes=size,remote_sha256=h.hexdigest(),commit_url='https://github.com/'+REPO+'/commit/'+commit,archive_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v31_patch1/'+archive.name);print('V31_PATCH_REMOTE_ARCHIVE_VERIFIED',commit,flush=True)
except Exception as e:status('failed',error=str(e));raise
