from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');D=R/'short_base_v9g_review';H=R/'head_dual_review';O=R/'short_base_v9_delivery_review';O.mkdir(exist_ok=True)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def f(n):return ImageFont.truetype(font,n)
views=[('front','Спереди'),('side','Сбоку'),('back','Сзади'),('top','Сверху')]
pages=[]
def text(c,xy,t,size=22,fill='#e2e8f0'):ImageDraw.Draw(c).text(xy,t,font=f(size),fill=fill)
for ident,name in [('female_hawke','Hawke'),('female_wraith','Wraith')]:
 c=Image.new('RGB',(1280,1600),'#17212c');text(c,(32,22),f'{name} · новая съёмная база волос',34);text(c,(32,72),'Одна камера и освещение. Лицо и исходная причёска не изменены.',20)
 for x,txt in [(75,'Прежний отклонённый скальп'),(485,'Новая база V9'),(890,'Исходная причёска')]:text(c,(x,116),txt,18)
 for j,(view,label) in enumerate(views):
  y=156+j*344;text(c,(24,y),label,20);im=Image.open(D/f'{ident}_{view}.png').convert('RGB').crop((0,90,1280,400));c.paste(im,(0,y+29))
 text(c,(28,1552),'Рабочая правка. Не приёмка всего FIX05. StudioMDL / GMod не проверены.',20,fill='#f7cf85');pages.append(c)
for dep,depname in [('fg','FG'),('army','Army'),('party','Party')]:
 for ident,name in [('female_hawke','Hawke'),('female_wraith','Wraith')]:
  c=Image.new('RGB',(1280,1600),'#17212c');text(c,(28,22),f'{name} · {depname} · посадка уборов',32);text(c,(28,76),'База без убора / фуражка / кепи / берет. Внешняя причёска выключена.',21)
  for j,(view,label) in enumerate(views):
   y=136+j*344;text(c,(28,y),label,20);suffix='' if dep=='fg' else '_'+dep;stage='short_base_v9i' if dep=='party' else 'short_base_v9h';im=Image.open(H/f'{stage}_{ident}_{view}{suffix}_bare.png').convert('RGB').crop((0,50,960,315)).resize((1280,353));c.paste(im,(0,y+26))
  text(c,(28,1550),'Только Hawke/Wraith: местная посадка базовых уборов, без общего подъёма.',19,fill='#f7cf85');pages.append(c)
for ident,name in [('female_hawke','Hawke'),('female_wraith','Wraith')]:
 c=Image.new('RGB',(1280,1600),'#17212c');text(c,(28,22),f'{name} · поворот и наклон головы',32);text(c,(28,76),'Диагностические позы исходного скелета, не запись из игры.',21)
 for j,(pose,view,label) in enumerate([('head_turn','front','Поворот 35° · спереди'),('head_turn','side','Поворот 35° · сбоку'),('head_tilt','front','Наклон 20° · спереди'),('head_tilt','side','Наклон 20° · сбоку')]):
  y=136+j*344;text(c,(28,y),label,20);im=Image.open(H/f'short_base_v9h_{ident}_{view}_{pose}_bare.png').convert('RGB').crop((0,50,960,315)).resize((1280,353));c.paste(im,(0,y+26))
 text(c,(28,1550),'Шов дополнительно проверен численно в 6 позах для обеих моделей.',20,fill='#f7cf85');pages.append(c)
# Main user-facing summary, actual model renders only, no generated imagery.
c=Image.new('RGB',(1440,1560),'#17212c');text(c,(36,23),'HAWKE / WRAITH · новая тонкая база волос',36);text(c,(36,78),'Слева — отклонённый скальп. Справа — новая база. Исходные лица сохранены.',23)
for col,(ident,name) in enumerate([('female_hawke','Hawke'),('female_wraith','Wraith')]):
 text(c,(col*720+285,136),name,30)
 for j,(view,label) in enumerate(views):
  y=194+j*326;text(c,(col*720+22,y),label,20);im=Image.open(D/f'{ident}_{view}.png').convert('RGB').crop((10,100,850,395)).resize((720,253));c.paste(im,(col*720,y+30))
text(c,(32,1512),'V9 — локальная рабочая правка, не финальная приёмка FIX05 и не проверка в игре.',21,fill='#f7cf85')
c.save(P/'HAWKE_WRAITH_SHORT_BASE_V9_REVIEW.jpg',quality=91,subsampling=0)
# PDF remains text-as-rendered review, preserving exact visual comparisons.
pages[0].save(P/'HAWKE_WRAITH_SHORT_BASE_V9_REVIEW.pdf',save_all=True,append_images=pages[1:],resolution=150.,quality=77)
for i,pg in enumerate(pages):pg.resize((640,800)).save(O/f'page_{i+1:02}.jpg',quality=86)
print('SHORT_BASE_REVIEW_READY',len(pages),'PDF pages',flush=True)
