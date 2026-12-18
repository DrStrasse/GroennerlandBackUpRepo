from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent;font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(n):return ImageFont.truetype(font,n)
bg=(24,29,35);fg=(231,237,244);muted=(183,197,213);accent=(238,197,135)
im=Image.new('RGB',(1480,1900),bg);d=ImageDraw.Draw(im);d.text((22,16),'v09 — СКУЛЫ, ПОСАДКА УШЕЙ И ФОРМА ЗАЧЁСА',fg,font=f(28));d.text((22,61),'Одинаковая камера в каждой паре. Реальные Blender/Cycles-рендеры.',muted,font=f(21))
for row,(name,label) in enumerate([('side_transition','Без текстуры: скуловая область и переход к уху'),('textured_threequarter','Общий вид: уши ниже/назад, уточнён силуэт волос')]):
 y=102+860*row;d.text((22,y),label,accent,font=f(23))
 for col,prefix in enumerate(['v08_','']):
  d.text((22+740*col,y+35),'v08 — предыдущая версия' if col==0 else 'v09 — текущий WIP',fg,font=f(22));source=Image.open(P/'QA'/(prefix+name+'.png')).convert('RGB').resize((684,774),Image.Resampling.LANCZOS);im.paste(source,(28+740*col,y+70))
d.rectangle((0,1837,1480,1900),fill=bg);d.text((22,1851),'Шея v08 сохранена. Это не скан; точность и внутренний рельеф уха ещё не завершены.',accent,font=f(21));im.save(P/'delivery/CW_HEAD_v09_COMPARISON.jpg',quality=94)
im=Image.new('RGB',(1480,1010),bg);d=ImageDraw.Draw(im);d.text((22,16),'v09 — ПРОФИЛЬ: ВЫСОТА И НАКЛОН УШНОЙ РАКОВИНЫ',fg,font=f(27))
for col,prefix in enumerate(['v08_','']):
 d.text((22+740*col,66),'v08 — было' if col==0 else 'v09 — стало',fg,font=f(23));source=Image.open(P/'QA'/(prefix+'bald_clay_profile.png')).convert('RGB').resize((684,774),Image.Resampling.LANCZOS);im.paste(source,(28+740*col,110))
d.text((22,928),'Перемещены раковина и её прикрепление. Прежняя неудачная проекция хряща не применялась.',accent,font=f(20));d.text((22,966),'Центральные черты лица сохранены; в наружной щеке геометрия изменена по новому запросу.',muted,font=f(20));im.save(P/'delivery/CW_HEAD_v09_PROFILE.jpg',quality=94)
