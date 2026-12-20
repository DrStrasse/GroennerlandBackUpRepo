from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import json
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');D=R/'wraith_v11d_final_review';B=R/'wraith_v11d_beauty';Q=R/'wraith_v11_delivery_review';Q.mkdir(exist_ok=True);F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';pages=[]
def text(c,xy,t,size=23,color='#e4eaf0'):ImageDraw.Draw(c).text(xy,t,font=ImageFont.truetype(F,size),fill=color)
def fit(c,im,box):
 im=ImageOps.contain(im,(box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS);c.paste(im,(box[0]+(box[2]-box[0]-im.width)//2,box[1]+(box[3]-box[1]-im.height)//2))
def footer(c):text(c,(26,c.height-40),'Локальная V11. Не приёмка и не игровой тест. Исходное лицо не редактировалось.',18,'#efc47d')
# Main: actual model render in its own original uniform/collar, no AI face repaint.
c=Image.new('RGB',(1600,1370),'#17212c');text(c,(38,24),'Wraith · новая короткая база V11',40);text(c,(38,84),'Без пробора и тяжёлого зачёса · короткие пряди вперёд',26)
fit(c,Image.open(B/'threequarter.png').convert('RGB'),(30,152,1010,1132));fit(c,Image.open(B/'front.png').convert('RGB'),(1040,154,1570,684));text(c,(1052,720),'Изменена только Wraith:',25)
for j,t in enumerate(['Компактная макушка','Отдельные тонкие пряди','Без острого выступа сзади','Hawke — без изменений']):text(c,(1052,778+j*48),t,23)
text(c,(38,1174),'Голова, лицо, основные причёски, уборы, ремни и кобуры сохранены.',25);text(c,(38,1230),'Глаза: в Blender показана родная синяя радужка вместо прежних белых глаз.',21);text(c,(38,1265),'Это исправление только предпросмотра материала; файлы глаз и лица не менялись.',20);footer(c);c.save(P/'WRAITH_SHORT_CROP_V11_REVIEW.jpg',quality=92,subsampling=0);pages.append(c)
for group,title in [([('front','Спереди'),('side','Сбоку')],'Лоб и виски'),([('back','Сзади'),('top','Сверху')],'Затылок и макушка')]:
 c=Image.new('RGB',(1280,1600),'#17212c');text(c,(28,22),f'Wraith · {title}',34);text(c,(50,85),'V10 — отклонённый вариант',23);text(c,(715,85),'V11 — короткие пряди',23)
 for j,(view,label) in enumerate(group):
  y=140+j*650;text(c,(28,y),label,24);im=Image.open(D/(view+'.png')).convert('RGB').crop((0,115,1600,800));fit(c,im,(0,y+40,1280,y+635))
 text(c,(28,1460),'Одна исходная голова и одно освещение для обеих версий.',22);text(c,(28,1500),'Исходная геометрия/текстура шеи Wraith сохранена без ретуши.',20);footer(c);pages.append(c)
c=Image.new('RGB',(1280,1600),'#17212c');text(c,(28,22),'Wraith V11 · базовые головные уборы',33);text(c,(28,80),'Проверка посадки FG. Сами меши уборов не редактировались.',21)
for col,(hat,label) in enumerate([(1,'Фуражка'),(2,'Кепи'),(3,'Берет')]):
 text(c,(col*426+60,140),label,26)
 for row,view in enumerate(['front','side']):fit(c,Image.open(R/f'wraith_v11d_hat_{hat}/{view}.png').convert('RGB'),(col*426+4,190+row*590,col*426+422,780+row*590))
text(c,(28,1430),'Копии уборов под внешние причёски, состояние Hair0–6 и Hawke не менялись.',20);text(c,(28,1470),'Эта проверка не закрывает прежние общие проблемы головных уборов FIX05.',20);footer(c);pages.append(c)
c=Image.new('RGB',(1280,1600),'#17212c');text(c,(28,22),'Wraith V11 · позы и сохранность исходников',32)
for col,(pose,label) in enumerate([('head_turn','Поворот 35°'),('head_tilt','Наклон 20°')]):
 text(c,(col*640+160,100),label,25);fit(c,Image.open(R/f'wraith_v11d_{pose}/front.png').convert('RGB'),(col*640+8,150,col*640+632,810))
r=json.loads((P/'WRAITH_V11_MESH_BUILD.json').read_text());qa=json.loads((P/'WRAITH_V11_SOURCE_AUDIT.json').read_text());lines=[f"Новый компонент: {r['total_triangles']:,} треугольников, один материал.".replace(',',' '),f"Из них {r['short_strand_triangles']:,} — геометрия {r['short_strand_bundles']:,} пучков коротких прядей.".replace(',',' '),'Геометрии больше, чем у V10: здесь приоритет — видимые пряди и форма.','Шов головы:129 выборок,6 скелетных поз, максимум ошибки <0.000000071 SU.','Вырожденные/дублированные треугольники:0; веса сохранены.','Все файлы Hawke, исходного лица/глаз Wraith,66 ремней и кобур — без изменений.','Общие rank-motion ошибки, native flex и StudioMDL/GMod не закрыты.','Структура66QC проверена;48 слотов материалов, лимит компилятора не подтверждён.']
for j,line in enumerate(lines):text(c,(28,900+j*65),line,20)
text(c,(28,1410),'Картинки — рендер изменённого меша, не перерисованный скриншот.',21);text(c,(28,1450),'Материал новых волос использует отдельную сгенерированную фактуру.',20);text(c,(28,1485),'Родная радужка отображена упрощённо по исходному EyeRefract-материалу.',19);footer(c);pages.append(c)
pages[0].save(P/'WRAITH_SHORT_CROP_V11_REVIEW.pdf',save_all=True,append_images=pages[1:],resolution=150.,quality=73)
for i,pg in enumerate(pages):pg.resize((640,800)).save(Q/f'page_{i+1:02}.jpg',quality=85)
print('WRAITH_V11_REVIEW_READY',len(pages),'pages',flush=True)
