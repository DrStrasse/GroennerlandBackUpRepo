from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
import base64,io,zipfile,shutil,html
O=Path('/home/user/design/v04');R=O/'renders'
items=[('chest_front','Грудь · вид спереди'),('chest_low','Крепления · вид снизу'),('belt_side','Пояс и носитель · сбоку'),('helmet_side','Шлем и модуль'),('knees','Наколенники и ремни'),('back','Вид со спины')]
fonts=Path('/usr/share/fonts/truetype/dejavu');font=ImageFont.truetype(str(fonts/'DejaVuSans.ttf'),25);small=ImageFont.truetype(str(fonts/'DejaVuSans.ttf'),17);title=ImageFont.truetype(str(fonts/'DejaVuSans.ttf'),34)
w,h=1800,2070;sheet=Image.new('RGB',(w,h),(15,24,29));d=ImageDraw.Draw(sheet);d.text((35,22),'GROENNERLAND / V04',font=title,fill=(212,230,218));d.text((35,69),'Реальная геометрия Blender · рабочие проверочные ракурсы',font=small,fill=(153,181,163))
static=[]
for i,(name,label) in enumerate(items):
 source=O/(name+'.png');im=Image.open(source).convert('RGB');im.verify() if False else None
 shutil.copy2(source,R/(name+'.png'))
 x=30+(i%3)*590;y=120+(i//3)*965
 # Each view is contained in its own region: no cropping of geometry.
 thumb=ImageOps.contain(im,(565,870),Image.Resampling.LANCZOS);sheet.paste(thumb,(x+(565-thumb.width)//2,y+(870-thumb.height)//2));d.text((x+7,y+884),label,font=font,fill=(207,226,211));d.text((x+7,y+923),name+'.png',font=small,fill=(125,156,141))
 b=io.BytesIO();im.save(b,'JPEG',quality=94);uri='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode();static.append(f'<section id="{name}"><h2>{html.escape(label)}</h2><img src="{uri}" alt="{html.escape(label)}" loading="eager"><p>Исходник: {name}.png · {im.width} × {im.height}</p></section>')
sheet.save(O/'Renders_V04.jpg',quality=95,subsampling=0)
page='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Рендеры V04</title><style>*{box-sizing:border-box}body{margin:0;background:#10191f;color:#dce9df;font:15px system-ui,sans-serif}main{max-width:1150px;margin:auto;padding:24px}h1{font-size:28px;font-weight:550}p{color:#9cb7a5;line-height:1.7;font-size:12px}nav{display:flex;gap:8px;flex-wrap:wrap;margin:22px 0}nav a{color:#c3dfca;background:#223b31;border:1px solid #456253;border-radius:5px;padding:9px 12px;text-decoration:none;font-size:12px}section{margin:25px 0 35px;padding:16px;background:#152329;border:1px solid #30474b;border-radius:9px}h2{font-size:18px;font-weight:550;margin:0 0 15px}img{display:block;width:100%;height:auto;max-height:none;background:#111a20}footer{font-size:12px;line-height:1.8;color:#93ad9a}</style><main><h1>Грённерланд · рендеры V04</h1><p>Статическая галерея. Все изображения встроены непосредственно в HTML: JavaScript, внешние файлы и доступ к сети для просмотра не нужны.</p><nav>'''+''.join(f'<a href="#{name}">{html.escape(label)}</a>' for name,label in items)+'</nav>'+''.join(static)+'''<footer>Рабочий проход посадки. Глубокий сгиб колена и деформация исходной одежды ещё требуют доводки. Готовность к GMod не подтверждена.</footer></main></html>'''
(O/'Renders_static.html').write_text(page)
with zipfile.ZipFile(O/'Renders_V04_PNG.zip','w',zipfile.ZIP_DEFLATED) as z:
 for name,label in items:z.write(R/(name+'.png'),name+'.png')
 z.write(O/'Renders_V04.jpg','Renders_V04.jpg')
print('STATIC_RENDERS_READY',len(items))
