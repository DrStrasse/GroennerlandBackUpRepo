# props/congress — источники пропов

Здесь только то, из чего собирается пак `gr_congress_props_v6`
(сам архив — `sources/props_2026-12-19/packs/`).

| Файл | Что это |
|---|---|
| `art/*.png` | текстуры: флаги, баннеры, гербовые панели, свотчи дерева/металла |
| `art/art_manifest.json` | откуда какая текстура нарезана (обрезки логотипа) |
| `materials.json` | библиотека материалов: 13 VMT-описаний (`surfaceprop`, `phong`, `nocull`, `max_size`) |
| `props.json` | вся геометрия пропов: примитивы, размеры в дюймах, материалы |

Геометрию строит `scripts/build_props.py` (боксы, пластины, цилиндры, профили-рамы,
волнистое полотно, сферы, swept-tube для кабелей и `lathe` — профиль вращения
для точёных баз, наконечников, колец и бандажей), буквы — `scripts/build_prop_letters.py`
(экструзия TTF через Blender).

Единицы — дюймы Source (1 юнит = 2.54 см), ось Z вверх, лицевая сторона +X.

## Сглаживание и наклон (ключи в `props.json`)

`build_props.py` пишет нормали на вершину: соседние грани усредняются, если угол
между ними меньше порога (по умолчанию 40°). Это аналог «Shade Smooth» +
«Auto Smooth» в Blender, поэтому прямые углы остаются острыми, а цилиндры,
точёные базы и головки микрофонов — гладкими.

| Ключ | Где | Смысл |
|---|---|---|
| `"smooth": false` | часть пропа | выключить сглаживание для этой части |
| `"smooth_angle": 60` | часть пропа | свой порог в градусах (по умолчанию 40) |
| `"tilt": true` | часть пропа | часть поворачивается вместе с головкой микрофона (в v6 — корпус, сетка, верхнее кольцо, купол и шарнирный барабан) |
| `"tilt_pivot": [x, y, z]` | проп | центр шарнира (настольный `z=13.6`, стойка `z=56.4`) |
| `"tilt_axis": "y"` | проп | ось наклона (по умолчанию Y) |
| `"tilt_variants": [{"suffix": "_40", "deg": 40}, …]` | проп | отдельные модели на каждый угол: `<имя><suffix>` |

Так собраны микрофоны: `mic_desk` (0°), `mic_desk_40`, `mic_desk_60`,
`mic_floor` (0°), `mic_floor_40`, `mic_floor_60` — обойма, штанга и кабель
не двигаются, поворачивается вся головка вокруг шарнирного барабана.

**Грабли v5:** набор `tilt` должен включать корпус головки (у стойки это
`gr_mic_body`, конус между шарниром и сеткой). Если пометить только сетку и купол,
повернётся лишь «колпак», а корпус останется вертикальным — сбоку это выглядит
сломанной моделью. Проверять надо кадром сбоку (`--view-offset 0`): при взгляде
вдоль оси Y наклон проецируется в ноль и не виден вообще.

Листы превью пересобираются: `python3 scripts/build_congress_sheets.py`.

Порядок пересборки:

```
python3 scripts/build_prop_art.py --out props/congress/art
python3 scripts/build_props.py --spec props/congress/props.json --out <out>
LD_LIBRARY_PATH=/tmp/xstubs /tmp/bvenv/bin/python scripts/build_prop_letters.py \
        --out <out>/gr_congress_props_v6 --height 48 --depth 6
python3 scripts/check_smd_materials.py <out>/gr_congress_props_v6/modelsrc
LD_LIBRARY_PATH=/tmp/xstubs /tmp/bvenv/bin/python scripts/render_congress_mics.py \
        --pack <out>/gr_congress_props_v6 --out previews/props_2026-12-19
```
