# ПРЕДПОКАЗ — gr_congress_props_v4

Рендеры Blender по тем же SMD, что лежат в паке, с настоящими текстурами из
`materials/models/gr/props/congress/`. Ничего не дорисовано.

![Обзорный лист](sheet_all.png)

---

## Флаги (v3 — точёные штоки)

![Лист флагов](sheet_flags.png)

| | |
|---|---|
| ![flag_desk](flag_desk_threequarter.png) **flag_desk** — 45 см: литая база, конусный шток с кольцами, фал, наконечник | ![flag_wall](flag_wall_threequarter.png) **flag_wall** — 271 × 125 см: точёная штанга с наконечниками, кольца, L-кронштейны |
| ![flag_mast](flag_mast_threequarter.png) **flag_mast** — 6.2 м | ![flag_mast base](flag_mast_base.png) **flag_mast** — пьедестал: литьё, 12 болтов, латунный стакан |

## Транспаранты

| | |
|---|---|
| ![banner_wall](banner_wall_threequarter.png) **banner_wall** — 163 × 325 см | ![banner_wide](banner_wide_front.png) **banner_wide** — 508 × 127 см |

## Трибуна (v3 — детальная)

| | |
|---|---|
| ![tribune](tribune_front.png) **tribune** — 213 × 172 × 122 см, 3 филёнки, карниз, пилястры | ![tribune 3/4](tribune_threequarter.png) **tribune** — 3/4 |

## Микрофоны (новые, v2)

![Лист микрофонов](sheet_mics.png)

| | |
|---|---|
| ![mic_desk](mic_desk_threequarter.png) **mic_desk** — 47 см, литая база с кнопкой | ![mic_desk head](mic_desk_head.png) **mic_desk** — капсюль: сетка, купол, латунное кольцо, ярмо с винтами |
| ![mic_floor](mic_floor_threequarter.png) **mic_floor** — 156 см, три литые ноги | ![mic_floor head](mic_floor_head.png) **mic_floor** — капсюль, кабель на клипсах по штанге |

![mic_floor база](mic_floor_base.png)

## Лозунг из букв

![demo_slogan фронт](demo_slogan_front.png)

![demo_slogan 3/4](demo_slogan_threequarter.png)

## Буквы, цифры, римские цифры — 50 моделей

![Алфавит](sheet_letters.png)

Полный набор: 33 заглавные русские буквы, 10 арабских цифр, 7 римских.
Высота 48 юнитов (122 см), толщина 6 юнитов (15 см), настоящая экструзия TTF.

---

**v4 — исправлена компиляция.** В v1–v3 имя материала писалось один раз на весь блок
`triangles`, из-за чего StudioMDL читал строки вершин как имена материалов и падал с
`ERROR: Too many materials used, max 64`. Геометрия и UV не менялись, только текст SMD;
проверка — `scripts/check_smd_materials.py` (все 59 моделей ok).

**Пак:** [gr_congress_props_v4.zip](../../sources/props_2026-12-19/packs/gr_congress_props_v4.zip) · 1 188 381 байт · sha256 `f5952e8ee5dcc286…`
