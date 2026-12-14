from pathlib import Path
from PIL import Image
import io,base64,html,json,zipfile,hashlib
R=Path('/home/user');O=R/'design/v11'
FAMS=[('fg','Жандармерия','#a82b36','Серо-зелёная основа, красные отличия. Авторская длинная MP-повязка, перепосаженная на рукав.'),('orpo','Полиция Порядка','#4c9bcc','Тёмно-зелёная основа, голубой кант брюк и манжет, ведомственный околыш и погоны.'),('army','Пехота','#c4a14b','Приглушённая полевая зелень, жёлтые ведомственные полосы и узкая отделка.'),('sec','Гестапо / Комитет','#396e98','Чёрная основа, тёмно-голубая отделка и околыш; тёмно-синие полосы погон по канону.')]
masters=json.loads((O/'MASTER_VERIFICATION.json').read_text());source=json.loads((O/'source/VERIFICATION.json').read_text());roundtrip=json.loads((O/'source/ROUNDTRIP.json').read_text())
assert len(masters)==8 and all(r['pass'] for r in masters)
assert len(source)==8 and all(not r['errors'] for r in source)
assert len(roundtrip)==8 and all(r['pass'] for r in roundtrip)
figures=[]
def fig(name,title,description=''):
 p=O/name;im=Image.open(p).convert('RGB');im.thumbnail((1100,1150));b=io.BytesIO();im.save(b,format='JPEG',quality=89);data=base64.b64encode(b.getvalue()).decode();figures.append(name)
 return f'<figure><a href="{html.escape(name)}"><img src="data:image/jpeg;base64,{data}" alt="{html.escape(title)}" width="{im.width}" height="{im.height}"></a><figcaption><b>{html.escape(title)}</b><p>{html.escape(description)}</p><a href="{html.escape(name)}">Полноразмерный Blender PNG ↗</a></figcaption></figure>'
css='''*{box-sizing:border-box}body{margin:0;background:#0d151a;color:#e2e9e7;font:15px system-ui,sans-serif}main{max-width:1380px;margin:auto;padding:40px 28px}header{border-top:3px solid #91b4a7;padding:22px 0}.eyebrow{font-size:11px;letter-spacing:2px;color:#91b4a7}h1{font-size:clamp(30px,5vw,52px);font-weight:570;letter-spacing:-1.5px;margin:14px 0}h2{font-size:28px;font-weight:550;letter-spacing:-.5px}h3{font-size:18px;font-weight:550}p,li{line-height:1.75;color:#aebdbd}a{color:#aacdc3;text-underline-offset:4px}.status{padding:20px 24px;border-left:3px solid #c2a56c;background:#232923;margin:24px 0;line-height:1.8}.status strong{color:#e1ce9d}.grid{display:grid;grid-template-columns:1fr 1fr;gap:18px}.cards{display:grid;grid-template-columns:repeat(4,1fr);gap:12px;margin:24px 0}.card{background:#142127;border:1px solid #304148;padding:18px;border-top:3px solid var(--color);border-radius:6px}.card p{font-size:12px}.card b{font-size:16px}figure{margin:0;background:#132027;border:1px solid #2e4147;border-radius:7px;overflow:hidden}figure img{display:block;width:100%;height:auto}figcaption{padding:17px 20px}figcaption p{font-size:13px;margin:7px 0}figcaption a{font-size:12px}section{padding-top:28px;margin:18px 0 32px;border-top:1px solid #2e4147}.sub{font-size:12px;color:#8fa8a4}.details{margin-top:18px}.downloads{display:flex;gap:10px;flex-wrap:wrap;margin:24px 0}.downloads a{display:block;padding:12px 17px;background:#20353a;border:1px solid #4b6a68;border-radius:4px;text-decoration:none}table{border-collapse:collapse;width:100%;font-size:12px}th,td{border-bottom:1px solid #31434a;text-align:left;padding:12px 10px}th{color:#9db8b0}footer{border-top:1px solid #31434a;padding-top:18px;font-size:12px;color:#8fa6a0}@media(max-width:800px){main{padding:24px 15px}.cards{grid-template-columns:1fr 1fr}.grid{gap:8px}figcaption{padding:11px}figcaption b{font-size:13px}}@media(max-width:520px){.grid{grid-template-columns:1fr}.cards{grid-template-columns:1fr 1fr}h2{font-size:23px}}'''
page=['<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Грённерланд · V11 · Ведомственная униформа</title><style>'+css+'</style><main><header><div class="eyebrow">GROENNERLAND / V11 / BLENDER → SOURCE WORKBENCH</div><h1>Ведомственная униформа</h1><p>Четыре цветовых семейства · восемь отдельных офисных и парадных сцен · настоящие Blender-рендеры. Полевые модели не заменены этими вариантами.</p></header>']
page.append('<div class="cards">'+''.join(f'<div class="card" style="--color:{c}"><b>{label}</b><p>{desc}</p></div>' for f,label,c,desc in FAMS)+'</div>')
page.append('<div class="status"><strong>Рабочая версия, не игровая приёмка.</strong> Удалены два лишних шнура возле горла. Риг и геометрия головы сохранены; в исходной V10 нет лицевых shape keys, перенос VTA ещё требуется. Отдельно подготовлены QC/SMD/VMT/VTF, но Crowbar.exe и studiomdl здесь не запускались. Диагностическое упрощение погон не является утверждённым финальным LOD. Эмблема №16 по-прежнему приблизительная, планки — образцы размещения, не утверждённые награды.</div><div class="downloads"><a href="V11_Working_models.zip">8 Blender-мастеров · ZIP</a><a href="V11_Source_workbench.zip">Source + Crowbar · ZIP</a><a href="SOURCE_STATUS.md">Статус компиляции и ограничения</a><a href="../../GROENNERLAND_MEMORY.md">Единая память MD</a></div>')
page.append('<section><div class="eyebrow">01 / ИСПРАВЛЕНИЕ ГОРЛА</div><h2>Наконечники окантовки убраны из мешей</h2><p>Причина подтверждена сравнительным рендером: два прежних V05_collar_edge проходили у внутренней кромки воротника. В V11 они удалены целиком, а не скрыты ракурсом. Голова и лицевые формы не редактировались.</p><div class="grid">'+fig('neck_close_before.png','До · V10','Маленькие тёмные наконечники по обеим сторонам шеи.')+fig('army_office_neck_clean.png','После · V11','Тот же фронтальный ракурс, камера и свет. Два лишних объекта удалены.')+'</div></section>')
for i,(f,label,c,desc) in enumerate(FAMS,2):
 page.append(f'<section><div class="eyebrow">0{i} / {f.upper()}</div><h2>{label}</h2><p>{desc}</p><div class="grid">')
 for role,title in [('office','Офисный'),('parade','Парадный')]:page.append(fig(f'{f}_{role}_full.png',title+' · полный рост','Погоны №6 в офисном варианте, №9 в парадном. Геометрия фуражки и широкий парадный ремень сохранены.'))
 page.append('</div><div class="grid details">')
 for role,title in [('office','Офисный'),('parade','Парадный')]:page.append(fig(f'{f}_{role}_upper.png',title+' · верх формы'))
 page.append('</div>')
 if f=='fg':page.append('<div class="grid details">'+fig('fg_office_mp_side.png','Длинная MP-повязка · офисный','Исходный авторский меш, UV и рисунок. Посадка под текущий рукав; сохранена толщина оболочки.')+fig('fg_parade_mp_side.png','Длинная MP-повязка · парадный')+'</div>')
 page.append('<p class="sub">Blender: '+f'<a href="{f}_office.blend">{f}_office.blend</a> · <a href="{f}_parade.blend">{f}_parade.blend</a></p></section>')
page.append('<section><div class="eyebrow">06 / SOURCE PREPARATION</div><h2>Не только рендеры: экспортная сборка</h2><p>В каждом варианте: 58 костей, body.smd, 17 парных SMD погон, idle.smd, основные и альтернативные QC, цветовой атлас и текстурированные материалы. Основной QC реализует 17 отдельных бодигрупп; Lua-помощник оставляет ровно одну пару включённой.</p><table><tr><th>Вариант</th><th>Расчётные split-вершины</th><th>Материалы</th><th>SMD roundtrip</th></tr>')
for r in source:page.append(f'<tr><td>{r["variant"]}</td><td>{r["aggregate_split_vertices_upper_bound"]:,}</td><td>{r["source_material_count"]}</td><td>проверен; не MDL</td></tr>')
page.append('</table><p>Бюджет после оптимизации укладывается в консервативный предел 65 536 split-вершин. Это результат нашего парсера, а не отчёт компилятора. VTF декодированы независимо через SourceIO. Обратный импорт SMD проверяет только обмен Blender ↔ SMD.</p><p><strong>До production:</strong> реальная компиляция/обратный импорт MDL, финальный bake/LOD, flex/VTA, движущиеся глаза, анимации и простая проверенная ragdoll-физика. <a href="SOURCE_STATUS.md">Подробный статус и инструкция Crowbar →</a></p></section><footer>Все изображения — рендеры реальной Blender-геометрии, не генерация изображений. Оригиналы и V10 сохранены. V11 ещё не утверждена автором.</footer></main></html>')
(O/'Preview.html').write_text(''.join(page),encoding='utf-8')
# Reproducible export packages. Memory copy is the state at packaging time.
with zipfile.ZipFile(O/'V11_Working_models.zip','w',zipfile.ZIP_DEFLATED,compresslevel=5) as z:
 for p in sorted(O.glob('*.blend')):z.write(p,p.name)
 for p in [O/'README.md',O/'MASTER_VERIFICATION.json',R/'GROENNERLAND_MEMORY.md']:z.write(p,p.name)
 for p in sorted((R/'scripts').glob('*v11.py')):z.write(p,'scripts/'+p.name)
with zipfile.ZipFile(O/'V11_Source_workbench.zip','w',zipfile.ZIP_DEFLATED,compresslevel=6) as z:
 for p in sorted((O/'source').rglob('*')):
  if p.is_file():z.write(p,'source/'+str(p.relative_to(O/'source')))
 for p in [O/'SOURCE_STATUS.md',O/'README.md',R/'GROENNERLAND_MEMORY.md']:z.write(p,p.name)
 for p in sorted((R/'scripts').glob('*v11.py')):z.write(p,'scripts/'+p.name)
 z.write(R/'tools/Crowbar_0.74/app/Crowbar.exe','Crowbar_0.74/Crowbar.exe')
for name in ['V11_Working_models.zip','V11_Source_workbench.zip']:
 with zipfile.ZipFile(O/name) as z:assert z.testzip() is None
hashes={}
for p in sorted(O.iterdir()):
 if p.is_file() and p.suffix in {'.blend','.png','.html','.zip'}:hashes[p.name]={'bytes':p.stat().st_size,'sha256':hashlib.sha256(p.read_bytes()).hexdigest()}
report={'status':'V11_LOCAL_DELIVERABLES_VERIFIED_NOT_COMPILED','masters':8,'departmental_renders':19,'gallery_figures':len(figures),'source_variants':8,'compiled':False,'files':hashes}
(O/'RELEASE_VERIFICATION.json').write_text(json.dumps(report,indent=2));print('V11_PACKAGE_COMPLETE',len(figures),flush=True)
