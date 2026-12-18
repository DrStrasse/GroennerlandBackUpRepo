from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;R=P.parent/'christoph_waltz_v03/references';font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(n):return ImageFont.truetype(font,n)
bg=(24,29,35);fg=(231,237,244);muted=(183,197,213);accent=(238,197,135)
im=Image.new('RGB',(1320,1550),bg);d=ImageDraw.Draw(im);d.text((22,16),'v07 — СВЕРКА С ПРЕДОСТАВЛЕННЫМИ ФОТО',fg,font=f(29));d.text((22,66),'Приближённая камера по неизменённому принятому лицу. Не фотограмметрия.',muted,font=f(20))
for row,(view,name,crop) in enumerate([('portrait','images (2).jpeg',(100,0,400,300)),('film','HANSLANDA_(1).jpg',(65,0,365,300))]):
 y=112+666*row;d.text((22,y),'Фото пользователя',fg,font=f(23));d.text((682,y),'v07 — реальный рендер',fg,font=f(23))
 for col,source in enumerate([Image.open(R/name).crop(crop),Image.open(P/'QA'/('matched_v07_'+view+'.png'))]):im.paste(source.convert('RGB').resize((620,620),Image.Resampling.LANCZOS),(20+660*col,y+36))
d.rectangle((0,1440,1320,1550),fill=bg);d.text((22,1455),'Сходство ещё не утверждено. Выражение лица и свет на фото/рендере различаются.',accent,font=f(20));d.text((22,1493),'Принятая лицевая маска сохранена; дорабатывались череп, посадка ушей и причёска.',muted,font=f(20))
im.save(P/'delivery/CW_HEAD_v07_REFERENCES.jpg',quality=94)
