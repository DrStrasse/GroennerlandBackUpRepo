"""Publish only separate eyeglass proposals; accepted full archive untouched."""
from pathlib import Path
import sys,json,shutil,hashlib,urllib.request,subprocess
sys.path.insert(0,str(Path(__file__).parent));import publish_v35_final as p
R=Path('/home/user');O=Path('/var/tmp/gr37/glasses');T=p.S/'previews/officer_glasses';receipt=R/'backup/GLASSES_PREVIEW_PUBLICATION.json'
assert not receipt.exists();assert p.git('status','--porcelain')=='';before=p.git('rev-parse','HEAD');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==before;old_pointer=p.git('show','HEAD:compile/v35/sources_v35.zip');report=json.loads((O/'PROPOSALS.json').read_text());assert len(report['proposals'])==3 and not report['accepted_archive_modified'];T.mkdir(parents=True,exist_ok=True)
files=[]
for key in ['01_oval','02_round','03_dark']:
 for ending in ['.jpg','_side.jpg','.blend','.smd']:
  name=key+ending;shutil.copyfile(O/name,T/name);files.append(name)
shutil.copyfile(O/'PROPOSALS.json',T/'PROPOSALS.json');shutil.copyfile(R/'scripts/preview_officer_glasses.py',p.S/'scripts/preview_officer_glasses.py');shutil.copyfile(R/'scripts/publish_glasses_preview.py',p.S/'scripts/publish_glasses_preview.py')
(T/'README.md').write_text('''# Очки офицера — три отдельных предложения для выбора

**Ничего не установлено в модели или QC. Полный утверждённый архив V35 не изменён.** Это первый этап согласования оправы; финальная подгонка всех личностей/материалов Source — после выбора.

Везде один и тот же неизменённый male_04, ракурс и освещение. Каждая оправа — настоящая отдельная геометрия с прозрачными линзами, дужками, мостиком и носоупорами. Здесь нейтральный Blender, не StudioMDL/игра. Кожа — декодированная исходная VTF; EyeRefract для этого рендера приближён отдельным нейтральным шейдером. Голова не редактировалась, скелет не менялся.

## 1 — тонкая овальная металлическая

![Вариант 1](01_oval.jpg)

[Вид сбоку](01_oval_side.jpg) · [Модель Blender](01_oval.blend)

## 2 — круглая металлическая

![Вариант 2](02_round.jpg)

[Вид сбоку](02_round_side.jpg) · [Модель Blender](02_round.blend)

## 3 — тёмная скруглённо-прямоугольная

![Вариант 3](03_dark.jpg)

[Вид сбоку](03_dark_side.jpg) · [Модель Blender](03_dark.blend)

SMD рядом — только геометрические предложения на исходной Head1, без установки и без готового QC/VMT. Не подменять ими файлы принятого комплекта. Нет утверждения готовности игровых линз, мимики/коллизий/всех голов. Предварительная проверка оправ по фронтальным лучам описана в PROPOSALS.json, это не полная проверка прилегания.
''')
p.git('add','--sparse','previews/officer_glasses','scripts/preview_officer_glasses.py','scripts/publish_glasses_preview.py');assert not p.git('diff','--cached','--name-only','compile');p.git('commit','-m','Preview only: three separate officer glasses proposals on unchanged male04; no installation');commit=p.git('rev-parse','HEAD');assert p.git('show','HEAD:compile/v35/sources_v35.zip')==old_pointer;p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==commit
# Independently stream the actual new LFS preview objects back from GitHub.
objects=[]
for name in files:
 if name.endswith('.smd'):continue
 data=(T/name).read_bytes();objects.append({'oid':hashlib.sha256(data).hexdigest(),'size':len(data),'file':name})
authproc=subprocess.run(p.SSH+['git@ssh.github.com','git-lfs-authenticate',p.REPO+'.git','download'],env=p.env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+p.REPO,'https://github.com/'+p.REPO+'.git/info/lfs'};heads=dict(auth.get('header',{}));heads.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':x['oid'],'size':x['size']} for x in objects]}).encode()
with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=heads,method='POST'),timeout=90) as f:batch=json.load(f)
expected={x['oid']:x for x in objects};verified=[]
for obj in batch['objects']:
 assert not obj.get('error');action=obj['actions']['download'];h=hashlib.sha256();size=0
 with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=90) as f:
  for block in iter(lambda:f.read(1024*1024),b''):size+=len(block);h.update(block)
 assert obj['oid']==h.hexdigest() and size==expected[obj['oid']]['size'];verified.append(expected[obj['oid']])
assert len(verified)==9;assert p.git('status','--porcelain')==''
receipt.write_text(json.dumps({'published':True,'commit':commit,'preview_url':'https://github.com/'+p.REPO+'/tree/'+commit+'/previews/officer_glasses','remote_LFS_objects_verified':verified,'accepted_archive_pointer_unchanged':True,'installed':False,'compiled':False},indent=2)+'\n');print('GLASSES_PREVIEW_PUBLISHED_REMOTE_VERIFIED',commit)
