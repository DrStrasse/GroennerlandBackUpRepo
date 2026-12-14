from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import base64,json,zipfile,html
O=Path('/home/user/design/v05')
roles=[('human_office','ЧЕЛОВЕК / ОФИСНЫЙ'),('human_parade','ЧЕЛОВЕК / ПАРАДНЫЙ'),('cyborg_parade','КИБОРГ / ПАРАДНЫЙ')]
fontpath='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
font=ImageFont.truetype(fontpath,20);small=ImageFont.truetype(fontpath,15)
canvas=Image.new('RGB',(1620,900),'#111b1d');d=ImageDraw.Draw(canvas)
d.text((30,20),'GROENNERLAND — V05 / SERVICE & PARADE',font=font,fill='#d8e3dd')
for k,(role,title) in enumerate(roles):
 im=Image.open(O/(role+'_front.png')).convert('RGB');im.thumbnail((520,770));x=k*540+(540-im.width)//2;canvas.paste(im,(x,90));d.text((k*540+22,62),title,font=font,fill='#b9cbc1')
d.text((30,868),'Рабочие модели • исходный крой и скелеты сохранены • GMod ещё не проверен',font=small,fill='#98aaa2')
canvas.save(O/'Renders_V05.jpg',quality=92)
blocks=[]
for role,title in roles:
 imgs=''.join('<figure><img src="data:image/png;base64,'+base64.b64encode((O/(role+'_'+s+'.png')).read_bytes()).decode()+'"><figcaption>'+label+'</figcaption></figure>' for s,label in [('front','Общий вид'),('detail','Детали и головной убор'),('back','Вид сзади')])
 blocks.append('<section><h2>'+title+'</h2><div>'+imgs+'</div></section>')
(O/'Preview.html').write_text('<!doctype html><meta charset="utf-8"><title>Грённерланд — V05</title><style>body{margin:0;background:#111b1d;color:#d8e3dd;font:16px system-ui;padding:28px}h1{font-size:28px}h2{font-size:21px;margin-top:40px}p{max-width:1000px;line-height:1.6;color:#aabbaf}section div{display:flex;flex-wrap:wrap;gap:16px}figure{margin:0;flex:1;min-width:260px;max-width:600px}img{width:100%;display:block}figcaption{padding:10px;background:#202e2d}</style><h1>Грённерланд / V05</h1><p>Офисный и парадный человек на авторской офицерской основе. Отдельное парадное исследование киборга на базе CWTC — без утверждения его ведомственной принадлежности. Настоящие Blender-рендеры, встроенные PNG, без JavaScript и внешних ресурсов.</p><p>Рабочая стадия: исходные риги сохранены, новые детали взвешены. Проверка движений, финальная развёртка/запекание и сборка Source/GMod впереди. Геометрические значки — предложение, не утверждённые ранги или канон.</p>'+''.join(blocks),encoding='utf8')
with zipfile.ZipFile(O/'Renders_V05_PNG.zip','w',zipfile.ZIP_DEFLATED) as z:
 for role,_ in roles:
  for s in ['front','detail','back']:z.write(O/(role+'_'+s+'.png'),arcname=role+'_'+s+'.png')
print('V05_PACKAGE_READY')
