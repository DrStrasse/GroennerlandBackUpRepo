# Исходники и пак: установка ядра ДМ-4 (2026-12-19)

| Файл | Что это |
|---|---|
| `packs/gr_darkmatter_core_v1.zip` | готовый пак: `modelsrc/` (5 QC + 79 SMD-групп) и `materials/` (26 VMT + VTF) |
| `report.json` | полный отчёт сборки: габариты, треугольники, материалы, хеш пака |
| `MANIFEST.json` | краткая ведомость пака |

`gr_darkmatter_core_v1.zip` — 6 059 973 байт, 189 файлов, 43.6 МБ
распакованного, sha256
`6449d1c613063f3b171855a8a6cbf5c4940b6f85f3665dbd1b3541414846716d`.

Пересборка:

```bash
python3 scripts/build_darkmatter_art.py --out props/darkmatter/art
python3 scripts/build_darkmatter_core.py --out /tmp/dm --report /tmp/dm/report.json
cd /tmp/dm && zip -9 -r gr_darkmatter_core_v1.zip gr_darkmatter_core
```

Внутри архива лежит `README_RU.txt` с описанием устройства установки,
списком материалов и инструкцией по компиляции в StudioMDL.
