from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json
P=Path(__file__).resolve().parent;D=P/'QA';F='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
def font(n):return ImageFont.truetype(F,n)
bg=(24,29,35);fg=(234,238,243);muted=(187,201,216);gold=(239,198,135)
canvas=Image.new('RGB',(1400,3040),bg);d=ImageDraw.Draw(canvas);d.text((24,20),'FIX02 — НАШИ ПОГОНЫ, ЖЕНСКИЙ ARMY И ПОВЯЗКИ',font=font(29),fill=fg);d.text((24,65),'Реальные Blender-рендеры исходников. Не нативная игровая приёмка.',font=font(23),fill=muted)
rows=[('female_07_project_epaulettes_rest.png','Погоны: исходные sci-fi → геометрия и объёмные знаки проекта','FIX01: исходные погоны','FIX02: наши погоны'),('female_rochelle_army_service_front.png','Отдельный женский Army: военная палитра и армейские погоны','Ранее: женский FG','Новый армейский модуль'),('female_rochelle_fg_continuous_band_raised.png','Повязка на сгибе: поверхность и веса по реальному рукаву','FIX01: прежняя посадка','FIX02: новая доработка WIP')]
for idx,(name,title,left,right) in enumerate(rows):
 y=112+idx*950;d.text((24,y),title,font=font(22),fill=gold);d.text((24,y+36),left,font=font(22),fill=fg);d.text((724,y+36),right,font=font(22),fill=fg);canvas.paste(Image.open(D/name).convert('RGB'),(0,y+72))
d.text((24,2965),'Проверка сильных сгибов и игровых анимаций ещё нужна. Остальные детали не перекраивались.',font=font(20),fill=gold);d.text((24,3001),'Белые глаза — ограничение предпросмотра Source-шейдеров; сами головы не менялись.',font=font(20),fill=muted);canvas.save(P/'FIX02_REVIEW.jpg',quality=94)
models=sorted({m['model'] for m in json.loads(Path('/var/tmp/gr_uniform_fix02/kit/MODELS.json').read_text()) if m['model'].startswith('female')})
for dep in ['FG','PARTY']:
 path=D/f'ALL_WOMEN_{dep}_RAISED_RAW.png'
 if not path.exists():continue
 raw=Image.open(path).convert('RGB').resize((3200,2400),Image.Resampling.LANCZOS);out=Image.new('RGB',(3200,2630),bg);out.paste(raw,(0,120));dr=ImageDraw.Draw(out);dr.text((28,20),f'{dep} — 11 ЖЕНЩИН, КОНТРОЛЬ ФРАГМЕНТОВ РУКАВА НА СГИБЕ',font=font(41),fill=fg);dr.text((28,77),'Только диагностическая поза линейного скиннинга. Не подтверждение всех анимаций Source/GMod.',font=font(28),fill=muted)
 for i,ident in enumerate(models):
  cx=1600+(i%4-1.5)*20*3200/86;cy=1200-(1-i//4)*22*3200/86+120;dr.text((int(cx-310),int(cy-9.4*3200/86)),ident,font=font(30),fill=gold)
 dr.text((28,2540),'Изображения/палитра символики сохранены. При сильном сгибе рисунок деформируется вместе с тканью.',font=font(29),fill=gold);dr.text((28,2584),'Китель показан фрагментом только для проверки; его исходные меши в этом ракурсе не редактировались.',font=font(28),fill=muted);out.save(D/f'ALL_WOMEN_{dep}_RAISED.jpg',quality=94)
