from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;old=P.parent/'christoph_waltz_v05';font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(n):return ImageFont.truetype(font,n)
bg=(24,29,35);fg=(231,237,244);muted=(181,195,211);accent=(237,196,132)
canvas=Image.new('RGB',(1480,1900),bg);d=ImageDraw.Draw(canvas)
d.text((24,16),'ВАЛЬЦ / ЛАНДА — РАБОЧАЯ РЕВИЗИЯ v06',fg,font=f(30))
d.text((24,60),'Одинаковая камера в каждой паре. Реальные Blender/Cycles-рендеры.',muted,font=f(21))
for row,(name,label) in enumerate([('bald_clay_profile','ЧЕРЕП БЕЗ ВОЛОС: локальная доводка затылка и свода'),('textured_threequarter','ВОЛОСЫ: новый зачёс, объёмные пряди, мелкие волокна')]):
 y=102+860*row;d.text((24,y),label,accent,font=f(23))
 for col,base in enumerate([old,P]):
  d.text((24+740*col,y+35),'v05 — предыдущая база' if col==0 else 'v06 — текущий WIP',fg,font=f(23))
  im=Image.open(base/'QA'/(name+'.png')).convert('RGB').resize((684,774),Image.Resampling.LANCZOS);canvas.paste(im,(28+740*col,y+70))
d.rectangle((0,1837,1480,1900),fill=bg);d.text((24,1851),'Лицо сохранено. Сходство, уши и причёска ещё не объявляются завершёнными.',accent,font=f(24))
canvas.save(P/'delivery/CW_HEAD_v06_COMPARISON.jpg',quality=94)
canvas=Image.new('RGB',(1920,865),bg);d=ImageDraw.Draw(canvas);d.text((22,15),'v06 — ОБЪЁМ И НАПРАВЛЕНИЕ ВОЛОС',fg,font=f(29))
for i,(name,label) in enumerate([('textured_front','Спереди'),('textured_profile','Профиль'),('textured_rear','Сзади / 3/4')]):
 d.text((22+640*i,65),label,muted,font=f(23));im=Image.open(P/'QA'/(name+'.png')).convert('RGB').resize((620,702),Image.Resampling.LANCZOS);canvas.paste(im,(10+640*i,105))
d.text((22,827),'Приближённая стилизованная причёска. Не финальный groom и не игровой экспорт.',accent,font=f(23))
canvas.save(P/'delivery/CW_HEAD_v06_HAIR_VIEWS.jpg',quality=94)
