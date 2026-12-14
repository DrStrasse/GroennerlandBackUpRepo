from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,base64,io,html,csv,zipfile
O=Path('/home/user/design/v08');font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
common=['Солдат','Ефрейтор','Сержант','Штабс-Сержант','Обергаупт-Сержант','Фельдфебель','Штабс-Фельдфебель','Лейтенант','Обер-Лейтенант','Гауптманн','Майор','Оберст-Лейтенант (Подполковник)','Оберст','Генерал-Майор','Генерал-Лейтенант','Генерал-Оберст','Генерал-Фельдмаршал']
fg=common.copy();fg[0]='Рядовой';fg[2]='Обер-Сержант';fg[16]='Генерал-Фельджандарм'
pol=fg.copy();pol[16]='Генерал-Оберполицай'
sec=['Кандидат','Младший Агент','Агент','Офицер ГБ 3 степени','Офицер ГБ 2 степени']+['Название не задано']*11+['Генерал-Оберфельдкоммандо']
devices=['Без знаков звания','1 тонкая поперечная полоса','2 поперечные полосы, каждая на 5,5 мм шире №1','3 поперечные полосы','Широкая продольная полоса + 1 малая серебряная звезда','Продольная полоса + 2 малые серебряные звезды','Продольная полоса + 3 малые серебряные звезды','2 серебряные звезды; без полос','3 серебряные звезды ближе к наружному концу','4 малые звезды + серебристое плетение восьмёркой','1 большая серебряная звезда + серебристое плетение','2 большие серебряные звезды у наружного края + плетение','3 большие серебряные звезды + серебристое плетение','Золотое плетение + 1 крупный золотой ромб','Золотое плетение + 2 крупных золотых ромба','Золотое плетение + 3 крупных золотых ромба','Золотое плетение + золотой рельеф меч / планета / шестерня; приближённая реконструкция']
rows=[{'№':i,'Пехота':common[i],'Жандармерия':fg[i],'Полиция Порядка':pol[i],'Комитет':sec[i],'Гестапо':sec[i],'Знаки':devices[i]} for i in range(17)]
(O/'Rank_table_v08.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2))
with (O/'Rank_table_v08.csv').open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]),delimiter=';');w.writeheader();w.writerows(rows)
md='# V08 — таблица погон №0–16\n\nПлетение начинается с №9. Все полосы с №1 — ведомственного цвета. №13–15 — золотые ромбы. Одинаковые знаки на обоих плечах.\n\n'
md+='| № | Пехота | Жандармерия | Полиция Порядка | Комитет / Гестапо | Знаки |\n|---|---|---|---|---|---|\n'
for r in rows:md+='| '+' | '.join(str(r[k]) for k in ['№','Пехота','Жандармерия','Полиция Порядка','Комитет','Знаки'])+' |\n'
md+='\nДля спецслужб названия №5–15 не заданы автором. Общевойсковые названия на них автоматически не перенесены.\n\n№16: временная ручная рельефная реконструкция меча / планеты / шестерни. Исходное новое вложение отсутствовало на диске, поэтому точное соответствие авторскому рисунку не заявляется.\n'
(O/'Rank_table_v08.md').write_text(md)
familyinfo={'ARMY':('ПЕХОТА','Жёлтые полосы',common),'FG':('ПОЛЕВАЯ ЖАНДАРМЕРИЯ','Красные полосы',fg),'ORPO':('ПОЛИЦИЯ ПОРЯДКА','Голубые полосы',pol),'SEC':('КОМИТЕТ / ГЕСТАПО','Тёмно-синие полосы',sec)}
labeled=[]
for fam,(title,subtitle,names) in familyinfo.items():
 src=O/f'ranks_{fam}.png';assert src.exists(),src;im=Image.open(src).convert('RGB');d=ImageDraw.Draw(im);W,H=im.size
 d.rectangle((0,0,W,125),fill=(28,38,36));d.text((60,24),'V08   /   '+title,font=ImageFont.truetype(bold,48),fill='#f0eee4');d.text((W-60,38),subtitle+' · №0–16',font=ImageFont.truetype(font,34),fill='#d8c68a',anchor='ra')
 for rank in range(17):
  col=rank%9;line=rank//9;cx=(col*2.25-9)*W/20.9+W/2;yp=150 if line==0 else 1205
  d.text((cx,yp),f'{rank:02d}',font=ImageFont.truetype(bold,40),fill='#f0eee4',anchor='mm')
  # Full titles remain in the table. Fit the caption to its real catalog column.
  text=names[rank];size=27
  while d.textlength(text,font=ImageFont.truetype(font,size))>355 and size>17:size-=1
  d.text((cx,1057 if line==0 else 2128),text,font=ImageFont.truetype(font,size),fill='#e7ebe5',anchor='mm')
 d.text((W-45,2170),'№16 — приближённый рельеф; нужен исходник эмблемы для точной копии',font=ImageFont.truetype(font,27),fill='#e6c38a',anchor='ra')
 out=O/f'ranks_{fam}_labeled.jpg';im.save(out,quality=94,subsampling=0,optimize=True);labeled.append(out)
# The HTML is fully static, its visible images are embedded and require no network or scripts.
def embedded(path,quality=91):
 im=Image.open(path).convert('RGB');buf=io.BytesIO();im.save(buf,format='JPEG',quality=quality,subsampling=0,optimize=True);return 'data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()
def figure(path,title,note=''):
 return '<figure><figcaption><b>'+html.escape(title)+'</b><span>'+html.escape(note)+'</span></figcaption><img loading="lazy" src="'+embedded(path)+'" alt="'+html.escape(title)+'"></figure>'
page='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>V08 — фуражки и погоны №0–16</title><style>*{box-sizing:border-box}body{margin:0;background:#101917;color:#e5e9e3;font:17px/1.6 system-ui,sans-serif}main{max-width:1500px;margin:auto;padding:36px 24px}h1{font-size:clamp(30px,5vw,60px);line-height:1.12}h2{margin:55px 0 16px;font-size:30px}h3{font-size:23px}.eyebrow{letter-spacing:.16em;color:#d6bd79}p,li{max-width:1050px}.note{border-left:4px solid #d6bd79;background:#202a26;padding:18px 22px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,470px),1fr));gap:20px}figure{margin:24px 0;background:#1b2723;border:1px solid #34453d}figcaption{padding:15px 20px}figcaption span{display:block;font-size:14px;color:#bbc6bd}img{display:block;width:100%;height:auto}.scroll{overflow-x:auto}table{border-collapse:collapse;width:100%;font-size:14px}td,th{padding:11px;border:1px solid #3d4e45;min-width:110px;text-align:left;vertical-align:top}th{background:#2a382f}td:last-child{min-width:250px}a{color:#dec88a}.small{font-size:14px;color:#bac5bd}code{color:#dec88a}</style><main><div class="eyebrow">ГРЁННЕРЛАНД / РАБОЧАЯ ВЕРСИЯ 08</div><h1>Цельный ромб.<br>Погоны №0–16.</h1><p>Настоящая геометрия и рендеры Blender. Отдельные копии офисной и парадной формы на основе V07. Корпус формы, ремень, наградные планки, тулья и чёрный козырёк сохранены без изменения вершин.</p><div class="note"><b>Что ещё не окончательно:</b> эмблема №16 — приближённая ручная реконструкция «меч / планета / шестерня», а не импорт авторского изображения. Новое вложение отсутствовало в рабочей папке; для точной копии нужен исходник. Мелкая карта упрощена. Названия спецзваний №5–15 не выдуманы.</div><h2>01 / Фуражки</h2><p>Ромб опущен на 2,5 мм в принятом масштабе 25,4 мм на единицу модели. Обе поверхности знака теперь жёсткие и плоские: верхний угол не повторяет складку ткани.</p><div class="grid">'''
for role,label in [('human_office','Офисная'),('human_parade','Парадная')]:
 for shot,view in [('cap_front','спереди'),('cap_quarter','три четверти')]:page+=figure(O/f'{role}_{shot}.png',label+' фуражка — '+view)
page+='</div><h2>02 / Полная линейка погон</h2><p>№0 — без знаков звания. Ведомственные полосы — с №1; плетение восьмёркой — с №9; золотые ромбы — №13–15. Верх каждого образца обращён к воротнику, низ — к наружному плечевому краю. На №0 видна только общая конструктивная пуговица.</p>'
for fam,path in zip(familyinfo,labeled):page+=figure(path,familyinfo[fam][0],familyinfo[fam][1]+'; все номера подписаны. Комитет и Гестапо используют один цветовой комплект.')
page+='<h2>03 / Посадка на настоящей форме</h2><p>В каждой человеческой сцене — 68 переключаемых пар (17 номеров × 4 цветовых комплекта). Знаки на левом и правом плечах одинаковы; крепление жёсткое к исходным ключицам. Цвет погона сам по себе не превращает всю форму в отдельную ведомственную модель. №9 выбран лишь для демонстрации, не как каноническое личное звание.</p><div class="grid">'
for role,label in [('human_office','Офисная'),('human_parade','Парадная')]:
 for shot,view in [('upper_09','общий вид, №9'),('shoulders_09','оба плеча, №9'),('shoulder_16','погон №16 — временный рельеф')]:page+=figure(O/f'{role}_{shot}.png',label+' — '+view)
page+='</div>'+figure(O/'rank16_detail.png','№16 / Крупный вид рельефа','Ручная реконструкция, не точная копия отсутствующего исходника.')
page+='<h2>04 / Звания и знаки</h2><div class="scroll"><table><thead><tr>'+''.join('<th>'+html.escape(x)+'</th>' for x in ['№','Пехота','Жандармерия','Полиция Порядка','Комитет / Гестапо','Знаки'])+'</tr></thead><tbody>'
for r in rows:page+='<tr>'+''.join('<td>'+html.escape(str(r[k]))+'</td>' for k in ['№','Пехота','Жандармерия','Полиция Порядка','Комитет','Знаки'])+'</tr>'
page+='</tbody></table></div><h2>05 / Как переключать варианты в Blender</h2><ol><li>Откройте <code>human_office.blend</code> или <code>human_parade.blend</code>.</li><li>В Text Editor выберите текст <code>V08_SWITCH_RANK.py</code>.</li><li>Задайте <code>FAMILY</code>: ARMY / FG / ORPO / SEC и <code>RANK</code>: от 0 до 16. Выполните Run Script. Оба плеча переключатся вместе.</li><li>В <code>Rank_library_v08.blend</code> отдельно хранится плоская библиотека; текст <code>V08_CATALOG_SWITCH.py</code> переключает её цвет.</li></ol><h2>06 / Проверка и границы готовности</h2><p>58 исходных костей и их иерархия сохранены. На всех новых вариантах проверены веса, UV, нулевые треугольники и соответствие пар; жёсткость проверена в трёх синтетических поворотах. Это не проверка коллизий и не подтверждение совместимости с Source/GMod.</p><p class="small">Финальный bake/атлас, LOD, Source-компиляция, игровые анимации, flex и физика ещё не приняты. Наградные планки остались образцами без придуманных наград. Версия V08 сохранена локально; автоматическая выгрузка на GitHub не выполнялась.</p></main></html>'
(O/'Preview.html').write_text(page)
readme='''# V08 — рабочие Blender-модели и погоны

Оригиналы V07 не изменены. Новая версия: жёсткий плоский ромб фуражки ниже на2,5мм (допущение25,4мм/единицу), отдельные варианты погон0–16. Остальная геометрия V07 сохранена.

## Файлы
- human_office.blend / human_parade.blend — две формы с68парами переключаемых погон (4общих цвета×17номеров). Для Комитета и Гестапо общий SECкомплект. Изначально включён ARMY09 — только демонстрация.
- Rank_library_v08.blend — отдельная плоская библиотека всех68вариантов, изначально показана пехота.
- Preview.html — автономная статическая галерея, изображения встроены.
- ranks_*_labeled.jpg — полноразмерные подписанные таблицы; ranks_*.png — прямые исходные Blender-рендеры.
- Rank_table_v08.md / .csv / .json — названия и знаки. CSV UTF-8BOM, разделитель «;».
- *_v08_qa.json / *_v08_build.json — проверки и ограничения.

## Переключение
В Blender Text Editor открыть встроенный V08_SWITCH_RANK.py, установить FAMILY="ARMY"/"FG"/"ORPO"/"SEC", RANK=0..16, RunScript. Меняются сразу оба плеча. В библиотеке свой V08_CATALOG_SWITCH.py.
Не включать несколько вариантов одновременно: они занимают одно место.

## Неокончательные элементы
№16 — приближённая ручная реконструкция меча, планеты и шестерни. Новое пользовательское вложение было видно в переписке, но отсутствовало на диске. Исходное изображение НЕ импортировано и НЕ обведено; точность воспроизведения НЕ утверждается. Для точного знака нужно получить файл повторно. Континенты упрощены.
Названия спецслужб5–15 не заданы автором: оставлены незаданными.
Плетение геометрическое, упрощённое, не запечённая тканевая фактура. Риг/UVпроверены, но финальный atlas/bake/LOD/Sourceexport/GModruntime/flex/physics НЕ приняты. Мелкие элементы требуют оценки в реальном игровом масштабе.
GitHubнеобновлён: V08локальная, предыдущий backupдоV06.
'''
(O/'README.md').write_text(readme)
with zipfile.ZipFile(O/'V08_Working_models.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in [*O.glob('*.blend'),*O.glob('*.json'),O/'README.md',O/'Rank_table_v08.md',O/'Rank_table_v08.csv']:z.write(p,p.name)
 for p in Path('/home/user/scripts').glob('*v08.py'):z.write(p,'scripts/'+p.name)
 z.write('/home/user/GROENNERLAND_MEMORY.md','GROENNERLAND_MEMORY.md')
print('V08_PACKAGE_READY',len(page),'HTML_BYTES', (O/'Preview.html').stat().st_size,flush=True)
