"""One-shot preview publication; no accepted archive replacement or patch release."""
from pathlib import Path
import sys,json,shutil,hashlib,urllib.request,urllib.parse,subprocess
sys.path.insert(0,str(Path(__file__).parent));import publish_v35_final as p
R=Path('/home/user');Q=Path('/var/tmp/gr38');T=p.S/'previews/officer_accessories_fit2';P=R/'backup/OFFICER_FIT2_PUBLICATION.json';assert not P.exists();assert p.git('status','--porcelain')=='';before=p.git('rev-parse','HEAD');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==before;pointer=p.git('show','HEAD:compile/v35/sources_v35.zip');fit=json.loads((Q/'glasses_fit/FIT_REPORT.json').read_text());assert len(fit['records'])==9;stage=json.loads((Q/'glasses_fit/STAGED_GLASS_INTEGRATION.json').read_text());assert stage['staged_human_source_sets']==15 and not stage['accepted_archive_modified']
T.mkdir(parents=True,exist_ok=True)
def cp(a,b):b.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(a,b)
for who in ['m04','m07','m09']:
 for style in ['01_oval','02_round','03_dark']:
  for ext in ['.jpg','_side.jpg','.blend','.smd']:cp(Q/'glasses_fit'/(who+'_'+style+ext),T/'glasses'/(who+'_'+style+ext))
for name in ['nose_closeup.jpg','FIT_REPORT.json','STAGED_GLASS_INTEGRATION.json']:cp(Q/'glasses_fit'/name,T/'glasses'/name)
for key in ['orpo','komitet','gestapo']:
 for suffix in ['_right_arm.jpg','_texture.png']:cp(Q/'bands'/(key+suffix),T/'bands'/(key+suffix))
cp(Q/'bands/ARMBANDS_REPORT.json',T/'bands/ARMBANDS_REPORT.json')
for name in ['FG_LOGO.png','ORPO_LOGO.png','KOMITET_LOGO.png','GESTAPO_LOGO.png']:cp(R/'uploads'/name,T/'supplied_artwork'/name)
# Exact preview source accessories only. Not an installable incremental package.
for name in ['01_oval','02_round','03_dark']:pass
for a in (Q/'band_overlay').rglob('*'):
 if a.is_file():cp(a,T/'band_preview_geometry'/a.relative_to(Q/'band_overlay'))
for name in ['fit_officer_glasses_v2.py','decode_glasses_fit_textures.py','preview_department_armbands.py','render_department_armbands.py','stage_approved_officer_glasses.py','publish_officer_fit2_previews.py']:cp(R/'scripts'/name,p.S/'scripts'/name)
text='''# Очки: посадка ближе к носу. Новые повязки: пробные рендеры

**Все три формы очков одобрены пользователем для офицеров.** Исправлены вынос мостика вперёд, носоупоры и дужки; сделана индивидуальная подгонка под male_04, male_07 и male_09. На male_07/male_09 учтена другая высота глаз, а не просто скопированы координаты male_04.

**Это публикация превью, не новая полная поставка. Утверждённый sources_v35.zip НЕ заменён.** Нагрудная плита киборга не редактировалась.

## Посадка у носа крупно

![Посадка у переносицы](glasses/nose_closeup.jpg)

Мостик теперь следует поверхности переносицы с малым технологическим зазором, носоупоры подведены к коже. Это статическая геометрическая примерка, не нативная игровая проверка. Source-прозрачность линз остаётся пробным материалом до игры.

## Очки: все три формы и все три лица

'''
for who in ['m04','m07','m09']:
 text+='### '+who+'\n\n'
 for style,title in [('01_oval','Овальная металлическая'),('02_round','Круглая металлическая'),('03_dark','Тёмная прямоугольная')]:
  stem=who+'_'+style;text+='**'+title+'**\n\n!['+title+'](glasses/'+stem+'.jpg)\n\n[Сбоку](glasses/'+stem+'_side.jpg) · [Blender](glasses/'+stem+'.blend)\n\n'
text+='''## Подключение для офицеров — подготовлено в изолированной рабочей копии

Пятнадцать человеческих исходных комплектов (12 служебных и 3 полевых), по три отдельных SMD на комплект. Новый последний bodygroup `glasses`: **0 — нет, 1 — овальные, 2 — круглые, 3 — тёмные прямоугольные**. Старые QC-директивы и порядок прежних bodypart/bodygroup не изменяются; существующие skin-семейства не трогаются. В полевых комплектах новые аксессуары получили именно исходный полевой bind-заголовок с минимальной компенсацией transform Head1; исходный скелет не переписывался.

Это ручной выбор bodygroup, не автоматическое ограничение по званию. [Отчёт подготовки](glasses/STAGED_GLASS_INTEGRATION.json). Рабочая подготовка ещё не означает публикацию нового полного архива. Здесь нет установочного патча.

## Новые повязки на ПРАВОЙ руке

Точная исходная геометрия, UV и веса принятой FG-повязки (доминирует `ValveBiped.Bip01_R_UpperArm`). Гербы взяты из повторно приложенных пользователем файлов. Удалён только внешний чёрный фон, соединённый с краями изображения; чёрное поле внутри герба сохранено. Гербы не перерисованы. FG в исходной модели не менялась.

'''
for key,title in [('orpo','ORPO — зелёная ткань'),('komitet','Komitet — красная ткань'),('gestapo','Gestapo — красная ткань')]:text+='### '+title+'\n\n!['+title+'](bands/'+key+'_right_arm.jpg)\n\n[Развёртка ткани с гербом](bands/'+key+'_texture.png)\n\n'
text+='''План выбора повязок: ORPO `нет / ORPO`, SEC `нет / Komitet / Gestapo`. Это пробные изображения и геометрия; новые переключатели повязок ещё не установлены в полный комплект.

## Ограничения и оставшаяся работа

- Blender-рендеры настоящих SMD/геометрии, не AI-генерация. Это не StudioMDL и не Garry’s Mod.
- Кожа: исходный RGB из VTF; её альфа, используемая Source для других целей, не делает кожу прозрачной в Blender. EyeRefract приближён для нейтрального просмотра. Лицо/исходная сетка/скелет не редактировались.
- Приведённые ray/nearest-distance тесты статические и не заменяют проверку мимики, полную знаковую коллизию или игровую проверку линз.
- Исправление фактуры брюк/кителя и более высокая/близкая посадка офицерской кобуры остаются отдельной незавершённой частью; здесь они не выдаются за выполненные.
- Перед новым полным архивом — согласование превью. Старый полный архив и одобренная плита не заменялись.
'''
(T/'README.md').write_text(text)
manifest={str(a.relative_to(T)):{'sha256':p.sha(a),'bytes':a.stat().st_size} for a in T.rglob('*') if a.is_file()};(T/'PREVIEW_MANIFEST.json').write_text(json.dumps(manifest,indent=2)+'\n');p.git('add','--sparse','previews/officer_accessories_fit2',*['scripts/'+n for n in ['fit_officer_glasses_v2.py','decode_glasses_fit_textures.py','preview_department_armbands.py','render_department_armbands.py','stage_approved_officer_glasses.py','publish_officer_fit2_previews.py']]);assert not p.git('diff','--cached','--name-only','compile');p.git('commit','-m','Preview only: approved three officer glasses seated close to nose on three heads; right-arm ORPO and SEC logo bands');commit=p.git('rev-parse','HEAD');assert p.git('show','HEAD:compile/v35/sources_v35.zip')==pointer;p.git('push','origin','main');assert p.git('ls-remote','origin','refs/heads/main').split()[0]==commit
# Verify remote LFS media bytes, not merely Git pointers.
objects={}
for a in T.rglob('*'):
 if not a.is_file():continue
 rel=str(a.relative_to(p.S))
 if p.git('check-attr','filter','--',rel).endswith(': lfs'):
  oid=p.sha(a);objects[oid]={'oid':oid,'size':a.stat().st_size,'file':str(a.relative_to(T))}
authproc=subprocess.run(p.SSH+['git@ssh.github.com','git-lfs-authenticate',p.REPO+'.git','download'],env=p.env,capture_output=True,text=True,check=True);auth=json.loads(authproc.stdout);href=auth['href'].rstrip('/');assert href in {'https://lfs.github.com/'+p.REPO,'https://github.com/'+p.REPO+'.git/info/lfs'};headers=dict(auth.get('header',{}));headers.update({'Content-Type':'application/vnd.git-lfs+json','Accept':'application/vnd.git-lfs+json'});body=json.dumps({'operation':'download','transfers':['basic'],'objects':[{'oid':v['oid'],'size':v['size']} for v in objects.values()]}).encode()
with urllib.request.urlopen(urllib.request.Request(href+'/objects/batch',data=body,headers=headers,method='POST'),timeout=90) as f:batch=json.load(f)
verified=[]
for obj in batch['objects']:
 assert not obj.get('error');action=obj['actions']['download'];u=urllib.parse.urlparse(action['href']);assert u.scheme=='https' and (u.hostname in ['github.com','lfs.github.com'] or any(u.hostname.endswith(s) for s in ['.githubusercontent.com','.github.com','.blob.core.windows.net','.amazonaws.com']));h=hashlib.sha256();size=0
 with urllib.request.urlopen(urllib.request.Request(action['href'],headers=action.get('header',{})),timeout=90) as f:
  for block in iter(lambda:f.read(1024*1024),b''):size+=len(block);h.update(block)
 assert h.hexdigest()==obj['oid'] and size==objects[obj['oid']]['size'];verified.append(objects[obj['oid']])
assert len(verified)==len(objects) and len(verified)>25;assert p.git('status','--porcelain')=='';P.write_text(json.dumps({'published':True,'commit':commit,'preview_url':'https://github.com/'+p.REPO+'/tree/'+commit+'/previews/officer_accessories_fit2','accepted_archive_pointer_unchanged':True,'remote_LFS_objects_verified':verified,'full_model_archive_updated':False,'compiler_executed':False,'game_executed':False},indent=2)+'\n');print('OFFICER_FIT2_PUBLISHED_REMOTE_VERIFIED',commit,len(verified),flush=True)
