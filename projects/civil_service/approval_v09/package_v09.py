from pathlib import Path
from PIL import Image
import json,hashlib,zipfile,base64
R=Path(__file__).resolve().parent
q=json.loads((R/'CHANGE_QA.json').read_text());assert q['status']=='PASS_ORIGINAL_NON_VISOR_PARTS_PRESERVED' and len(q['records'])==4
assert len(list((R/'visuals').glob('*.png')))==18
assert len(list((R/'scenes').glob('*.blend')))==4
assert len(list((R/'draft').glob('*.smd')))==4
assert json.loads((R/'VISUAL_REVIEW.json').read_text())['status']=='REVIEWED_BEFORE_PUBLICATION'
for p in (R/'visuals').glob('*.png'):Image.open(p).convert('RGB').save(p.with_suffix('.jpg'),quality=94)
md='''# V09 · исходная фуражка, исправлен только козырёк

Вернул исходную конструкцию **до переделок V05–V08**. Тулья, околыш, единственный ремешок, крепёж и задняя часть восстановлены из исходных мужского/женского SMD. Перестроенная оболочка V07/V08 не используется, добавленной задней прямоугольной детали нет.

**Из геометрии переделан только козырёк:** ровная поверхность вместо ломаной, единый тёмный материал, толщина и аккуратное примыкание под существующим ремешком. У партийных фуражек сохранены ранее согласованные чёрный цвет и уменьшенная точная государственная эмблема вместо ромба. У государственных знак остался исходным.

[Полный пакет: исходники, четыре Blender-сцены, четыре SMD, рендеры](civil_service_peaked_v09_original_cap_visor_only.zip) — **Download raw file**. [Записанное замечание](USER_REMARKS.json) · [Сравнение с исходными деталями](CHANGE_QA.json) · [Подробности и воспроизведение](README_RU.md).

'''
for group,title in [('gov','Государственные'),('party','Партийные')]:
 md+='## '+title+'\n\n'
 for sex,label in [('male','Мужская'),('female','Женская')]:
  md+='### '+label+'\n\n| Спереди | Три четверти | Сбоку | **Сзади** |\n|---|---|---|---|\n'
  md+='| '+' | '.join(f'![{a}](visuals/{sex}_{group}_peaked_v09_{a}.jpg)' for a in ['front','threequarter','side','rear'])+' |\n\n'
  if group=='party':md+=f'![Эмблема и примыкание козырька](visuals/{sex}_{group}_peaked_v09_badge_detail.jpg)\n\n'
md+='Кепки C, береты, эскизы формы и исправленные карманы не изменялись. Это проверочные рендеры; StudioMDL, игра и анимации не тестировались. Пользователь эту версию ещё не принимал.\n'
(R/'README.md').write_text(md)
(R/'README_RU.md').write_text('''# V09 — возврат к исходной фуражке

## Замечание и границы задачи
Пользователь указал на прямоугольную деталь сзади и несогласованность частей: требовалось взять прошлую фуражку и исправить козырёк, а не перестраивать её. Замечание записано в USER_REMARKS.json. В этой версии V05–V08 не являются геометрической основой.

## Что восстановлено
База — assets/male_peaked_v01.smd и assets/female_peaked_v01.smd, то есть исходные варианты, использовавшиеся до перестроения оболочки. Компоненты 0, 4–11 (тулья, исходные элементы околыша/ремешка/крепежа) перенесены по исходным треугольникам: координаты, UV, раздельные нормали и порядок углов. Государственный ромб — компоненты 2 и 3, без геометрического изменения. У партийных эти два компонента заменены ранее согласованным точным мини-гербом из references/state_symbol_trace_from_train.json (6 рельефных сеток без подложки), цвет ткани #242424.

## Единственная геометрическая правка самой фуражки
Исходный козырёк — компонент 1 — заменён гладкой сеткой с тем же общим размером и направлением. Задан один тёмный материал по всей поверхности; сглажены поверхность и кромка, предусмотрена толщина. Заднее примыкание козырька согласовано с неизменённым старым околышем: небольшой плавный подъём корня и вынос вперёд затухают к наружному краю. В женском варианте сделан локальный запас по поверхности головы/волос. Тулья, ремешок и задняя часть ради этой подгонки не двигались, новые полосы/накладки/задние пластины не создавались.

## Проверка и ограничения
check_scope.py сравнивает каждую неизменённую деталь в сохранённых Blender-сценах с исходным SMD: координаты, UV, нормали и число треугольников, отсутствие новых модификаторов на этих деталях. Погрешности float32/нормализации перечислены в CHANGE_QA.json. Это проверка сохранности исходника, не заявление об идеальности исходной модели.
Перед публикацией осмотрены спереди, в три четверти, сбоку и сзади все четыре варианта; партийные эмблемы показаны крупно. V08 сохраняется как история, а не как утверждённый пользователем результат.

## Состав и воспроизведение
4 упакованные Blender-сцены, 4 SMD чернового экспорта, 18 изображений, исходные SMD/текстуры/контуры эмблемы, автономный сборщик build_v09.py, проверка check_scope.py и упаковщик package_v09.py. Blender 4.5: `blender -b -t 2 --python build_v09.py`, затем `blender -b -t 2 --python check_scope.py`. Упаковщик требует Python Pillow и завершённого визуального просмотра. Для пробных сборок есть SEX_ONLY, GOV_ONLY, PARTY_ONLY и TEST_ONLY; итоговая сборка выполняется без этих переменных.
SMD — проверочный экспорт с целевым скелетом головы и привязкой Head1, не установленная/скомпилированная игровая модель. Для нетронутого исходного скелета и весов в пакет включены оригинальные SMD. Материалы сцен процедурные/упакованные; производственные VMT/VTF для новых материалов этим пакетом не заявляются. StudioMDL/GMod/анимации/физика не проверялись. Кепки C, береты, одежда, транспорт и кобуры не пересобирались.
''')
h='<!doctype html><meta charset="utf-8"><title>V09 — исходная фуражка, только козырёк</title><style>body{background:#202629;color:#eee;font:17px system-ui;margin:25px}section{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}img{width:100%}figure{margin:0}@media(max-width:650px){section{grid-template-columns:1fr 1fr}}</style><h1>V09 · исходная конструкция, исправлен только козырёк</h1><p>Без перестроенного околыша и задней пластины. Исходные тулья, ремешок и задняя часть сохранены.</p>'
for group in ['gov','party']:
 for sex in ['male','female']:
  h+=f'<h2>{sex} · {group}</h2><section>'
  for a in ['front','threequarter','side','rear']:
   p=R/'visuals'/f'{sex}_{group}_peaked_v09_{a}.jpg';h+=f'<figure><p>{a}</p><img src="data:image/jpeg;base64,{base64.b64encode(p.read_bytes()).decode()}"></figure>'
  h+='</section>'
(R/'preview.html').write_text(h)
zp=R/'civil_service_peaked_v09_original_cap_visor_only.zip'
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(R.rglob('*')):
  if not p.is_file() or p.suffix in ['.zip','.log','.pyc','.blend1'] or '__pycache__' in p.parts or p.name in ['GITHUB_PUBLICATION.json','PACKAGE_RECEIPT.json']:continue
  if p.parent.name=='visuals' and p.suffix=='.png':continue
  z.write(p,p.relative_to(R))
rec={'zip_bytes':zp.stat().st_size,'zip_sha256':hashlib.sha256(zp.read_bytes()).hexdigest(),'packed_blend':4,'draft_smd':4,'renders':18,'baseline':'original male/female peaked SMD, NOT V05–V08 reconstructed shell','non_visor_original_geometry_changed':False}
(R/'PACKAGE_RECEIPT.json').write_text(json.dumps(rec,indent=2));print(rec)
