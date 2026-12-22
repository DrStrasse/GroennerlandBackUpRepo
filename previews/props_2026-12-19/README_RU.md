# Превью: пропы съезда (v6/v7, v8 и v9)

Рендеры по тем же SMD, которые лежат в паке, с настоящими текстурами из
`materials/models/gr/props/congress/` (не палитрой): свой растеризатор
`scripts/render_smd_textured.py` (z-буфер, UV из SMD, билинейная выборка PNG),
кадры собирает `scripts/render_props_v8.py`. Blender здесь не используется.

## Предпоказ (открывается в браузере на GitHub)

**v9 (ревизия 4):** `PREVIEW_V9.md` — трибуна переделана: без ступеней, корпус
71 см в глубину, пюпитр-клин 15°, полка под микрофоны. Кадры в `v9/`, лист —
`v9/sheet_tribune_v9.png`.

**v8 (ревизия 2):** `PREVIEW_V8.md` — полотнища (в том числе флаг на
перекладине), символика (в том числе герб на панели), награды, штандарт, вымпел,
микрофоны: 58 моделей, 47 кадров. Кадры лежат в `v8/`, сняты с настоящими текстурами
(`scripts/render_props_v8.py` + `scripts/render_smd_textured.py`).
Листы v8: `v8/sheet_flags_v8.png`, `v8/sheet_heraldry_v8.png`, `v8/sheet_mics_v8.png`.

`PREVIEW.md` — галерея v6/v7 с картинками прямо в браузере.
`sheet_all.png` — один большой лист со старым паком.

## Обзорные листы

| Файл | Что показано |
|---|---|
| `sheet_flags.png` | `flag_desk`, `flag_wall`, `flag_mast` — точёные штоки и гладкие базы |
| `sheet_banners.png` | `banner_wall` и `banner_wide` (3/4 и фронт) |
| `sheet_mics.png` | микрофоны 0° / 40° / 60° (настольный и стойка) + макро головок в трёх углах |
| `sheet_tribune.png` | `tribune` v9 (лицо, 3/4, профиль, тыл) |
| `sheet_letters.png` | весь набор: 33 буквы, 10 цифр, 7 римских — как они выглядят в игре |

## Демонстрация

* `mic_floor_head_front.png`, `mic_floor_40_head_front.png`, `mic_floor_60_head_front.png` —
  кроп по головке стойки в трёх углах: видно, что наклоняется вся головка
  (корпус + сетка + купол), а не только сетка;
* `mic_desk_head_front.png`, `mic_desk_40_head_front.png`, `mic_desk_60_head_front.png` —
  то же для настольного;
* `mic_desk_front.png`, `mic_desk_40_front.png`, `mic_desk_60_front.png` и
  `mic_floor_front.png`, `mic_floor_40_front.png`, `mic_floor_60_front.png` — модели
  целиком в трёх углах (наклон виден, но слабее: кадр по всей стойке);
* `flag_desk_base.png`, `flag_mast_base.png` — точёные базы после сглаживания;
* `demo_slogan_front.png` — растяжка «ДА ЗДРАВСТВУЕТ XII СЪЕЗД», вид спереди;
* `demo_slogan_threequarter.png` — она же в 3/4 (видно толщину букв и тени).

Камера у микрофонов стоит сбоку (offset 0): наклон идёт вокруг оси Y, и если
смотреть вдоль оси шарнира, наклон проецируется в ноль — кажется, что его нет.

## Отдельные модели

`<имя>_front.png` и `<имя>_threequarter.png` для каждого пропа:
`flag_desk`, `flag_wall`, `flag_mast`, `banner_wall`, `banner_wide`,
`tribune`, `mic_desk`, `mic_floor`.

Макро: `mic_desk_head_front.png`, `mic_floor_head_front.png`, `mic_floor_base_front.png`, `flag_mast_base.png` (пьедестал мачты),
плюс `*_40_head_front.png` / `*_60_head_front.png` — головки под наклоном.

Перерисовать именно микрофоны из свежей сборки:
`LD_LIBRARY_PATH=/tmp/xstubs /tmp/bvenv/bin/python scripts/render_congress_mics.py --pack <сборка>/gr_congress_props_v6 --out previews/props_2026-12-19`

Все пропы лицевой стороной в +X, поэтому «фронт» = вид со стороны +X.
