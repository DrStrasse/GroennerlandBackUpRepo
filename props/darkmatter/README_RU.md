# ДМ-4 — исходники установки ядра на тёмной материи

Геометрия собирается кодом, а не JSON-спекой (установка процедурная: кольца,
пилоны, кабели и болты расставляются циклами).

* `art/` — 32 процедурных текстуры + `art_manifest.json`
* `scripts/build_darkmatter_art.py` — генератор текстур (PIL + numpy)
* `scripts/build_darkmatter_core.py` — геометрия, QC/SMD, VMT/VTF, отчёт
* `scripts/build_darkmatter_sheets.py` — контактные листы превью
* `scripts/build_props.py` — общие примитивы (box, cylinder, sphere, tube,
  lathe, frame; у `sphere` есть `uv_scale`) и писатели SMD/QC/VMT/VTF
  (`vmt_text(..., alpha_mode="additive" | "translucent" | "alphatest")`)
* `scripts/render_smd_preview.py` — рендеры по SMD (Blender/Cycles) с блумом

## Пересборка

```bash
python3 scripts/build_darkmatter_art.py --out props/darkmatter/art
python3 scripts/build_darkmatter_core.py --out /tmp/dm --report /tmp/dm/report.json
cd /tmp/dm && zip -9 -r gr_darkmatter_core_v2.zip gr_darkmatter_core
python3 scripts/build_darkmatter_sheets.py
```

## Состав

| Модель | Юниты | Треугольники |
|---|---|---|
| `dm_core_rig` | 551.6 × 507.2 × 675.1 | 86 054 |
| `dm_emitter_pod` | 159.8 × 86.4 × 284.6 | 3 712 |
| `dm_console_main` | 96.9 × 119.5 × 122.1 | 2 320 |
| `dm_console_side` | 88.9 × 111.6 × 112.1 | 2 284 |
| `dm_cable_run` | 96.3 × 32.0 × 5.7 | 460 |

32 материала, 13 из них с `$selfillum`. Аддитивные (`$additive` + `$nocull`):
`dm_plasma`, `dm_field`, `dm_arc`, `dm_spark`; полупрозрачный
(`$translucent` + `$nocull`): `dm_void`. Все модели `$staticprop`,
`$contents "solid"`, коллизия — бокс-халл.

## Ядро

```python
A.add("dm_core_hot", sphere(23.0, C, segments=32, rings=18, uv_scale=2.0))
A.add("dm_plasma",   sphere(SPH_R * 0.84, C, segments=48, rings=24, uv_scale=2.0))
A.add("dm_void",     sphere(SPH_R, C, segments=48, rings=24, uv_scale=2.0))
A.add("dm_field",    sphere(SPH_R + 8.0, C, segments=40, rings=20, uv_scale=2.0))
```

`SPH_R = 74`, центр `SPH_Z = 330`. Плюс `core_arcs(7, r=SPH_R+4)` и
`core_motes(26)`.

**Важно:** у аддитивных текстур (`dm_plasma`, `dm_field`, `dm_arc`,
`dm_spark`) альфа в VTF ровно 255 — иначе сфера читается как прозрачный
пузырь и просвечивает станок за ней.
