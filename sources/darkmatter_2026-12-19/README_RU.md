# Исходники и пак: установка ядра ДМ-4 (2026-12-19)

| Файл | Что это |
|---|---|
| `packs/gr_darkmatter_core_v2.zip` | **актуальный** пак: `modelsrc/` (5 QC + 97 SMD) и `materials/` (32 VMT + VTF) |
| `packs/gr_darkmatter_core_v1.zip` | прошлая версия (однослойное ядро, 26 материалов) — оставлена для истории |
| `report.json` | полный отчёт сборки: габариты, треугольники, материалы, хеш пака |
| `MANIFEST.json` | краткая ведомость паков |

`gr_darkmatter_core_v2.zip` — 10 477 198 байт, 213 файлов, 59.1 МБ
распакованного, sha256
`fa75372ddc92aab1aa211d2791ff695526ff28a2a4fc28cb9b90874b8862f081`.

Что нового в v2: ядро стало слоистым — сингулярность `dm_core_hot` (r=23),
плазменная оболочка `dm_plasma` (r=62, `$additive`), оболочка тёмной материи
`dm_void` (r=74, `$translucent`, альфа до 0.62), поле сдерживания `dm_field`
(r=82, `$additive`, органические филаменты), 7 дуг разряда `dm_arc` и 26
мотыльков `dm_spark`. Текстур стало 32, треугольников — 94 830.

Пересборка:

```bash
python3 scripts/build_darkmatter_art.py --out props/darkmatter/art
python3 scripts/build_darkmatter_core.py --out /tmp/dm --report /tmp/dm/report.json
cd /tmp/dm && zip -9 -r gr_darkmatter_core_v2.zip gr_darkmatter_core
```

Внутри архива лежит `README_RU.txt` с описанием устройства установки,
списком материалов и инструкцией по компиляции в StudioMDL.
