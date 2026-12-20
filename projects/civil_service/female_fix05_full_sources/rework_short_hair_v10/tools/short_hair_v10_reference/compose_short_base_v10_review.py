from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
import json
P=Path(__file__).resolve().parent;R=Path('/var/tmp/gr_female_fix05');D=R/'short_base_v10_final_review';W=R/'short_base_v10_wire_clean';H=R/'head_dual_review';O=R/'short_base_v10c';Q=R/'short_base_v10_delivery_review';Q.mkdir(exist_ok=True);font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';pages=[];models=[('female_hawke','Hawke'),('female_wraith','Wraith')];views=[('front','Спереди'),('side','Сбоку'),('back','Сзади'),('top','Сверху')];metrics={r['model']:r for r in json.loads((P/'SHORT_BASE_V10_CONTINUOUS_MESH.json').read_text())}
def text(c,xy,t,size=22,color='#e3e9ef'):ImageDraw.Draw(c).text(xy,t,font=ImageFont.truetype(font,size),fill=color)
def footer(c,t='Локальная рабочая правка. Не финальная приёмка FIX05; StudioMDL / GMod не проверены.'):
 text(c,(26,c.height-42),t,18,'#efc47d')
def paste_center(c,im,box):
 im=ImageOps.contain(im,(box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS);c.paste(im,(box[0]+(box[2]-box[0]-im.width)//2,box[1]+(box[3]-box[1]-im.height)//2))
# Main: new results only. The old/new normal-map shader support differs in older render helpers,
# so do not misrepresent this as a controlled comparative material benchmark.
c=Image.new('RGB',(1440,1800),'#17212c');text(c,(34,22),'Короткие волосы · V10',40);text(c,(34,78),'Новая сетка и UV, переходы текстур, детализация прядей',25)
for col,(ident,name) in enumerate(models):
 r=metrics[ident];x=col*720;text(c,(x+285,132),name,30);text(c,(x+130,175),f"{r['v10_continuous_total_triangles']:,} треугольников с подложкой".replace(',',' '),22)
 for j,(view,label) in enumerate(views):
  y=222+j*365;text(c,(x+26,y),label,21);im=Image.open(D/f'{ident}_{view}.png').convert('RGB').crop((560,140,1040,515));paste_center(c,im,(x+8,y+24,x+712,y+360))
text(c,(34,1690),'Один материал на базу. Лица, исходные причёски, ремни и кобуры сохранены.',22);footer(c);c.save(P/'HAWKE_WRAITH_SHORT_HAIR_V10_REVIEW.jpg',quality=92,subsampling=0);pages.append(c)
# Actual source triangle edges, rendered as small curves without modifier miter artifacts.
c=Image.new('RGB',(1280,1600),'#17212c');text(c,(28,22),'Сетка: V9 → новая V10',34);text(c,(28,75),'Слева прежняя плотность, справа новая однослойная сетка волос.',21)
for j,(ident,name) in enumerate(models):
 y=120+j*500;text(c,(26,y),name,26);im=Image.open(W/f'{ident}_side.png').convert('RGB').crop((0,140,1067,515));paste_center(c,im,(0,y+36,1280,y+487))
text(c,(28,1150),'Треугольники компонента: волосы + закрывающая подложка',25)
for j,(ident,name) in enumerate(models):
 r=metrics[ident];text(c,(34,1208+j*62),f"{name}: {r['v9_total_triangles']:,} → {r['v10_continuous_total_triangles']:,}   (−{r['polygon_reduction_percent']:.1f}%)".replace(',',' '),28)
text(c,(28,1370),'Только видимый слой волос: Hawke 4 126; Wraith 4 179 треугольников.',22);text(c,(28,1410),'Выбран более ровный слой без наложений, а не предельное упрощение.',21);text(c,(28,1452),'Рёбра показаны по фактическим SMD, а не нарисованы вручную.',21);footer(c);pages.append(c)
# Editable texture masters, composited over a neutral background for alpha inspection.
c=Image.new('RGB',(1280,1600),'#17212c');text(c,(28,22),'Графика текстур и единая развёртка',34);text(c,(28,76),'PNG diffuse 2048×1024, normal 1024×512. Свои материалы двух баз.',21)
for j,(ident,name) in enumerate(models):
 y=126+j*630;text(c,(28,y),name,28);im=Image.open(O/(ident+'_v10_short_base_diffuse.png')).convert('RGBA');bg=Image.new('RGBA',im.size,(73,80,87,255));bg.alpha_composite(im);paste_center(c,bg.convert('RGB'),(14,y+40,912,y+500));normal=Image.open(O/(ident+'_v10_short_base_normal.png')).convert('RGB');paste_center(c,normal,(925,y+80,1260,y+425));text(c,(950,y+442),'Normal map',20)
text(c,(28,1430),'Острова исходного атласа перенесены на единую UV-поверхность.',21);text(c,(28,1468),'Поля цвета, альфа-край и mip-уровни обработаны; добавлены тонкие волокна.',20);footer(c);pages.append(c)
for dep,depname in [('fg','FG'),('army','Army'),('party','Party')]:
 for ident,name in models:
  c=Image.new('RGB',(1280,1600),'#17212c');text(c,(28,22),f'{name} · {depname} · посадка уборов',32);text(c,(28,76),'Без убора / фуражка / кепи / берет. Короткая база V10.',21)
  for j,(view,label) in enumerate(views):
   y=136+j*344;text(c,(28,y),label,20);suffix='' if dep=='fg' else '_'+dep;im=Image.open(H/f'short_base_v10_final_{ident}_{view}{suffix}_bare.png').convert('RGB').crop((0,50,960,315)).resize((1280,353));c.paste(im,(0,y+26))
  footer(c,'Сохранена локальная посадка V9 двух владельцев; копии для внешних причёсок не менялись.');pages.append(c)
for ident,name in models:
 c=Image.new('RGB',(1280,1600),'#17212c');text(c,(28,22),f'{name} · диагностические позы',32);text(c,(28,76),'Поворот 35° и наклон 20°. Не запись из игры.',21)
 for j,(pose,view,label) in enumerate([('head_turn','front','Поворот · спереди'),('head_turn','side','Поворот · сбоку'),('head_tilt','front','Наклон · спереди'),('head_tilt','side','Наклон · сбоку')]):
  y=136+j*344;text(c,(28,y),label,20);im=Image.open(H/f'short_base_v10_final_{ident}_{view}_{pose}_bare.png').convert('RGB').crop((0,50,960,315)).resize((1280,353));c.paste(im,(0,y+26))
 footer(c,'Стык исходной головы численно проверен в 6 позах для обеих моделей.');pages.append(c)
pages[0].save(P/'HAWKE_WRAITH_SHORT_HAIR_V10_REVIEW.pdf',save_all=True,append_images=pages[1:],resolution=150.,quality=77)
for i,pg in enumerate(pages):pg.resize((640,800)).save(Q/f'page_{i+1:02}.jpg',quality=84)
print('V10_REVIEW_DELIVERABLES_READY',len(pages),'pages',flush=True)
