# Превью: установка ядра ДМ-4 (2026-12-19)

Рендеры Blender/Cycles по тем же SMD, что лежат в паке
(`gr_darkmatter_core_v6`), с текстурами из пака. StudioMDL не запускался.
Блум — пост-обработка рендера, в пак не входит.

| Файл | Что на нём |
|---|---|
| `sheet_all.png` | общий лист (установка + узлы) |
| `sheet_rig.png` | фронт за стеклом, 3/4 без стекла, макро ядра, корона |
| `sheet_parts.png` | палуба, лестница и балкон, пульты, терминал, излучатель, кабельная трасса |
| `rig_front.png`, `rig34_threequarter.png` | установка в бронестеклянной камере |
| `rigbare_threequarter.png` | та же установка без камеры (вариант `dm_core_rig`) |
| `rigcore_front.png` | макро: стекло, 5 слоёв сферы, разряды, клетка, кольца |
| `rigtop_front.png` | корона, сопло, подвесные излучатели |
| `rigdeck_front.png` | палуба: балкон с пультом, лотки с коробками, терминал у двери, баки |
| `rigdeck2_70.png` | палуба с другого азимута: маячки, баки, лотки, проход по кольцу |
| `rigstair_0.png` | лестница: площадка на углу палубы, шесть подъёмов, поручни по маршу |
| `detail_stair.png` | лестница крупно (геометрия вынесена из установки): ступени, тетивы, анкерные плиты |
| `detail_balcony.png` | балкон под пульт крупно: кронштейны, ноги на анкерах, ограждение, закладная |
| `console_front.png`, `console_threequarter.png` | `dm_console_main` — два ЭЛТ, приборы, лимб, рычаг, СТОП |
| `consoleside_threequarter.png` | `dm_console_side` — один экран |
| `terminal_front.png`, `terminal34_threequarter.png` | `dm_terminal` — стоечный пульт |
| `pod_threequarter.png` | `dm_emitter_pod` |
| `cablerun_threequarter.png` | `dm_cable_run` |
| `index.html` | та же страница в браузере |

Пак: `../../sources/darkmatter_2026-12-19/packs/gr_darkmatter_core_v6.zip` (v6 — новая планировка палубы)
Отчёт: `../../reports/DARKMATTER_CORE_2026-12-19_RU.md`
Дизайн-листы, по которым собиралась геометрия: `../../concept/`
Листы пересобираются: `python3 scripts/build_darkmatter_sheets.py`
Рендеры из готовой сборки: `LD_LIBRARY_PATH=/tmp/xstubs /tmp/bvenv/bin/python
scripts/render_darkmatter_previews.py --pack <сборка>/gr_darkmatter_core --out previews/darkmatter_2026-12-19`
