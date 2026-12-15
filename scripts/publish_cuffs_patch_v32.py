"""Publish cumulative V32 cuff/antenna patch, leaving all previous releases intact.
Uses existing authorized SSH; credentials/tokens never saved in deliverables.
"""
from pathlib import Path
import os,subprocess,json,hashlib,shutil,urllib.request,urllib.parse
R=Path('/home/user');S=R/'.cache/groennerland-github-v10-stage';D=R/'compile/v32_patch1';Q=R/'reports/v32';STATUS=R/'backup/V32_PATCH1_PUBLICATION.json';REPO='DrStrasse/GroennerlandBackUpRepo';KEY='/tmp/groennerland-v24-github-key';KNOWN='/tmp/groennerland-v24-known-hosts';SSH=['ssh','-i',KEY,'-o','IdentitiesOnly=yes','-o','UserKnownHostsFile='+KNOWN,'-o','StrictHostKeyChecking=yes','-o','BatchMode=yes','-o','ConnectTimeout=20','-p','443'];env=os.environ.copy();env.update(GIT_SSH_COMMAND=' '.join(SSH+['-o','Hostname=ssh.github.com']),GIT_TERMINAL_PROMPT='0',PATH=str(R/'.local/bin')+':'+env.get('PATH',''));state={'scope':'V32 cumulative source patch: 72 service boot states plus V31 antenna; 258 motion/contact checks. No Source compile/game acceptance.','published':False,'remote_archive_verified':False}
def status(phase,**kw):state.update(phase=phase,**kw);STATUS.write_text(json.dumps(state,ensure_ascii=False,indent=2));print('V32_PATCH_PUBLICATION',phase,flush=True)
def git(*args):
 p=subprocess.run(['git',*args],cwd=S,env=env,capture_output=True,text=True)
 if p.returncode:raise RuntimeError('Git command failed '+str(args[:2])+' '+p.stderr[-2200:])
 return p.stdout.strip()
def copy(src,dst):dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
try:
 assert not STATUS.exists(),'One-shot publisher already has a receipt; inspect/resume deliberately'
 receipt=json.loads((Q/'PATCH_ARCHIVE_VERIFICATION.json').read_text());assert receipt['motion_tests_passed']==receipt['motion_tests_total']==258 and receipt['overlay_sets_passed']==16 and receipt['replacement_paths']==73;assert json.loads((Q/'WF_CUFF_TESTS.json').read_text())['all_pass'];status('preflight',archive=receipt)
 assert Path(KEY).is_file();assert not git('status','--porcelain'),'Staging Git tree is not clean';before=git('rev-parse','HEAD');assert git('ls-remote','origin','refs/heads/main').split()[0]==before;state['previous_commit']=before
 out=S/'compile/v32_patch1';assert not out.exists();out.mkdir(parents=True)
 for name in ['README.md','PATCH_MANIFEST.json','SHA256SUMS.txt','FILES_SHA256.json','apply_patch.py']:copy(D/name,out/name)
 # One binary ZIP; no duplicate worktree binary or LFS clean-filter temporary copy.
 archive=D/'cuffs_cumulative_patch_v32_1.zip'
 with archive.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==receipt['sha256']
 oid=receipt['sha256'];cache=S/'.git/lfs/objects'/oid[:2]/oid[2:4]/oid;cache.parent.mkdir(parents=True,exist_ok=True)
 if not cache.exists():os.link(archive,cache)
 (out/archive.name).write_text('version https://git-lfs.github.com/spec/v1\noid sha256:'+oid+'\nsize '+str(receipt['bytes'])+'\n')
 scripts=['smd_io_v26.py','rebuild_boot_cuffs_v32.py','fit_cuff_weights_v32.py','test_cuffs_v32.py','render_cuffs_v32.py','apply_cuffs_patch_v32.py','package_cuffs_patch_v32.py','publish_cuffs_patch_v32.py']
 for name in scripts:copy(R/'scripts'/name,S/'scripts'/name)
 reportfiles=['WF_CUFF_TESTS.json','WF_VARIANT_COVERAGE.json','WEIGHT_FIT_METRICS.json','cuff_weightfit.json','cuff_rebuild.json','CUFF_TESTS.json','PATCH_ARCHIVE_VERIFICATION.json']
 for name in reportfiles:copy(Q/name,S/'reports/v32'/name)
 copy(D/'qa/OVERLAY_VALIDATION.json',S/'reports/v32/OVERLAY_VALIDATION.json')
 banner='''# V32 patch 1 — кромки сапог, веса и прежняя антенна V31

- [Скачать накопительный патч поверх V30](compile/v32_patch1/cuffs_cumulative_patch_v32_1.zip) — Download raw file или Git LFS.
- [Установка и ограничения](compile/v32_patch1/README.md), [SHA256](compile/v32_patch1/SHA256SUMS.txt).
- [Контакт/деформация/BST](reports/v32/WF_CUFF_TESTS.json), [матрица 72 вариантов](reports/v32/WF_VARIANT_COVERAGE.json).

Перестроены верхние кромки высоких и шнурованных сапог в 72 служебных состояниях male04/07/09; новые веса следуют реальной ткани. Брюки/лампасы, подошвы и шнуровка сохранены. Включён предыдущий патч антенны V31; достаточно установить V32 поверх распакованного V30.

**258/258** локальных проверок контакта/деформации прошли прежний допуск; в проверенных точках кромки пересечений нет. Более строгая цель выполнена в **244/258** случаях: предельный зазор до 5,34 мм остаётся. Независимый BST-импорт 6 геометрий — ошибка координат 0; проверены SHA всех 72 путей. Наложенное дерево:16/16 наборов входов PASS. **Компилятор и игра не запускались.** Плотность геометрии выросла, LOD и реальный Source-бюджет ещё надо проверить.

Полевые сапоги, колени/локти и остальные пункты не объявлены исправленными. Исходные V30/V31 и вся история ниже сохранены.

---

'''
 (S/'README.md').write_text(banner+(S/'README.md').read_text());git('add','README.md','compile/v32_patch1','reports/v32',*['scripts/'+n for n in scripts]);status('committing');git('commit','-m','V32 cumulative patch: garment-following boot cuffs, fitted skin weights, 258 contact tests; retain V31 antenna');commit=git('rev-parse','HEAD');assert 'oid sha256:'+oid in git('show','HEAD:compile/v32_patch1/'+archive.name)
 status('pushing',commit=commit);git('push','origin','main');assert git('ls-remote','origin','refs/heads/main').split()[0]==commit;status('verifying_remote',published=True,commit=commit)
 authproc=subprocess.run(SSH+['git@ssh.github.com','git-lfs-authenticate',REPO+'.git','download'],env=env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+REPO,'https://github.com/'+REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':oid,'size':receipt['bytes']}]}).encode()
 with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
 obj=batch['objects'][0];assert obj['oid']==oid and not obj.get('error');action=obj['actions']['download'];url=action['href'];u=urllib.parse.urlparse(url);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();size=0
 with urllib.request.urlopen(urllib.request.Request(url,headers=action.get('header',{})),timeout=180) as f:
  for block in iter(lambda:f.read(1024*1024),b''):h.update(block);size+=len(block)
 assert h.hexdigest()==oid and size==receipt['bytes'];status('complete',remote_archive_verified=True,remote_bytes=size,remote_sha256=h.hexdigest(),commit_url='https://github.com/'+REPO+'/commit/'+commit,archive_url='https://github.com/'+REPO+'/blob/'+commit+'/compile/v32_patch1/'+archive.name);print('V32_PATCH_REMOTE_ARCHIVE_VERIFIED',commit,flush=True)
except Exception as e:status('failed',error=str(e));raise
