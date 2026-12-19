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

`sources/darkmatter_2026-12-19/packs/gr_darkmatter_core_v4.zip` —
11 585 321 байт, 251 файл, sha256
`13a73cd7852f28daa078ad0af4da617e44a6faf24fa3b7d08f9450a34dfcf2a8`.

## Проверка формата SMD

```
python3 scripts/check_smd_materials.py <out>/<pack>/modelsrc
```

StudioMDL читает имя материала перед **каждым** треугольником; скрипт проверяет это во
всех SMD и лимит в 64 материала на модель.

## Пересборка

```bash
python3 scripts/build_darkmatter_art.py --out props/darkmatter/art
python3 scripts/build_darkmatter_core.py --out /tmp/dm --report /tmp/dm/report.json
cd /tmp/dm && zip -9 -r gr_darkmatter_core_v4.zip gr_darkmatter_core
python3 scripts/build_darkmatter_sheets.py
```

## Состав

| Модель | Юниты | Треугольники |
|---|---|---|
| `dm_core_rig` | 551.6 × 507.2 × 675.1 | 108 938 |
| `dm_core_rig_sealed` | 854.5 × 877.0 × 1210.3 | 113 986 (установка + камера) |
| `dm_emitter_pod` | 159.8 × 86.4 × 284.6 | 3 712 |
| `dm_console_main` | 101.9 × 133.5 × 147.4 | 5 832 |
| `dm_console_side` | 96.3 × 115.6 × 134.4 | 5 656 |
| `dm_terminal` | 67.8 × 53.1 × 89.4 | 2 072 |
| `dm_cable_run` | 96.3 × 32.0 × 5.7 | 460 |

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
