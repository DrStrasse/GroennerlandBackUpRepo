from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(n):return ImageFont.truetype(font,n)
bg=(24,29,35);fg=(231,237,244);muted=(183,197,213);accent=(238,197,135)
im=Image.new('RGB',(1480,1900),bg);d=ImageDraw.Draw(im);d.text((22,16),'v08 — ИСПРАВЛЕНИЕ ПРОПОРЦИЙ ШЕИ',fg,font=f(31));d.text((22,61),'В каждой паре одинаковая камера. Голова и причёска сохранены.',muted,font=f(22))
for row,(name,label) in enumerate([('neck_clay_front','Спереди: ширина шеи и расширение к основанию'),('neck_textured_threequarter','Три четверти: соотношение головы и шеи')]):
 y=102+860*row;d.text((22,y),label,accent,font=f(23))
 for col,prefix in enumerate(['v07_','']):
  d.text((22+740*col,y+35),'v07 — было' if col==0 else 'v08 — стало',fg,font=f(23));source=Image.open(P/'QA'/(prefix+name+'.png')).convert('RGB').resize((684,774),Image.Resampling.LANCZOS);im.paste(source,(28+740*col,y+70))
d.rectangle((0,1837,1480,1900),fill=bg);d.text((22,1851),'Лицо не расширялось. Нижний срез — заготовка под тело; воротник ещё не примерялся.',accent,font=f(21));im.save(P/'delivery/CW_HEAD_v08_NECK_COMPARISON.jpg',quality=94)
im=Image.new('RGB',(1480,1010),bg);d=ImageDraw.Draw(im);d.text((22,16),'v08 — ТОЛЩИНА ШЕИ И ПЕРЕХОД ПОД ЧЕЛЮСТЬЮ',fg,font=f(29))
for col,prefix in enumerate(['v07_','']):
 d.text((22+740*col,66),'v07 — было' if col==0 else 'v08 — стало',fg,font=f(23));source=Image.open(P/'QA'/(prefix+'neck_clay_profile.png')).convert('RGB').resize((684,774),Image.Resampling.LANCZOS);im.paste(source,(28+740*col,110))
d.text((22,928),'Длина шеи сохранена; изменены ширина, глубина и нижнее расширение.',accent,font=f(23));d.text((22,966),'Реальные Blender-рендеры. Не нативная примерка на персонажа или воротник.',muted,font=f(21));im.save(P/'delivery/CW_HEAD_v08_NECK_PROFILE.jpg',quality=94)
