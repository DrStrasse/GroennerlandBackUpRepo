# ДМ-4 — исходники установки ядра на тёмной материи

Геометрия собирается кодом, а не JSON-спекой (установка процедурная: кольца,
пилоны, кабели, панели камеры и болты расставляются циклами).

* `art/` — 34 процедурных текстуры + `art_manifest.json`
* `scripts/build_darkmatter_art.py` — генератор текстур (PIL + numpy)
* `scripts/build_darkmatter_core.py` — геометрия, QC/SMD, VMT/VTF, отчёт
* `scripts/build_darkmatter_sheets.py` — контактные листы превью
* `scripts/build_props.py` — примитивы (box, cylinder, sphere, tube, lathe,
  frame; `sphere(uv_scale=...)`) и писатели SMD/QC/VMT/VTF
  (`vmt_text(..., alpha_mode="additive" | "translucent" | "alphatest")`)
* `scripts/render_smd_preview.py` — рендеры по SMD (Blender/Cycles) с блумом
* `concept/` в корне репозитория — 4 дизайн-листа (сгенерированы по
  референсам): установка, пульт, камера-октагон, стеклянная стена с
  переплётом

## Пак

`sources/darkmatter_2026-12-19/packs/gr_darkmatter_core_v6.zip` —
11 921 991 байт, 253 файл, sha256 `5799dad0db415a0b538ebae61cfe01b7897f82fe8338f6f688ec5b4e7d320932`.

## Планировка (v6)

Вся палуба пересобрана по правилам расстановки, а не «где влезло».

| Что | Ключ / место | Действие |
|---|---|---|
| Постановка предмета | `place(asm, az, r, face_inward)` | один вызов задаёт азимут, радиус и поворот; ассамблея строится в нуле и поворачивается до переноса — двойного вращения (`at=` + `.xf(rot=)`) больше нет |
| Лестница | `_landing()`, `stair()` | площадка на углу октагона, 6 подъёмов × 6, проступь 11, ширина 100, тетивы, поручни по маршу, анкерные плиты |
| Балкон оператора | `operator_platform()` | 220×160 за ограждением, 4 болтовых кронштейна + 2 ноги на плитах с анкерами, лоток под балконом, ввод в коробку на палубе |
| Зонирование | `TRAY_AZIMUTHS`, `SERVICE_R`, `CELL_CLEAR` | внутри 166 — камера (пусто), лотки 172…205 на 90/180/270, коробки на 221, баки ±110 на 206, маячки 65/155/245/325, проход 205…228 |
| Ограждение | `deck_railing()` | два проёма (лестница ±14.5°, балкон 268…312°), служебная труба разорвана с фланцами |

## Реализм поверхности (v5)

| Что | Ключ / место | Действие |
|---|---|---|
| Гладкие нормали | `--smooth-angle 40` | нормали на вершину, усреднение граней с углом < 40° (как Shade Smooth + Auto Smooth); `0` — плоско |
| Фаска на коробках | `CHAMFER` + обёртка `box()` в `build_darkmatter_core.py` | 45°, ширина ~5 % меньшего размера детали, 0.7…3.0 юнита; `None`/`0` — старые острые кубы |
| Рёбра клетки | `sphere_and_cage()` | труба 12 сегментов на 25 точках (было 7 / 19) |

Фаска реализована в `build_props.box(..., chamfer=c)`: 6 врезанных граней, 12 полос
по 45° и 8 угловых фасеток; направление обхода каждой грани проверяется по вектору
от центра бокса, поэтому «вывернутых» граней не бывает. Порог авто-сглаживания 40°
меньше угла фаски 45°, поэтому сама фаска остаётся острой и даёт блик по ребру.

## Проверка формата SMD

```
python3 scripts/check_smd_materials.py <out>/<pack>/modelsrc
```

StudioMDL читает имя материала перед **каждым** треугольником; скрипт проверяет это во
всех SMD и лимит в 64 материала на модель.

## Пересборка

```bash
python3 scripts/build_darkmatter_art.py --out props/darkmatter/art
python3 scripts/build_darkmatter_core.py --out /tmp/dm --report /tmp/dm/report.json --smooth-angle 40
python3 scripts/check_smd_materials.py /tmp/dm/gr_darkmatter_core/modelsrc
cd /tmp/dm && zip -9 -r gr_darkmatter_core_v6.zip gr_darkmatter_core
LD_LIBRARY_PATH=/tmp/xstubs /tmp/bvenv/bin/python scripts/render_darkmatter_previews.py \
        --pack /tmp/dm/gr_darkmatter_core --out previews/darkmatter_2026-12-19
python3 scripts/build_darkmatter_sheets.py
```

## Состав

| Модель | Юниты | Треугольники |
|---|---|---|
| `dm_core_rig` | 551.6 × 507.2 × 675.1 | 127 610 |
| `dm_core_rig_sealed` | 854.5 × 877.0 × 1210.3 | 136 210 (установка + камера) |
| `dm_emitter_pod` | 159.8 × 86.4 × 284.6 | 3 904 |
| `dm_console_main` | 101.9 × 133.5 × 147.4 | 6 920 |
| `dm_console_side` | 96.3 × 115.6 × 134.4 | 6 616 |
| `dm_terminal` | 67.8 × 53.1 × 89.4 | 2 392 |
| `dm_cable_run` | 96.3 × 32.0 × 5.7 | 588 |

34 материала, 13 из них с `$selfillum`. Аддитивные (`$additive` + `$nocull`):
`dm_plasma`, `dm_field`, `dm_arc`, `dm_spark`; полупрозрачные
(`$translucent` + `$nocull`): `dm_void`, `dm_armor_glass`.

## Две модели из одного modelsrc

`dm_core_rig_sealed.qc` лежит в той же папке, что `dm_core_rig.qc`, и
ссылается на те же SMD плюс на свои (стекло и рама). Поэтому в паке два
варианта установки: открытая и за бронестеклом — компилируются из одного
набора файлов.

```python
# геометрия камеры
def glass_cell(): ...        # CELL_R = 150, CELL_TOP = 468
# список пропов
{"name": "dm_core_rig", ..., "variants": [{"name": "dm_core_rig_sealed",
                                           "asm": glass_cell()}]}
```

## Ядро

```python
A.add("dm_core_hot", sphere(23.0, C, segments=32, rings=18, uv_scale=2.0))
A.add("dm_plasma",   sphere(SPH_R * 0.84, C, segments=48, rings=24, uv_scale=2.0))
A.add("dm_void",     sphere(SPH_R, C, segments=48, rings=24, uv_scale=2.0))
A.add("dm_field",    sphere(SPH_R + 8.0, C, segments=40, rings=20, uv_scale=2.0))
```

`SPH_R = 74`, центр `SPH_Z = 330`. Плюс `core_arcs(7)`, `core_lightning(11)`
и `core_motes(26)`.

**Важно:** у аддитивных текстур (`dm_plasma`, `dm_field`, `dm_arc`,
`dm_spark`) альфа в VTF ровно 255 — иначе сфера читается как прозрачный
пузырь и просвечивает станок за ней.
