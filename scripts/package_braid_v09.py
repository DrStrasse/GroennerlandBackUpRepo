from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import base64,io,json,zipfile,html
O=Path('/home/user/design/v09');old=Path('/home/user/design/v08');F='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
# Label the real eight-board Blender catalog without altering the rendered geometry.
im=Image.open(O/'ranks09_16.png').convert('RGB');d=ImageDraw.Draw(im);W,H=im.size
for i in range(9,17):
 col=(i-9)%4;row=(i-9)//4;x=W/2+(col*2.25-3.375)*W/11.7;y=H/2-((-row*5.65)+5.25)*W/11.7-40
 d.text((x,y),f'№{i:02d}',font=ImageFont.truetype(F,36),fill='#f5edd4',anchor='mm')
im.save(O/'ranks09_16_labeled.jpg',quality=94,subsampling=0)
def fig(path,title,note=''):
 im=Image.open(path).convert('RGB');buf=io.BytesIO();im.save(buf,format='JPEG',quality=92,subsampling=0,optimize=True)
 return '<figure><figcaption><b>'+html.escape(title)+'</b><br><small>'+html.escape(note)+'</small></figcaption><img src="data:image/jpeg;base64,'+base64.b64encode(buf.getvalue()).decode()+'"></figure>'
page='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>V09 — плотное плетение погон</title><style>body{margin:0;background:#121b18;color:#e9ece5;font:17px/1.6 system-ui,sans-serif}main{max-width:1450px;margin:auto;padding:32px 20px}h1{font-size:clamp(34px,5vw,60px);line-height:1.12}h2{margin-top:50px}p{max-width:1000px}.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,460px),1fr));gap:20px}figure{margin:20px 0;background:#213029;border:1px solid #405044}figcaption{padding:16px 20px}small{color:#c5ccbc}img{width:100%;display:block}.note{border-left:4px solid #c4a35c;padding:14px 22px;background:#253027}code{color:#e0c689}</style><main><small>ГРЁННЕРЛАНД / ИСПРАВЛЕНИЕ V09</small><h1>Не тонкая проволока.<br>Плотная объёмная коса.</h1><p>Замечание к V08 принято: две тонкие петли не воспроизводили широкое многожильное плетение референса. Геометрия плетения №9–16 переделана, а не просто увеличена в диаметре.</p><div class="note">Это самостоятельная новая копия. В V08 ничего не перезаписано. Цвета и система знаков сохранены. Эмблема №16 по-прежнему приближённая: точный исходник авторского знака ранее отсутствовал.</div><h2>01 / На том же плече: до и после</h2><div class="grid">'''
page+=fig(old/'human_parade_shoulder_16.png','V08 — отвергнутый вариант','Тонкий одиночный шнур; большие пустоты на поле.')
page+=fig(O/'human_parade_shoulder_16.png','V09 — новое плетение','Три переплетающихся широких жгута, по семь геометрических шнуров в каждом.')
page+='</div><h2>02 / Крупные виды</h2><div class="grid">'+fig(O/'gold16_detail.png','Золотое плетение, №16','Попеременное прохождение жгутов сверху и снизу. Концы убраны в подложку.')+fig(O/'silver09_detail.png','Серебристое плетение, №9','Система знаков не заменена историческими шаблонами.')+'</div>'
page+='<p>Каждый жгут состоит из семи настоящих объёмных шнуров. Расчётный габарит косы — около 82% ширины погона. Это ширина внешнего контура, не процент заполнения площади. Звёзды, ромбы и эмблема приподняты целиком на новых креплениях, чтобы не утонуть в более плотной косе.</p>'
page+='<h2>03 / Все изменённые номера</h2>'+fig(O/'ranks09_16_labeled.jpg','№9–12 — серебристые; №13–16 — золотые','№0–8 без изменений. Плетение начинается с №9, как было задано.')
page+='<h2>04 / Посадка на офисной и парадной форме</h2><div class="grid">'
for role,label in [('human_office','Офисная'),('human_parade','Парадная')]:
 for shot,desc in [('shoulders_09','оба плеча, №9'),('upper_09','общий вид, №9')]:page+=fig(O/(role+'_'+shot+'.png'),label+' — '+desc)
page+='</div><h2>05 / Рабочие модели</h2><p><code>human_office.blend</code>, <code>human_parade.blend</code> и <code>Rank_library_v09.blend</code>. В человеческих сценах встроен <code>V09_SWITCH_RANK.py</code>: FAMILY=ARMY/FG/ORPO/SEC, RANK=0..16. Оба плеча переключаются вместе. Все варианты сохранены; изменена только коса №9–16 и высота её знаков. Фуражки, ремень, наградные планки, остальная одежда и исходный скелет не переделаны.</p><div class="note">Геометрия плотнее и пока предназначена для рабочего мастер-файла. Финальная оптимизация, bake/LOD и проверка Source/GMod ещё не выполнены. Проверка весов и жёсткости в Blender не заменяет проверку коллизий в игре. V09 сохранена локально; подтверждённая GitHub-копия пока заканчивается V08.</div></main></html>'
(O/'Preview.html').write_text(page)
readme='''# V09 — исправление слишком тонкого плетения

Новая отдельная версия на основе V08. Исправлены только плетёные погоны9–16: три широких переплетённых жгута по семь настоящих шнуров. Концы скрыты в подложке. Не просто утолщённый контур старой восьмёрки. Цвета и знаки сохранены, жёсткие звёзды/ромбы/эмблема подняты целиком на.11единицы, чтобы не прорезать новую косу.
№0–8, фуражки, ремень, планки, форма и исходный риг сохранены. №16эмблема всёещё приближённая реконструкция; точность исходному авторскому файлу не заявляется.

## Использование
human_office.blend / human_parade.blend — встроенный V09_SWITCH_RANK.py, FAMILY=ARMY/FG/ORPO/SEC, RANK=0..16. Запустить в BlenderTextEditor; оба плеча переключатся вместе.
Rank_library_v09.blend — все68вариантов; переключатель каталога в TextEditor. Цвет SEC общий для Комитета и Гестапо. Изменённые9–16геометрически одинаковы между ведомствами и используют общие meshданные для экономии памяти.
Preview.html — автономная статическая галерея с реальными Blenderрендерами; PNGрядом — полноразмерные исходники; ranks09_16_labeled.jpg — подписанный каталог.

## Ограничения
Более подробный мастер-меш, НЕфинальный игровойLOD. Bake/атлас/оптимизация/Sourcecompile/GModruntime/коллизии не приняты. Синтетические повороты проверяют только жёсткость крепления.
GitHubпока содержит V08; V09наGitHubневыгружена. ВременныйSSHключ прошлойсессии отсутствует.
СкриптыV09используют исходныеV08blendфайлы из проекта. Самодостаточные готовыеV09blendмодели вложены.
'''
(O/'README.md').write_text(readme)
with zipfile.ZipFile(O/'V09_Working_models.zip','w',zipfile.ZIP_DEFLATED,compresslevel=3) as z:
 for p in [*O.glob('*.blend'),*O.glob('*.json'),O/'README.md']:z.write(p,p.name)
 for p in Path('/home/user/scripts').glob('*v09.py'):z.write(p,'scripts/'+p.name)
 z.write('/home/user/GROENNERLAND_MEMORY.md','GROENNERLAND_MEMORY.md')
print('V09_PACKAGE_READY',len(page),flush=True)
