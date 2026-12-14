from pathlib import Path
import json,base64,io,html,re
from PIL import Image
O=Path('/home/user/design/v03');r=json.loads((O/'engineering_report.json').read_text());b=json.loads((O/'bake_report.json').read_text())
readme=f'''# V03 · техническая доводка человеческого полевого комплекта

## Статус
Работа выполнена на одном комплекте: human army male_04. Это инженерная Blender-версия с привязанным снаряжением и воспроизводимыми тестами, **не финальный проверенный GMod MDL**. Другие персонажи, киборги и ведомства этой версией не исправлены автоматически.

## Шлем и посадка
- У исходного шлема оставлена геометрия основного корпуса; удалены старые отдельные ремень и боковая деталь, суммарно 159 вершин. Корпус сохранён: 357 исходных вершин.
- Новая четырёхточечная подвеска: передние и задние крепления с каждой стороны, Y-образные ветви, боковые пряжки и полоса под нижней поверхностью подбородка. Посадка опирается на пересечения лучей с фактической геометрией лица/корпуса шлема.
- Подкладочные элементы находятся внутри шлема. Модуль на каске получил монтажную рейку, а не одиночный подвешенный брусок.
- Шлем и его крепления жёстко следуют Head1. Иерархия и rest pose исходного скелета не изменены; новые кости для декора не добавлены.
- Отдельной jaw-кости у исходного рига нет. Для открывания рта добавлены корректирующие shape keys ремней, связанные Blender-драйверами с соответствующими AU26/AU27 головы. **Драйверы Blender сами по себе не экспортируются в Source**: при финальной сборке нужно перенести необходимые ременные flex в согласованный VTA/DMX и QC.

## Наколенники — исправлена не только форма, но и схема крепления
Первый вариант перехода «верхний ремень на бедре / чашка на голени» отвергнут после теста: короткая перемычка растягивалась до 7,78 раза при 90° сгибе.

Финальный V03 использует опору на верхнюю часть голени:
- чашки смещены вниз на 1,30 модельной единицы относительно V02;
- две несущие ленты находятся ниже шарнира колена: центры Z=20,0 и Z=17,4 при исходном шарнире Z≈20,743;
- ремни повторно подогнаны по поверхности брюк;
- чашка, крепёж, ремни и соединительные ленты имеют общую жёсткую привязку к Calf соответствующей стороны;
- нет короткого растягивающегося соединения между двумя разными костями через коленный шарнир.

Это выбранная конструкция защиты колена/верхней голени, а не универсальная схема для каждого будущего наколенника. **Контакт чашки с одеждой и её анатомическое следование колену при 90° ещё не приняты как финальные.** Жёсткая привязка к голени устранила растяжение, но сама по себе не решает правильное движение защиты над коленной чашечкой. Нужна дальнейшая доводка этой зоны; текущий стресс-рендер сохранён без сокрытия проблемы. Полная посадка на всех игровых анимациях ещё требует проверки.

## Носитель плит и остальные детали
- Жёсткие элементы переднего/заднего пакета, фурнитура, подсумки и терминал используют согласованный трансформ Spine2, чтобы не расползаться друг относительно друга.
- Плечевые текстильные лямки имеют до трёх контролируемых влияний: Spine2, Spine4, Clavicle своей стороны. Они не привязаны одним жёстким весом ко всей руке.
- Высота плечевых лямок пересчитана по реальной поверхности плеча. Старые арки V02 были слишком высокими.
- Удалена висящая перед шеей застёжка из V01. Нельзя лечить отсутствующую опору одним присвоением кости.
- Конструкционные bevel/solidify применены к новым деталям до skinning; используется обычное линейное смешивание, а не только Blender Preserve Volume.

## Проверка весов
Проверено {r['weight_summary']['objects']} видимых мешей, включая отдельную фурнитуру и преобразованные надписи:
- неназначенных вершин: {r['weight_summary']['unweighted_vertices']};
- сумм весов вне допуска 1e-5: {r['weight_summary']['bad_sums']};
- максимум влияний: {r['weight_summary']['max_influences']};
- неизвестных имён костей: {sum(bool(x['invalid_bone_groups']) for x in r['weights'])} объектов.

У исходных тела/лица/кистей не заменялись все веса автоматическим Envelope/Automatic Weights. Сохранены Source-веса; нормализация/ограничение выполняются только там, где требуется.

## Позы и ограничения диагностики
Сохранены действия V03_TEST_neutral, head_turn, knee_flex, arms_up, torso_twist, jaw_open. Это синтетические проверки в Blender, **не импорт полного игрового анимационного набора**.

- Во всех проверенных позах координаты остаются конечными.
- Чашки наколенников сохраняют форму: максимальная относительная ошибка длины ребра в тесте сгиба ≈{r['poses']['knee_flex']['rigid_knee_edge_relative_error']:.7f} (погрешность вычислений).
- После исправления схемы наколенника новые элементы снаряжения не превышают выбранный порог растяжения/сжатия рёбер: >1,6x или <0,55x для рёбер длиннее 0,03 единицы.
- **Исходная одежда всё ещё отмечена проверкой:** при сильном сгибе колена есть локальные отношения длины рёбер 0,254–1,905; при подъёме рук максимум 2,929. Это повод для локального осмотра и доводки топологии/весов, а не доказательство «всё идеально» или автоматическое основание сгладить всю модель.
- Нормализованные веса и отсутствие NaN не доказывают отсутствие пересечений. Полная проверка контактных зазоров, всех комбинаций bodygroup и всех игровых поз не завершена.

## Глаза
- Сохранена исходная карта радужки.
- Вместо проекции в координатах объекта создан явный UV-слой Eye_Stable_UV на глазных полигонах. Он следует деформации меша и не зависит от поворота головы относительно шейдерного пространства.
- В Blender снижена чрезмерная насыщенность, настроены шероховатость и блик; источники VTF не изменены.
- Source-eyeball определения QC сохранены, но отслеживание взгляда и поведение век в движке не проверены. Blender Principled не является точной реализацией EyeRefract.

## VTA: что удалось восстановить и что не сертифицировано
- Из исходного VTA сопоставлены все {r['vta']['moving_entries_unique']} уникальных движущихся индекса с вершинами головы, без пространственной ошибки в принятом сопоставлении.
- Созданы 25 кадровых shape keys. Это не полный перенос всей системы flex-controller QC.
- **Кадр 1 / AU12:** 233 повторные записи, 219 с отличающейся позицией.
- **Кадр 8 / AU18:** 191 повторная запись, 157 с отличающейся позицией.
- Для отображения этих двух ключей в Blender временно использована последняя запись индекса. Они помечены как неоднозначные и не считаются восстановленными безусловно. Исходник сохранён неизменным. Перед финальным экспортом необходимо установить желаемую форму по оригинальному MDL/редактору и устранить конфликт в новой копии VTA.

## Физика
- Исходная упрощённая оболочка: {r['physics']['source_triangles']} треугольника, 15 групп по костям. Импортирована отдельной скрытой wireframe-коллекцией SOURCE_PHYSICS_REFERENCE_DO_NOT_RENDER.
- У этих 15 восстановленных мешей нет неманифолдных рёбер; это не полная проверка выпуклости и корректности ragdoll-ограничений.
- Для пряжек, ремней, датчика и другой мелочи новые физические тела не добавлялись.
- Исходные physics.smd и QC сохранены. В QC записано $mass 0, а в collisiontext totalmass 90; это отмечено для проверки компилятором/движком, а не молча переписано.
- Physgun, падение, поведение суставов и удержание ragdoll в игре не тестировались.

## Запекание
Отдельная ветка human_atlas_proof_v03.blend:
- четыре карты 2048×2048: Base Color, tangent normal OpenGL, roughness и metallic;
- UV-атлас для нового снаряжения на текущей детализированной геометрии;
- {b['vertices']:,} вершин / {b['triangles']:,} треугольников в объединённом оборудовании;
- карты реально запечены Blender и сохранены PNG, а не переименованы из исходных текстур.

**Это проба атласа, не финальное high-to-low запекание.** Оптимизированная игровая сетка/LOD ещё не изготовлены. Normal-карта имеет OpenGL-конвенцию; упаковка под Source VTF/VMT и проверка зелёного канала впереди. PBR roughness/metallic не переносятся в Source как универсальные прямые аналоги.

В ветке атласа ременные лицевые корректоры не сохранены: для их редактирования использовать human_engineering_v03.blend. Не подменять инженерную сцену атласной при дальнейшей работе над мимикой.

## Открыть позные тесты в Blender
В инженерной сцене выполнить текст V03_POSE_TESTS.py, затем, например:

    test_pose('knee_flex')
    test_pose('head_turn')
    test_pose('jaw_open')
    test_pose('neutral')

Драйверы корректоров — обычные SINGLE_PROP, без внешнего кода или внешних зависимостей. Текстовый помощник запускается вручную.

## До допуска в GMod
1. Довести отмеченные участки исходной одежды, контактные зазоры и крайние позы.
2. Разрешить конфликтные VTA-кадры AU12/AU18 и оформить ременные flex в экспортном формате.
3. Сделать финальную игровую топологию/LOD, атлас, запекание и материалы Source.
4. Подготовить согласованные SMD/DMX и QC, собрать MDL/VVD/VTX/PHY целевым studiomdl. Эта сборка здесь не выполнялась.
5. Проверить подключаемые m_anm.mdl, m_gst.mdl, m_pst.mdl, m_shd.mdl, m_ss.mdl в целевой установке игры, реальные анимации, bodygroups, взгляд, мимику и ragdoll.
6. Только после этого считать вариант готовым для спавна. Ни один рендер Blender не заменяет этот этап.

Оригиналы, V01 и V02 не изменены. Полные машинные результаты: engineering_report.json и bake_report.json.
'''
(O/'README.md').write_text(readme)
def enc(p):
 im=Image.open(p).convert('RGB');bb=io.BytesIO();im.save(bb,'JPEG',quality=93);return 'data:image/jpeg;base64,'+base64.b64encode(bb.getvalue()).decode()
views=[('helmet_front','Шлем','Новая подвеска шлема, крепления, подбородочная опора. Глаза используют явный UV-слой вместо проекции в пространстве объекта.'),('helmet_jaw','Открывание рта','AU26 = 0,8. Ремни имеют корректирующие shape keys, связанные с мимикой в Blender. Их перенос в Source ещё необходим.'),('head_turn','Поворот головы','Шлем и его фурнитура жёстко следуют Head1. Синтетический поворот головы на 35° и наклон шеи.'),('knee_flex','Сгиб колена','Стресс-тест: сгиб одной голени на 90°, другой на 45°. После отказа от растягивающейся перемычки оба несущих ремня перенесены ниже коленного шарнира.'),('arms_up','Подъём рук','Проверка плечевых лямок и исходной одежды. Автоматическая проверка отмечает локальное растяжение исходной одежды: эта зона ещё требует доводки.'),('torso_twist','Скручивание','Плита, фурнитура, подсумки и терминал используют общий жёсткий трансформ груди; лямки имеют контролируемые переходные веса.')]
css='''*{box-sizing:border-box}body{margin:0;background:#10181d;color:#dce9e2;font:14px system-ui,sans-serif}main{max-width:1400px;margin:auto;padding:30px}header{border-top:3px solid #8aa996;padding:19px 0}.kicker{font-size:10px;letter-spacing:2px;color:#91b4a4}h1{font-weight:550;font-size:31px;letter-spacing:-.7px;margin:12px 0}header p{color:#9ab3a9;line-height:1.8;font-size:13px}.metrics{display:grid;grid-template-columns:repeat(4,1fr);gap:10px;margin:10px 0 22px}.metric{padding:14px 16px;border:1px solid #30474c;border-radius:7px;background:#152329}.metric b{font-size:25px;font-weight:500;color:#cce6d5;display:block}.metric span{color:#91aca2;font-size:11px}.tabs{display:flex;flex-wrap:wrap;gap:7px;padding:13px;background:#19282e}button{padding:9px 12px;border:1px solid #3b5559;border-radius:5px;background:#1c2e33;color:#b8cec3;font:12px system-ui;cursor:pointer}button.active{background:#355847;border-color:#8ab29b;color:#f0faf0}.preview{border:1px solid #30474c;border-radius:9px;overflow:hidden}.stage{height:70vh;min-height:430px;background:#111a20;cursor:zoom-in}.stage img{height:100%;width:100%;object-fit:contain}.caption{padding:14px 19px;font-size:12px;color:#adc5ba;line-height:1.8;background:#17242b;min-height:70px}.panels{display:grid;grid-template-columns:repeat(3,1fr);gap:14px;margin:22px 0}.card{padding:19px;border:1px solid #30474c;border-radius:8px;background:#142229}.tag{font-size:10px;letter-spacing:1px;color:#8db39c}.tag.warn{color:#d4b57c}.card h2{font-size:17px;font-weight:550;margin:10px 0}.card p,.card li{color:#a7bfb3;font-size:12px;line-height:1.8}.card ul{padding-left:16px}.status{border-left:3px solid #b49b68;padding:17px 20px;background:#252b26;color:#c9ccbd;font-size:12px;line-height:1.9;margin:20px 0}.doc{font-size:13px;line-height:1.8;color:#acc1b6;border-top:1px solid #344d4f;padding-top:16px}.doc h2{font-size:20px;color:#d5e7da;margin-top:25px}.doc h1{font-size:25px}.doc strong{color:#d7e8dc}details summary{cursor:pointer;padding:14px 0;color:#b2d0bd}footer{font-size:11px;color:#7e9e8e;line-height:1.8;padding:15px 0}.modal{display:none;position:fixed;inset:0;background:#070e11f7;overflow:auto;padding:47px 10px;text-align:center;z-index:5}.modal.open{display:block}.modal img{max-width:100%}.modal button{position:fixed;top:10px;right:18px}@media(max-width:800px){main{padding:18px}.panels{grid-template-columns:1fr}.metrics{grid-template-columns:1fr 1fr}.stage{height:63vh;min-height:350px}h1{font-size:26px}}'''
page='<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>V03 · шлем, веса, деформации</title><style>'+css+'</style><main><header><div class="kicker">GROENNERLAND / ENGINEERING PASS / HUMAN FIELD / V03</div><h1>От посадки в стойке — к проверке в движении</h1><p>Новая подвеска шлема, исправленная опора наколенников, привязка всего нового снаряжения.<br>Реальные Blender-рендеры синтетических тестов. Это ещё не подтверждённая игровая сборка.</p></header><div class="metrics"><div class="metric"><b>0</b><span>неназначенных вершин</span></div><div class="metric"><b>3</b><span>максимум влияний на вершину</span></div><div class="metric"><b>6</b><span>сохранённых тестовых состояний</span></div><div class="metric"><b>4 × 2K</b><span>запечённые карты снаряжения</span></div></div><section class="preview"><div class="tabs" id="tabs"></div><div class="stage" id="stage"><img id="shot" alt="Инженерная проверка V03"></div><div class="caption" id="caption"></div></section><section class="panels"><article class="card"><div class="tag">ИСПРАВЛЕНО</div><h2>Не висящая фурнитура</h2><ul><li>Четыре точки подвески шлема, боковые ветви и опора под подбородком.</li><li>Касочный модуль на рейке.</li><li>Удалена висящая застёжка перед шеей.</li><li>Плечевые лямки опущены по фактической поверхности.</li></ul></article><article class="card"><div class="tag">ПРОВЕРЕНО ЧИСЛЕННО</div><h2>Жёсткое и мягкое разделены</h2><p>Шлем, плита, пряжки и чашки не растягиваются вместе с тканью. Плечевые лямки имеют переходные веса. У нового снаряжения нет флагов выбранного теста растяжения после исправления наколенников.</p><p>Физика оставлена упрощённой: исходные 15 групп / 762 треугольника, без отдельного тела для каждой пряжки.</p></article><article class="card"><div class="tag warn">ОСТАЁТСЯ ДОВЕСТИ</div><h2>Не маскирую открытые вопросы</h2><ul><li>Контакт и движение защиты колена на сгибе 90° ещё не приняты.</li><li>Локальная деформация исходной одежды на крайних позах.</li><li>Конфликтующие записи VTA: AU12 и AU18.</li><li>Экспорт ременных flex из Blender в Source.</li><li>Финальная игровая сетка, LOD и тест GMod.</li></ul></article></section><div class="status"><strong>Что означает запекание в этой версии:</strong> настоящий UV-атлас и карты Base Color, tangent normal OpenGL, roughness, metallic. Это проба на детализированной геометрии, не финальный high-to-low bake. Основная инженерная сцена сохраняет отдельные детали и корректоры; атласная ветка — отдельный технический образец.</div>'
# Standalone embedded report.
parts=[];lis=False
for line in readme.splitlines():
 line=html.escape(line);line=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',line)
 if not line.strip():
  if lis:parts.append('</ul>');lis=False
  continue
 if line.startswith('- '):
  if not lis:parts.append('<ul>');lis=True
  parts.append('<li>'+line[2:]+'</li>');continue
 if lis:parts.append('</ul>');lis=False
 if line.startswith('## '):parts.append('<h2>'+line[3:]+'</h2>')
 elif line.startswith('# '):parts.append('<h1>'+line[2:]+'</h1>')
 else:parts.append('<p>'+line+'</p>')
if lis:parts.append('</ul>')
page+='<details><summary>Полный технический отчёт и ограничения</summary><div class="doc">'+''.join(parts)+'</div></details><footer>Сцены: human_engineering_v03.blend / human_atlas_proof_v03.blend<br>Отчёты: README.md / engineering_report.json / bake_report.json. Исходники, V01 и V02 сохранены.</footer></main><div class="modal" id="modal"><button id="close">Закрыть ✕</button><img id="large" alt="Крупный план"></div><script>'
page+='const images='+json.dumps({n:enc(O/(n+'.png')) for n,_,_ in views})+',views='+json.dumps(views,ensure_ascii=False)+''';let current='helmet_front';const $=id=>document.getElementById(id);function show(){$('tabs').innerHTML='';for(const v of views){let b=document.createElement('button');b.textContent=v[1];b.className=v[0]===current?'active':'';b.onclick=()=>{current=v[0];show()};$('tabs').appendChild(b)}$('shot').src=images[current];$('caption').textContent=views.find(v=>v[0]===current)[2]}$('stage').onclick=()=>{$('large').src=images[current];$('modal').classList.add('open')};$('close').onclick=()=>$('modal').classList.remove('open');document.addEventListener('keydown',e=>{if(e.key==='Escape')$('modal').classList.remove('open')});show();</script></html>'''
(O/'Preview.html').write_text(page);print('V03_PACKAGE_READY')
