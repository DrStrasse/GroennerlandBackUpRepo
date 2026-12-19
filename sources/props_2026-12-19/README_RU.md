# Пропы Грённерланда — исходники и пак v6 (2026-12-19)

Здесь лежит всё, из чего собран пак `gr_congress_props_v6`: исходный логотип,
референс зала съезда, готовый архив и машинный отчёт.

**В v6 исправлен наклон напольного микрофона.** В v5 у `mic_floor_40` и
`mic_floor_60` поворачивалась только сетка с куполом: корпус (конус между шарниром
и сеткой) оставался вертикальным, и модель выглядела сломанной. Теперь наклоняется
вся головка — корпус + сетка + верхнее кольцо + купол (в `props.json` это детали
17–20 у настольного и 23–26 у стоечного). Поворот идёт вокруг шарнира
(перенос → поворот вокруг Y → перенос), поэтому стойка, обойма, винты и кабель
остаются на месте, а габарит не разъезжается. На оси вращения добавлен шарнирный
барабан (цилиндр по Y, 28 сегментов, `gr_mic_steel`) — он закрывает щель между
головкой и обоймой на любом угле.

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
| `packs/gr_congress_props_v6.zip` | **актуальный** пак: `modelsrc/` (63 QC + 242 SMD) и `materials/` (18 VMT + VTF) |
| `packs/gr_congress_props_v5.zip` | предыдущая версия (у напольного микрофона наклонялась только сетка), оставлена для истории |
| `packs/gr_congress_props_v4.zip` | предыдущая версия (формат SMD исправлен, без сглаживания), оставлена для истории |
| `packs/gr_congress_props_v3.zip` | старая версия — **не компилируется** (формат SMD), оставлена для истории |
| `art_src/groennerland_reich.jpg` | ваш логотип 700×1700 — источник всех текстуры флагов |
| `art_src/congress_hall_reference.jpg` | референс зала (трибуна, транспаранты) |
| `report.json` | полный отчёт сборки: габариты, треугольники, список букв с ширинами |
| `MANIFEST.json` | описание пака, sha256, команды пересборки |

## Пак

`gr_congress_props_v6.zip` — 1 379 252 байта, 432 файла, 19.2 МБ распакованного,
sha256 `a043f7c59e8f31b3936c4e8b1a6bc951c25fc5ee8ad46b201fa2ee1794955bf9`.

Внутри:

* 12 статических пропов — `flag_desk`, `flag_wall`, `flag_mast`, `banner_wall`,
  `banner_wide`, `tribune`, `mic_desk` / `mic_desk_40` / `mic_desk_60`,
  `mic_floor` / `mic_floor_40` / `mic_floor_60`;
* 50 моделей букв/цифр — 33 заглавные русские, 10 арабских, 7 римских;
* 1 демонстрационная растяжка `demo_slogan` («ДА ЗДРАВСТВУЕТ XII СЪЕЗД»);
* 18 материалов в общей папке `models/gr/props/congress/` (5 из них — новые материалы микрофонов).

Всего 63 модели, 51 032 треугольников. Все — `$staticprop` с `$contents "solid"` и бокс-халлом.
Компиляция StudioMDL в этом окружении не выполнялась (`"compiled": false`).

## Пересборка

```
python3 scripts/build_prop_art.py --out props/congress/art
python3 scripts/build_props.py --spec props/congress/props.json --out /tmp/out
python3 scripts/build_prop_letters.py --out /tmp/out/gr_congress_props_v6 \
        --height 48 --depth 6 --demo "ДА ЗДРАВСТВУЕТ XII СЪЕЗД"
LD_LIBRARY_PATH=/tmp/xstubs /tmp/bvenv/bin/python scripts/build_prop_letters.py \
        --out /tmp/out/gr_congress_props_v6 --height 48 --depth 6 --demo "ДА ЗДРАВСТВУЕТ XII СЪЕЗД"
python3 scripts/check_smd_materials.py /tmp/out/gr_congress_props_v6/modelsrc
```

`build_prop_letters.py` и рендеры требуют `bpy` (в этом окружении —
`/tmp/bvenv/bin/python` + `LD_LIBRARY_PATH=/tmp/xstubs`). Превью микрофонов
перерисовываются из готовой сборки: `scripts/render_congress_mics.py`.

Спецификация геометрии — `props/congress/props.json`, библиотека материалов —
`props/congress/materials.json`, подробное описание — `reports/PROPS_CONGRESS_2026-12-19_RU.md`.
