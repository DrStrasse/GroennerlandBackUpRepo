# props/congress — источники пропов

Здесь только то, из чего собирается пак `gr_congress_props_v3`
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

Порядок пересборки:

```
python3 scripts/build_prop_art.py --out props/congress/art
python3 scripts/build_props.py --spec props/congress/props.json --out <out>
python3 scripts/build_prop_letters.py --out <out>/gr_congress_props_v3 --height 48 --depth 6
```
