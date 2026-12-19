# ПРЕДПОКАЗ — gr_congress_props_v5

Рендеры Blender по тем же SMD, что лежат в паке, с настоящими текстурами из
`materials/models/gr/props/congress/`. Ничего не дорисовано.

**В v5:** нормали пишутся на вершину с усреднением соседних граней (порог 40°) —
цилиндры, точёные базы и головки микрофонов больше не гранёные, а прямые углы
остались острыми. Головка микрофона поворачивается в обойме: есть 0°, 40° и 60°
и для настольного, и для стоечного.

![Обзорный лист](sheet_all.png)

---

## Микрофоны: 0° / 40° / 60°

![Лист микрофонов](sheet_mics.png)

| | | |
|---|---|---|
| ![mic_desk](mic_desk_front.png) **mic_desk** — настольный, головка прямо, 47 см | ![mic_desk_40](mic_desk_40_front.png) **mic_desk_40** — наклон 40° | ![mic_desk_60](mic_desk_60_front.png) **mic_desk_60** — наклон 60° |
| ![mic_floor](mic_floor_front.png) **mic_floor** — стойка, головка прямо, 156 см | ![mic_floor_40](mic_floor_40_threequarter.png) **mic_floor_40** — наклон 40° | ![mic_floor_60](mic_floor_60_threequarter.png) **mic_floor_60** — наклон 60° |

Наклон — вокруг оси Y через шарнир: обойма с винтами, штанга и кабель стоят на
месте, поворачивается только головка.

| | | |
|---|---|---|
| ![головка](mic_desk_head.png) **головка настольного** — сетка капсюля гладкая | ![головка стойки](mic_floor_head.png) **головка стойки** — сетка, обойма, шарнир | ![база](mic_floor_base.png) **база стойки** — литая, три ноги |

## Флаги

![Лист флагов](sheet_flags.png)

| | |
|---|---|
| ![flag_desk](flag_desk_threequarter.png) **flag_desk** — 45 см: литая база, конусный шток с кольцами, фал, наконечник | ![flag_wall](flag_wall_threequarter.png) **flag_wall** — точёная штанга с наконечниками, кольца, L-кронштейны |
| ![flag_mast](flag_mast_threequarter.png) **flag_mast** — 6.2 м | ![пьедестал](flag_mast_base.png) **flag_mast** — пьедестал: литьё, 12 болтов, латунный стакан |

Точёные базы теперь гладкие: на `flag_desk_base` и `flag_mast_base` видно, что
профиль читается как поверхность вращения, а не как ступени.

| | |
|---|---|
| ![база настольного](flag_desk_base.png) **база flag_desk** — точёный профиль | ![flag_desk фронт](flag_desk_front.png) **flag_desk** — фронт |

## Транспаранты

| | |
|---|---|
| ![banner_wall](banner_wall_threequarter.png) **banner_wall** — 163 × 325 см | ![banner_wide](banner_wide_front.png) **banner_wide** — 508 × 127 см |

## Трибуна

![Лист трибуны](sheet_tribune.png)

| | |
|---|---|
| ![tribune](tribune_front.png) **tribune** — 213 × 172 × 122 см, 3 филёнки, карниз, пилястры | ![tribune 3/4](tribune_threequarter.png) **tribune** — 3/4 |

## Лозунг из букв

![demo_slogan фронт](demo_slogan_front.png)

![demo_slogan 3/4](demo_slogan_threequarter.png)

## Буквы, цифры, римские цифры — 50 моделей

![Алфавит](sheet_letters.png)

Полный набор: 33 заглавные русские буквы, 10 арабских цифр, 7 римских.
Высота 48 юнитов (122 см), толщина 6 юнитов (15 см), настоящая экструзия TTF.

---

**Пак:** [gr_congress_props_v5.zip](../../sources/props_2026-12-19/packs/gr_congress_props_v5.zip) · 1 369 238 байт · sha256 `4f71e1d3c94a452b…`
· 63 модели, 50 360 треугольников, 18 материалов. StudioMDL не запускался
(`"compiled": false`), геометрия проверена рендерами по тем же SMD.
