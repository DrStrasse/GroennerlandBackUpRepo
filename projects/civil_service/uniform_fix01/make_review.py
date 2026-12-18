from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n):return ImageFont.truetype(F,n)
bg=(24,29,35);fg=(234,238,243);muted=(187,201,216);gold=(239,198,135)
canvas=Image.new('RGB',(1400,3080),bg);d=ImageDraw.Draw(canvas)
d.text((24,20),'КОМПЛЕКТ МОДЕЛЕЙ — ПЕРВЫЕ ИСПРАВЛЕНИЯ',font=font(30),fill=fg)
d.text((24,66),'Промежуточный контроль. Реальные рендеры геометрии, не иллюстрация.',font=font(23),fill=muted)
rows=[('female_01_glasses_front.png','female_01 — овальные очки: со лба на уровень глаз'),('female_rochelle_glasses_threequarter.png','Rochelle — переносица и боковая посадка очков'),('female_rochelle_party.png','Партийный китель — нижняя пуговица, цвет и выбор второй повязки')]
for idx,(name,label) in enumerate(rows):
 y=115+idx*950;d.text((24,y),label,font=font(23),fill=gold);d.text((24,y+36),'ДО — опубликованный комплект',font=font(22),fill=fg);d.text((724,y+36),'ПОСЛЕ — отдельный кандидат',font=font(22),fill=fg);im=Image.open(P/'QA'/name).convert('RGB');canvas.paste(im,(0,y+72))
# Footer overlays a small area below the last actual image, without retouching any model pixels.
d.rectangle((0,2985,1400,3080),fill=bg)
d.text((24,2994),'Посадка повязок, наши погоны и женский армейский комплект ещё НЕ готовы.',font=font(23),fill=gold)
d.text((24,3030),'Шейдеры Source приближены в Blender; белые глаза — ограничение этого превью.',font=font(21),fill=muted)
canvas.save(P/'FIX01_PROGRESS_REVIEW.jpg',quality=94)
