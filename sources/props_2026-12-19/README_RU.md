# Пропы Грённерланда — исходники, паки v7 и v8 (2026-12-21)

Здесь лежит всё, из чего собраны пак `gr_congress_props_v8` и предыдущий v7:
исходный логотип, референс зала съезда, готовые архивы и машинные отчёты.

| Файл | Что это |
|---|---|
| `packs/gr_congress_props_v8.zip` | **актуальный** пак: 56 моделей, 28 материалов, 93 864 треугольника, 13 882 457 байт, sha256 `4e30ccde87536e0fc30ef8a614129c815c74f393dfdd2ae5614f4996bc56229a` |
| `report_v8.json` | отчёт сборки v8: детали по материалам, треугольники, VTF |
| `packs/gr_congress_props_v7.zip` | предыдущая версия (шарнир микрофона), из неё в v8 перенесены микрофоны, трибуна, лозунг и алфавит |
| `report.json` | отчёт v7 |

Отчёт по v8: [`reports/CONGRESS_PROPS_V8_RU.md`](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/arena/7fc2cdb4-groennerlandbackuprepo/reports/CONGRESS_PROPS_V8_RU.md).
Сборка v8:

```bash
python3 scripts/build_congress_v8.py --out /tmp/cgv8 \
    --carry <распакованный v7>/gr_congress_props_v7/modelsrc/gr/props \
    --tex-size 256 --report /tmp/cgv8/report.json
python3 scripts/check_smd_materials.py /tmp/cgv8/gr_congress_props_v8/modelsrc
python3 scripts/render_props_v8.py --pack /tmp/cgv8/gr_congress_props_v8 \
    --dir previews/props_2026-12-19/v8
```

**Новое в v8.** Полотнища: волна, провис, бахрома, люверсы, кольца, кисти,
точёные древки — не «плоскость на палке». Символика: герб (шестерня, глобус,
меч с ромбическим клинком, лавровый венец, рым-болты), три степени награды,
колодка на три ленты, орденская звезда, кокарда, нагрудный знак, штандарт, вымпел.
Текстуры на ткани больше не «заплатка»: эмблема рисуется на прозрачном слое.
Превью сняты с настоящими текстурами (`scripts/render_smd_textured.py`).

**В v7 переделан шарнир микрофона.** В v6 на месте шарнира стояли барабан
(r 0.545) и шайба (r 0.625) — шире головки (r 0.58) и шире плеч обоймы. На
рендере впереди головки висел плоский диск, плечи уходили за него, латунный
воротник читался отдельным блином, а цапфы (r 0.19) были утоплены внутрь
барабана. В v7 барабан и шайба убраны; вместо них воротник-хомут на штоке
(r 0.42), два плеча (0.28 × 0.13 × 1.44, наклон 13.7°) со скруглёнными
головками r 0.30 на оси вращения (0,0,13.8 настольный, 0,0,56.63 стоечный),
круглые цапфы юбки головки (r 0.24), входящие между плечами, и латунные винты
оси на торцах плеч. Юбка (r 0.36 → 0.46) закрывает низ конуса. Наклоняется вся
головка: корпус + сетка + верхнее кольцо + купол (в `props.json` это детали
21–25 у настольного и 26–30 у стоечного).

**В v6 — наклон всей головки.** В v5 у `mic_floor_40` и `mic_floor_60`
поворачивалась только сетка с куполом: корпус оставался вертикальным, и модель
выглядела сломанной. Поворот идёт вокруг шарнира (перенос → поворот вокруг Y →
перенос), поэтому стойка, вилка, винты и кабель остаются на месте, а габарит не
разъезжается.

**В v5 — гладкие нормали.** В SMD пишутся нормали на вершину (усреднение соседних
граней, порог 40°) — то же, что «Shade Smooth» + «Auto Smooth 40°» в Blender:
цилиндры, точёные основания флагштоков и головки микрофонов не гранёные, а прямые
углы остались острыми. Варианты наклона 0° / 40° / 60°: `mic_desk`, `mic_desk_40`,
`mic_desk_60`, `mic_floor`, `mic_floor_40`, `mic_floor_60`.

В v4 исправлена ошибка компиляции «Too many materials used, max 64» (в v3 имя
материала писалось один раз на блок `triangles`, StudioMDL читает строки вершин
как имена материалов). Геометрия, UV и материалы не менялись — только текст SMD;
проверка — `scripts/check_smd_materials.py`.

В v3 переделаны флагштоки (точёные базы, штоки, наконечники, кольца, кронштейны,
пьедестал мачты) и трибуна (пилястры, три филёнки, карниз, поручень, гнёзда
под микрофоны, ступени). Микрофоны — из v2, полотнища и буквы — без изменений.

## Файлы

| Путь | Что это |
|---|---|
| `packs/gr_congress_props_v7.zip` | **актуальный** пак: `modelsrc/` (63 QC + 242 SMD) и `materials/` (18 VMT + VTF) |
| `packs/gr_congress_props_v6.zip` | предыдущая версия (шарнир-барабан, «плавающий диск»), оставлена для истории |
| `packs/gr_congress_props_v5.zip` | предыдущая версия (у напольного микрофона наклонялась только сетка), оставлена для истории |
| `packs/gr_congress_props_v4.zip` | предыдущая версия (формат SMD исправлен, без сглаживания), оставлена для истории |
| `packs/gr_congress_props_v3.zip` | старая версия — **не компилируется** (формат SMD), оставлена для истории |
| `art_src/groennerland_reich.jpg` | ваш логотип 700×1700 — источник всех текстуры флагов |
| `art_src/congress_hall_reference.jpg` | референс зала (трибуна, транспаранты) |
| `report.json` | полный отчёт сборки: габариты, треугольники, список букв с ширинами |
| `MANIFEST.json` | описание пака, sha256, команды пересборки |

## Пак

`gr_congress_props_v7.zip` — 1 435 531 байт, 432 файла, 19.7 МБ распакованного,
sha256 `1bcfb77ab731fd6f0349a4f9085ee5dfc3a6de57d8698957f8a068c80c864585`.

Внутри:

* 12 статических пропов — `flag_desk`, `flag_wall`, `flag_mast`, `banner_wall`,
  `banner_wide`, `tribune`, `mic_desk` / `mic_desk_40` / `mic_desk_60`,
  `mic_floor` / `mic_floor_40` / `mic_floor_60`;
* 50 моделей букв/цифр — 33 заглавные русские, 10 арабских, 7 римских;
* 1 демонстрационная растяжка `demo_slogan` («ДА ЗДРАВСТВУЕТ XII СЪЕЗД»);
* 18 материалов в общей папке `models/gr/props/congress/` (5 из них — новые материалы микрофонов).

Всего 63 модели, 53 804 треугольника. Все — `$staticprop` с `$contents "solid"` и бокс-халлом.
Компиляция StudioMDL в этом окружении не выполнялась (`"compiled": false`).

## Пересборка

```
python3 scripts/build_prop_art.py --out props/congress/art
python3 scripts/build_props.py --spec props/congress/props.json --out /tmp/out
LD_LIBRARY_PATH=/tmp/xstubs /tmp/bvenv/bin/python scripts/build_prop_letters.py \
        --out /tmp/out/gr_congress_props_v7 --height 48 --depth 6 --demo "ДА ЗДРАВСТВУЕТ XII СЪЕЗД"
python3 scripts/check_smd_materials.py /tmp/out/gr_congress_props_v7/modelsrc
python3 scripts/render_congress_mics_software.py \
        --pack /tmp/out/gr_congress_props_v7 --out previews/props_2026-12-19
```

`build_prop_letters.py` требует `bpy` (в этом окружении — `/tmp/bvenv/bin/python`
+ `LD_LIBRARY_PATH=/tmp/xstubs`). Превью микрофонов в v7 сняты без Blender —
`scripts/render_congress_mics_software.py` (только numpy + Pillow): в этой сессии
`bpy` был недоступен, а геометрию шарнира надо было проверять крупными планами.
Старый вариант — `scripts/render_congress_mics.py` (bpy).

Спецификация геометрии — `props/congress/props.json`, библиотека материалов —
`props/congress/materials.json`, подробное описание — `reports/PROPS_CONGRESS_2026-12-19_RU.md`, разбор шарнира v7 —
`reports/PROPS_CONGRESS_V7_MICS_RU.md`.
