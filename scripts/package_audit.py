from pathlib import Path
from PIL import Image
import json,base64,io
R=Path('/home/user');O=R/'audit_output';checks={k:json.loads((O/k/'checks.json').read_text()) for k in ['army','orpo']}
assets={}
for view in ['head_front','equipment_side','back','uniform_only']:
 assets[view]={}
 for k in ['army','orpo']:
  im=Image.open(O/k/(view+'.png')).convert('RGB');b=io.BytesIO();im.save(b,format='JPEG',quality=93);assets[view][k]='data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode()
views=[{'id':'head_front','label':'Голова и грудь','note':'Глаза показаны с приближённым EyeRefract. Цвет и блеск глаз здесь нельзя считать доказательством ошибки авторских текстур. Посадка каски и читаемость знаков — предмет отдельного согласования.'},{'id':'equipment_side','label':'Снаряжение и повязка','note':'У ORPO видна повязка на левой руке, у солдата — радиостанция и кобура. Посадка осмотрена только в исходной позе; совместимость с анимациями ещё не проверена.'},{'id':'back','label':'Со спины','note':'В выбранных комплектах используется одинаковый базовый силуэт бронежилета. Отличать ведомства только цветом или также кроем/оснащением — художественное решение, не техническая ошибка.'},{'id':'uniform_only','label':'Форма без навесного','note':'Диагностический вид: существующие броня, пояс, знаки и прочее навесное временно скрыты. Меши не переделаны. Рубашка с накладными карманами и брюки образуют общую современную полевую основу.'}]
page='''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Аудит · Армия и ORPO</title><style>*{box-sizing:border-box}body{margin:0;background:#0c121b;color:#dce8f0;font:14px system-ui,sans-serif}header{padding:25px 28px 18px;border-bottom:1px solid #2c3b48}.eyebrow{font-size:10px;letter-spacing:2px;color:#91a8ba}h1{margin:7px 0 8px;font-size:26px;font-weight:650;letter-spacing:-.5px}header p{color:#96adbf;font-size:12px;line-height:1.6;margin:0}.tabs{display:flex;flex-wrap:wrap;gap:8px;padding:17px 28px 14px}button{border:1px solid #344959;background:#172635;border-radius:7px;padding:9px 13px;color:#bed1df;font:12px system-ui,sans-serif;cursor:pointer}button.active{background:#244e43;border-color:#82bfa9;color:#e4fff4}.grid{display:grid;grid-template-columns:1fr 1fr;gap:16px;margin:0 28px}.card{border:1px solid #2b3d4d;border-radius:11px;overflow:hidden;background:#101b26}.cardhead{display:flex;justify-content:space-between;align-items:center;padding:12px 17px;font-size:13px}.cardhead span{color:#7f99ae;font-size:11px}.stage{height:58vh;min-height:380px;max-height:860px;background:#101820;display:flex;justify-content:center;align-items:center;cursor:zoom-in}.stage img{width:100%;height:100%;object-fit:contain}.caption{margin:14px 28px 22px;padding:13px 16px;border:1px solid #2a3e4e;background:#14202c;border-radius:8px;color:#a7bdce;font-size:12px;line-height:1.7}.findings{margin:0 28px 30px;display:grid;grid-template-columns:repeat(3,1fr);gap:14px}.finding{border:1px solid #2c3c4b;border-radius:10px;padding:17px;background:#111c28}.tag{display:inline-block;font-size:10px;letter-spacing:.6px;padding:4px 7px;border-radius:4px;background:#203b35;color:#a5dcca}.tag.warn{background:#463923;color:#edd2a0}.tag.idea{background:#27354d;color:#b7ccea}.finding h2{font-size:15px;margin:12px 0 9px}.finding p,.finding li{font-size:12px;line-height:1.75;color:#a5bacb}.finding ul{padding-left:17px}.metric{color:#e0edf5;font-weight:600}.modal{display:none;position:fixed;inset:0;background:#05090df5;z-index:10;overflow:auto;text-align:center;padding:50px 14px 20px}.modal.open{display:block}.modal img{max-width:100%;height:auto}.close{position:fixed;right:20px;top:13px;z-index:11}.footer{margin:0 28px 25px;color:#7992a6;font-size:11px;line-height:1.7}@media(max-width:800px){header{padding:18px}h1{font-size:23px}.tabs{padding:14px 18px}.grid{margin:0 14px;gap:9px}.stage{height:42vh;min-height:300px}.cardhead{padding:10px}.cardhead span{display:none}.findings{grid-template-columns:1fr;margin:0 14px 22px}.caption{margin:13px 14px 20px}.footer{margin:0 18px 20px}} </style><header><div class="eyebrow">GROENNERLAND / STATIC MODEL AUDIT</div><h1>Солдат и OrdnungPolizei · разбор до правок</h1><p>Крупные планы — male_04 из каждого набора. Автоматические статические проверки — все 8 моделей, 159 мешей с альтернативами.<br>Исходники и рабочие .blend не изменены. Рендеры — реальная SMD-геометрия в Blender.</p></header><div class="tabs" id="tabs"></div><div class="grid"><div class="card"><div class="cardhead">Регулярная армия<span>выбранная сборка · skin 0</span></div><div class="stage" data-k="army"><img id="army" alt="Диагностический рендер армейского солдата"></div></div><div class="card"><div class="cardhead">OrdnungPolizei<span>выбранная сборка · skin 0</span></div><div class="stage" data-k="orpo"><img id="orpo" alt="Диагностический рендер полицейского ORPO"></div></div></div><div class="caption" id="caption"></div><section class="findings"><article class="finding"><span class="tag">ПОДТВЕРЖДЕНО</span><h2>Материалы и геометрия</h2><ul><li>Пожарный шлем male_07: запрос <b>fuerwehr</b>, существующий материал <b>feuerwehr</b>. Несовпадение имён.</li><li>citizen_sheet затрагивает 2 треугольника ORPO_07 и по одному ORPO_08 / army_08, а не целую голову. Базовые игровые ресурсы не проверены.</li><li>В каждой из трёх версий армейской рации — 21 треугольник нулевой площади. Есть уже в исходных SMD.</li></ul><p>Неназначенных весов, неверных имён костей и сумм весов вне допуска 0,002 в проверенных мешах не найдено.</p></article><article class="finding"><span class="tag warn">КАНДИДАТЫ ДЛЯ ПРОВЕРКИ</span><h2>Бюджет и деформации</h2><p><span class="metric">Рация: 12 031 треугольник</span><br>54,4% выбранной сборки солдата.</p><p><span class="metric">Шлем ORPO: 10 592</span><br>48,2% выбранной сборки ORPO.</p><p>Это не автоматический приговор производительности. Нужны целевой бюджет и проверка LOD/игровой сцены. В исследованных QC нет директив $lod.</p><p>Повязки, ремни и броню нужно проверить при поднятии рук, приседе и оружейных анимациях. Здесь проверена только исходная поза.</p></article><article class="finding"><span class="tag idea">ОБСУЖДЕНИЕ ДИЗАЙНА</span><h2>Что менять только по решению автора</h2><p>Общая форма и бронежилет близки по силуэту. Сейчас армия и ORPO хорошо разделяются цветом и знаками, слабее — кроем.</p><p>Немецкий характер уже задают каски и символика; сама полевая основа — современная. Степень дальнейшей стилизации нужно выбрать, а не угадывать.</p><p>Жёлтый армейский жетон стоит отдельно сопоставить с ведомственными знаками FG: надпись различается, но на дистанции мелкий текст теряется.</p><p>Это предложения для согласования, не список технических ошибок.</p></article></section><div class="footer">Ключевой вывод: не нужно вслепую переделывать всю модель. Сначала — небольшие подтверждённые исправления и согласование целевого силуэта.<br>Полные результаты: audit_output/Audit_report.md и отдельные checks.json. EyeRefract приближён; анимации, VTA и физика здесь не проверены.</div><div class="modal" id="modal"><button class="close" id="close">Закрыть ✕</button><img id="large" alt="Увеличенный диагностический рендер"></div><script>const images=__ASSETS__,views=__VIEWS__;let current='head_front';const $=id=>document.getElementById(id);function show(){const box=$('tabs');box.innerHTML='';views.forEach(v=>{let b=document.createElement('button');b.textContent=v.label;b.className=v.id===current?'active':'';b.onclick=()=>{current=v.id;show()};box.appendChild(b)});['army','orpo'].forEach(k=>$(k).src=images[current][k]);$('caption').textContent=views.find(v=>v.id===current).note;}document.querySelectorAll('.stage').forEach(el=>el.onclick=()=>{$('large').src=images[current][el.dataset.k];$('modal').classList.add('open')});$('close').onclick=()=>$('modal').classList.remove('open');document.addEventListener('keydown',e=>{if(e.key==='Escape')$('modal').classList.remove('open')});show();</script></html>'''.replace('__ASSETS__',json.dumps(assets)).replace('__VIEWS__',json.dumps(views,ensure_ascii=False))
(O/'Audit_preview.html').write_text(page)
# Auditable facts in readable form.
text='''# Аудит армии и OrdnungPolizei — до изменений

## Объём проверки
- Статические автоматические проверки импортированной геометрии всех восьми персонажей: 99 армейских и 60 ORPO-мешей, включая альтернативы.
- Крупные планы male_04 каждого набора: голова/грудь, снаряжение сбоку, спина, форма с временно скрытым навесным.
- Исходные SMD, VMT, VTF и рабочие `.blend` не изменены. Диагностическая видимость менялась только в памяти процесса, новая сцена не сохранялась поверх рабочей.
- Это не тест анимаций, компиляции или производительности в GMod.

## 1. Подтверждённые замечания

### T01 — несовпадение имени материала пожарного шлема
Армейский `male_07_stahlhelm_feuerwehr.smd` запрашивает `waffen_gear_fuerwehr`, а в архиве существуют `waffen_gear_feuerwehr.vmt` и `.vtf`.

Неполное имя затрагивает 1020 полигонов/516 вершин этого альтернативного шлема. Это конкретное несовпадение имён, а не отсутствие всей пожарной текстуры. В текущем основном рендере используется другой шлем.

**Предлагаемое действие после согласования:** исправить имя материала в рабочей копии/ссылку Blender, затем проверить компиляцию и отрисовку. Не переименовывать все похожие материалы массово.

### T02 — зависимость citizen_sheet не найдена в переданных архивах
Уточнение предыдущего общего замечания про материалы головы:
- ORPO male_07: 2 полигона, 6 вершин.
- ORPO male_08: 1 полигон, 3 вершины.
- Армия male_08: 1 полигон, 3 вершины.

Участки находятся в нижней части головы/шеи, около Z=60–61 модельных единиц. Это не вся голова. Материал может быть внешней зависимостью базовых ресурсов игры; их наличие здесь не проверялось. В Blender пока нейтральный материал.

**Действие:** проверить игровые зависимости и UV этих конкретных треугольников. Не назначать facemap наугад и не удалять геометрию без осмотра.

### T03 — треугольники нулевой площади в радиостанциях
В каждом из `radio_onvest.smd`, `radio_onuniform_1.smd`, `radio_onuniform_2_razgruz.smd` найден 21 треугольник с площадью <1e-10 модельных единиц²; материал `radio_plastic`.

Наличие подтверждено отдельно по координатам в исходных SMD — это не только эффект импорта Blender. Те же детали повторяются на четырёх персонажах, поэтому в общей статистике 252 таких треугольника. Не следует считать их 252 независимыми проблемами.

**Действие:** после согласования локально удалить только действительно вырожденные грани в рабочей копии, проверить UV/нормали и экспорт. Это не доказанная причина видимого дефекта или вылета. Агрессивный Merge by Distance ко всей модели не нужен.

## 2. Что базовые проверки не выявили
Во всех 159 проверенных мешах:
- нет вершин с нечисловыми координатами;
- нет вершин с нулевой суммой весов;
- нет ненулевых сумм весов, отклоняющихся от 1 больше чем на 0,002;
- не обнаружены группы вершин без соответствующей кости рига;
- UV-слои присутствуют.

Эти результаты не доказывают правильность деформаций, топологии, художественного вида или совместимость всех bodygroup. Исходная поза может скрывать пересечения.

## 3. Бюджет геометрии — кандидаты, не приговор
| Деталь | Треугольников | Выбранная сборка male_04 | Доля |
|---|---:|---:|---:|
| Армейская радиостанция | 12 031 | 22 118 | 54,4% |
| Каска ORPO | 10 592 | 21 989 | 48,2% |

Цифры относятся к импортированной SMD-геометрии и конкретной выбранной комбинации bodygroup. Это не измерение draw calls, FPS или всех LOD исходного MDL.

В исследованных QC армии/ORPO директив `$lod` нет. Это повод проверить исходный MDL и предполагаемое число персонажей в кадре, а не заявление об отсутствии любых оптимизаций в движке.

**Возможное действие:** сначала согласовать бюджет и проверить игровые сцены, затем при необходимости сделать облегчённые варианты/LOD рации и каски с сохранением силуэта, UV и материалов. Не уменьшать всю модель единым Decimate.

## 4. Статический осмотр и непроверенные зоны
- Отдельные ракурсы показывают форму под бронёй: существующее навесное временно скрыто, новая форма не создана.
- В текущей исходной позе показана общая посадка жилета, пояса, кобуры и рации. Список всех пересечений и работоспособность всех комбинаций не подтверждены.
- Повязка ORPO находится слева; армейские MP/Medic — справа. Не унифицировать сторону автоматически.
- Нужны тесты поднятия рук, приседа, поворотов корпуса и оружейных анимаций. Их в этом аудите не выполняли.
- Яркость глаз/отражения на этих рендерах зависят от приближённого EyeRefract и Blender-освещения; это нельзя автоматически записывать в ошибки исходника.
- Затемнение нижней части армейской рубашки присутствует и в исходной diffuse-карте. Перед «исправлением света» или перекраской нужно учитывать запечённое затемнение текстуры. Его степень и уместность — художественный вопрос.

## 5. Дизайн — только для согласования
1. **Общий крой.** Полевая рубашка с накладными карманами, брюки и одинаковая основа жилета роднят армию и ORPO. Цветовая разница читается; разные силуэты потребуют отдельного решения по крою/оснащению.
2. **Степень германизации.** Сейчас она заметна в касках, головных уборах и знаках, тогда как полевая основа современная. Не считать смешение эпох ошибкой: требуется авторское решение, насколько его сохранять.
3. **Армейский нагрудный знак.** Золотой щит и таблички хорошо видны вблизи, но мелкая надпись теряется на дистанции. Стоит сравнить его силуэт/цвет с FG и решить, должен ли такой знак быть штатным для рядового солдата. Не удалять без согласования.
4. **Читаемость ORPO.** Синие элементы формы и яркая повязка уже выделяют ведомство. Не заменять её короткой лентой и не отказываться от авторской палитры под видом технической чистки.

## Предлагаемая последовательность
1. Согласовать небольшой пакет технических действий T01–T03 и проверить внешние материалы.
2. Утвердить по одному целевому образу солдата и ORPO, включая допустимую степень изменения кроя.
3. Выполнить реальные тесты деформаций/анимаций на выбранных комплектах.
4. Затем вносить утверждённые изменения и отдельно заниматься оптимизацией по целевому бюджету.

## Файлы
- `Audit_preview.html` — автономный сравнительный просмотрщик восьми новых рендеров.
- `army/checks.json`, `orpo/checks.json` — результаты по каждому импортированному мешу.
- `radio_*.smd.checks.json` — проверка вырожденных треугольников по исходным SMD.
'''
(O/'Audit_report.md').write_text(text)
print('AUDIT_PACKAGED')
