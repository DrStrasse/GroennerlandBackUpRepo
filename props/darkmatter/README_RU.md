# ДМ-4 — исходники установки ядра на тёмной материи

Геометрия собирается кодом, а не JSON-спекой (установка процедурная: кольца,
пилоны, кабели и болты расставляются циклами).

* `art/` — 26 процедурных текстур + `art_manifest.json`
* `scripts/build_darkmatter_art.py` — генератор текстур (PIL + numpy)
* `scripts/build_darkmatter_core.py` — геометрия, QC/SMD, VMT/VTF, отчёт
* `scripts/build_props.py` — общие примитивы (box, cylinder, sphere, tube,
  lathe, frame) и писатели SMD/QC/VMT/VTF
* `scripts/render_smd_preview.py` — рендеры по SMD (Blender/Cycles)

## Пересборка

```bash
python3 scripts/build_darkmatter_art.py --out props/darkmatter/art
python3 scripts/build_darkmatter_core.py --out /tmp/dm --report /tmp/dm/report.json
cd /tmp/dm && zip -9 -r gr_darkmatter_core_v1.zip gr_darkmatter_core
```

## Состав

| Модель | Юниты | Треугольники |
|---|---|---|
| `dm_core_rig` | 551.6 × 507.2 × 675.1 | 80 156 |
| `dm_emitter_pod` | 159.8 × 86.4 × 284.6 | 3 712 |
| `dm_console_main` | 96.9 × 119.5 × 122.1 | 2 320 |
| `dm_console_side` | 88.9 × 111.6 × 112.1 | 2 284 |
| `dm_cable_run` | 96.3 × 32.0 × 5.7 | 460 |

26 материалов, 8 из них с `$selfillum`. Все модели `$staticprop`,
`$contents "solid"`, коллизия — бокс-халл.
