from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;refs=P.parent/'christoph_waltz_v03/references'
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(n):return ImageFont.truetype(font,n)
canvas=Image.new('RGB',(1800,1480),(24,29,35));d=ImageDraw.Draw(canvas)
d.text((26,18),'ВАЛЬЦ / ЛАНДА — ПРОВЕРОЧНАЯ ФОРМА v05',(236,240,246),font=f(31))
d.text((26,65),'Реальные рендеры Blender. Камера v04/v05 одинаковая; совмещение с фото приблизительное.',(188,200,215),font=f(21))
for j,t in enumerate(['ПРЕДОСТАВЛЕННОЕ ФОТО','v04 — ЧЕРЕП ОТКЛОНЁН','v05 — НОВЫЙ КАНДИДАТ']):d.text((26+600*j,113),t,(239,204,144) if j==2 else (218,225,234),font=f(22))
for row,(view,name,crop) in enumerate([('portrait','images (2).jpeg',(100,0,400,300)),('film','HANSLANDA_(1).jpg',(65,0,365,300))]):
 ims=[Image.open(refs/name).crop(crop),Image.open(P/'QA'/('matched_v04_'+view+'.png')),Image.open(P/'QA'/('matched_v05_'+view+'.png'))]
 for col,im in enumerate(ims):canvas.paste(im.convert('RGB').resize((568,568),Image.Resampling.LANCZOS),(16+600*col,155+594*row))
d.text((26,1338),'Принятая лицевая маска сохранена. Изменены свод, теменная ширина и задний объём.',(216,225,235),font=f(22))
d.text((26,1379),'НЕ ФИНАЛ: причёска всё ещё слишком схематична; профиль затылка и уши требуют доводки.',(244,187,126),font=f(22))
d.text((26,1419),'Контур волос не является измерением скрытой кости. Портретная точность пользователем не утверждена.',(188,200,215),font=f(20))
canvas.save(P/'delivery/CW_HEAD_v05_COMPARISON.jpg',quality=94)
canvas=Image.new('RGB',(1520,950),(24,29,35));d=ImageDraw.Draw(canvas)
d.text((24,17),'v05 — ГОЛЫЙ ПРОФИЛЬ И ТЕКСТУРИРОВАННЫЙ ВИД',(236,240,246),font=f(28))
for i,name in enumerate(['bald_clay_profile','textured_threequarter']):
 im=Image.open(P/'QA'/(name+'.png')).convert('RGB');im.thumbnail((740,812),Image.Resampling.LANCZOS);canvas.paste(im,(i*760+(760-im.width)//2,70))
d.text((24,899),'Рабочая скульптура, не финальное сходство и не готовая модель GMod.',(244,187,126),font=f(24))
canvas.save(P/'delivery/CW_HEAD_v05_PROFILE.jpg',quality=94)
