from pathlib import Path
from PIL import Image
import json,hashlib,zipfile,base64
R=Path(__file__).resolve().parent
q=json.loads((R/'CHANGE_QA.json').read_text());iq=json.loads((R/'INCLINATION_QA.json').read_text())
assert q['status']=='PASS_PHYSICAL_VISOR_JOINT' and len(q['records'])==4
assert iq['status']=='PASS_V09_INCLINATION_WITH_VERTICAL_TRANSLATION_ONLY'
assert len(list((R/'visuals').glob('*.png')))==26
assert len(list((R/'scenes').glob('*.blend')))==4 and len(list((R/'draft').glob('*.smd')))==4
assert json.loads((R/'VISUAL_REVIEW.json').read_text())['status']=='REVIEWED_BEFORE_PUBLICATION'
for p in (R/'visuals').glob('*.png'):Image.open(p).convert('RGB').save(p.with_suffix('.jpg'),quality=95)
md='''# V11 · прежний наклон, смещение вниз без поворота

**Исправлена ошибка V10: «опустить» — это сместить ниже, а не доворачивать козырёк к голове.** Видимая рабочая поверхность взята из V09, наклон возвращён; по вертикали она смещена на **2 мм вниз без вращения**. Соединение с фуражкой сохранено. Подгонялись только скрытый корень и локальное примыкание.

У бокового крепления исправлена обработка большого полигона стыка: она захватывала лишний участок боковины. Теперь граница разрезана до назначения материала, а нормали козырька не распространяются на соседние тканевые углы. Ремешок, петли, кнопки, задняя часть и общая форма тульи не переделывались. Новых полос, накладок или пластин нет.

[Полный пакет — Blender, SMD, исходники и сборщик](civil_service_peaked_v11_original_inclination.zip) — **Download raw file** · [Независимое сравнение наклона](INCLINATION_QA.json) · [Проверка соединения и сохранности остальных деталей](CHANGE_QA.json) · [Записанное замечание](USER_REMARKS.json) · [Подробности](README_RU.md).

## Сравнение профиля

V10 действительно получилась примерно на 3° круче. В V11 наклон снова совпадает с V09; отдельная проверка поверхности подтверждает только вертикальное смещение, без поворота.

| Исходный наклон V09 | Ошибочный наклон V10 | Исправленная V11 |
|---|---|---|
| ![V09](../approval_v09/visuals/male_gov_peaked_v09_side.jpg) | ![V10](../approval_v10/visuals/male_gov_peaked_v10_side.jpg) | ![V11](visuals/male_gov_peaked_v11_side.jpg) |

'''
md+='| Контрольный профиль | V09 | V10 | V11 |\n|---|---:|---:|---:|\n'
for r in iq['records']:
 label='Мужской' if r['sex']=='male' else 'Женский';md+=f"| {label} | {r['V09']['fitted_inclination_degrees']:.2f}° | {r['V10']['fitted_inclination_degrees']:.2f}° | {r['V11']['fitted_inclination_degrees']:.2f}° |\n"
md+='\nЭто контрольный угол, вычисленный по одинаковым точкам изогнутого центрального профиля, а не утверждение, что весь козырёк плоский.\n\n'
for group,title in [('gov','Государственные'),('party','Партийные')]:
 md+='## '+title+'\n\n'
 for sex,label in [('male','Мужская'),('female','Женская')]:
  md+='### '+label+'\n\n| Спереди | Три четверти | Сбоку | Сзади |\n|---|---|---|---|\n'
  md+='| '+' | '.join(f'![{a}](visuals/{sex}_{group}_peaked_v11_{a}.jpg)' for a in ['front','threequarter','side','rear'])+' |\n\n'
  md+='**Примыкание и боковые крепления крупно:**\n\n| Слева | Справа |\n|---|---|\n'
  md+='| '+' | '.join(f'![{a}](visuals/{sex}_{group}_peaked_v11_{a}.jpg)' for a in ['joint_left','joint_right'])+' |\n\n'
  if group=='party':md+=f'![Спереди крупно](visuals/{sex}_{group}_peaked_v11_badge_detail.jpg)\n\n'
md+='Чёрный партийный цвет и точная мини-эмблема сохранены. Кепки C, береты, одежда, транспорт и кобуры не изменялись. StudioMDL/игра/анимации не тестировались. Пользователь эту правку ещё не принимал.\n'
(R/'README.md').write_text(md)
(R/'README_RU.md').write_text('''# V11 — исправление наклона и локального участка у крепления

## Ошибка и исправление
Пользователь справедливо различил перенос вниз и поворот козырька к голове. В V10 при построении нового примыкания я изменил центральный профиль примерно на 3°. V11 не продолжает эту геометрическую схему: рабочая поверхность восстановлена из параметров V09. На ней выполнен перенос Z=-0.08 Source unit, то есть 2.032 мм вниз, без вращения. Скрытые две прикорневые строки сетки отдельно подогнаны под соединение с исходной оболочкой. Это локальная зона примыкания, не изменение наклона рабочей части.

## Проверка наклона, не только объявленная матрица
check_inclination.py независимо открывает упакованные сцены V09, V10 и V11. Он берёт одинаковые точки центрального профиля лучами по Z и сравнивает наклон/разницу высот. Дополнительно сравниваются центры множества треугольников открытой рабочей поверхности V09 после переноса Z=-0.08 с итоговой поверхностью V11. Допуск поверхности 0.001 Source unit (0.0254 мм) учитывает другую триангуляцию слегка неплоских исходных граней; контрольные точки профиля имеют более строгий допуск. Полученные ошибки, углы и число образцов перечислены в INCLINATION_QA.json. Небольшая разница угла в пределах тысячной доли градуса — численная/триангуляционная, не предусмотренный поворот.

## Боковой участок
После объединения оставались большие n-гоны. Проверка по их центру могла отнести к зоне козырька целый полигон, доходящий до боковины/крепления. Теперь объединённые грани триангулируются ДО разрезания границы и назначения материалов, а редактируемая передняя область ограничена. Нормали козырька задаются по углам граней его материала, а не через общую группу вершин, способную затронуть тканевые углы соседнего полигона. Это не дополнительная накладка и не новый декоративный объект. Исходные ремешок, петли, кнопки и прочий крепёж не двигались.

## Сохранённая конструкция и соединение
Основа фуражки остаётся исходной V09 до отвергнутых перестроек оболочки V05–V08. Основная оболочка и козырёк физически объединены в одну связную замкнутую manifold-сетку с общей топологией в стыке. Остальные исходные штатные детали остаются отдельными, как и раньше. Проверка check_joint.py: одна связная компонента основного меша, ноль открытых/неманифолдных рёбер, положительный объём, связность козырька с тульей в независимом позиционно сваренном SMD, отсутствие пересечений поверхности козырька с головой. Все остальные сетки/UV/нормали сравниваются по SHA256 с V09; исходные вершины тульи/задней части вне локальной зоны сохранены.
Партийные ткань #242424 и точный уменьшенный государственный герб из контура поезда сохранены. Государственный исходный ромб не заменялся. Тулья/задняя часть/ремешок не перепроектированы.

## Состав, воспроизведение и статус
4 упакованные Blender-сцены, 4 черновых SMD и 26 рендеров. baseline/ содержит четыре сцены V09 для независимого сравнения, comparison/ — две государственные сцены V10 для измерения мужского/женского профиля; исходные SMD, текстуры, контуры эмблемы и скриншоты замечаний включены. Нужен Blender 4.5: `blender -b -t 2 --python build_v11.py`, затем `blender -b -t 2 --python check_joint.py` и `blender -b -t 2 --python check_inclination.py`. Упаковщик package_v11.py требует Pillow и завершённого просмотра. Итоговая сборка выполняется без SEX_ONLY/GOV_ONLY/PARTY_ONLY/TEST_ONLY/ONE_VIEW.
Черновые SMD имеют целевой скелет головы и Head1-привязку; это не установленная игровая модель и не заявление о сохранении исходных игровых весов в новом экспорте. Оригинальные SMD с исходными данными также включены. Производственные VMT/VTF, StudioMDL/GMod/анимации/физика не заявляются. Пользователь V11 ещё не принимал. Кепки C, береты, одежда, транспорт и кобуры не пересобирались.
''')
h='<!doctype html><meta charset="utf-8"><title>V11 — прежний наклон без поворота</title><style>body{background:#202629;color:#eee;font:17px system-ui;margin:25px}section{display:grid;grid-template-columns:repeat(4,1fr);gap:10px}.joint{grid-template-columns:1fr 1fr}img{width:100%}figure{margin:0}@media(max-width:650px){section{grid-template-columns:1fr 1fr}}</style><h1>V11 · прежний наклон, перенос вниз без поворота</h1><p>Рабочая поверхность V09 смещена вниз на 2 мм без вращения. Сохранено физическое соединение; боковой участок стыка исправлен локально. Остальная исходная фуражка сохранена.</p>'
for group in ['gov','party']:
 for sex in ['male','female']:
  h+=f'<h2>{sex} · {group}</h2><section>'
  for a in ['front','threequarter','side','rear']:
   p=R/'visuals'/f'{sex}_{group}_peaked_v11_{a}.jpg';h+=f'<figure><p>{a}</p><img src="data:image/jpeg;base64,{base64.b64encode(p.read_bytes()).decode()}"></figure>'
  h+='</section><section class="joint">'
  for a in ['joint_left','joint_right']:
   p=R/'visuals'/f'{sex}_{group}_peaked_v11_{a}.jpg';h+=f'<figure><p>{a}</p><img src="data:image/jpeg;base64,{base64.b64encode(p.read_bytes()).decode()}"></figure>'
  h+='</section>'
(R/'preview.html').write_text(h)
zp=R/'civil_service_peaked_v11_original_inclination.zip'
with zipfile.ZipFile(zp,'w',zipfile.ZIP_DEFLATED) as z:
 for p in sorted(R.rglob('*')):
  if not p.is_file() or p.suffix in ['.zip','.log','.pyc','.blend1'] or '__pycache__' in p.parts or p.name in ['GITHUB_PUBLICATION.json','PACKAGE_RECEIPT.json']:continue
  if p.parent.name=='visuals' and p.suffix=='.png':continue
  z.write(p,p.relative_to(R))
rec={'zip_bytes':zp.stat().st_size,'zip_sha256':hashlib.sha256(zp.read_bytes()).hexdigest(),'final_packed_blend':4,'baseline_v09_packed_blend':4,'comparison_v10_packed_blend':2,'draft_smd':4,'renders':26,'inclination_reference':'V09','rigid_vertical_translation_mm':2.032,'status':'source/render checks, not game acceptance'}
(R/'PACKAGE_RECEIPT.json').write_text(json.dumps(rec,indent=2));print(rec)
