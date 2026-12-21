# Исходники и пак: реакторный зал ДМ-4 (v8, 2026-12-19)

**Это переработка с нуля, не правка v6.** Установка `gr_darkmatter_core_v6`
(сфера r 74 в октагоне, высота 578) осталась в
[`sources/darkmatter_2026-12-19/`](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/arena/7fc2cdb4-groennerlandbackuprepo/sources/darkmatter_2026-12-19)
для истории. Новый пак v8 — кубический зал 1600 × 1600 × 1120 юнитов
(≈ 40 × 40 × 28 м) и сферическое ядро r 300 из **четырёх разных стёкол**.

| Файл | Что это |
|---|---|
| `packs/gr_darkmatter_reactor_v8.zip` | **актуальный** пак: `modelsrc/` (4 QC + 45 SMD: 37 деталей + `phys.smd` + `idle.smd`) и `materials/` (15 VMT + 28 VTF + 28 PNG) |
| `report.json` | полный отчёт сборки: габариты, треугольники, список деталей по частям |
| `MANIFEST.json` | ведомость пака: байты, sha256, число файлов, команды сборки |

`gr_darkmatter_reactor_v8.zip` — 6 992 658 байт, 120 файлов, 27 338 267 байт
распакованного, sha256 `9ef6a3ef2a0f4976e332dcf5de09da797a24ca786a2a5c427e6a9a98676f0154`.
StudioMDL не запускался (`"compiled": false`, `"game_executed": false`) —
геометрия и материалы проверены программным рендером по тем же SMD.

## Что в паке

| Модель | Треугольников | Что это |
|---|---|---|
| `dm_reactor_hall` | 10 840 | куб-зал: 64 кессона пола, 4 панельные стены с рёбрами, цоколь, фриз со световыми кессонами, балки перекрытия, потолочное кольцо r 420, 4 настенных щита с кабельными лотками, гермодверь 260 × 420 в стене +X |
| `dm_reactor_core` | 25 528 | сферическое ядро: 4 стеклянные оболочки (clear 300 / tint 262 / deep 232 / frosted-пояс) + плазма r 150, каркас 12 меридиан и 3 обруча, ступенчатый подиум r 520, 6 лап-захватов, корона на 6 лучей, 3 подвеса к потолку |
| `dm_reactor_gantry` | 22 552 | обход r 470…560 на z 560 (24 сектора с зазорами), ограждения, 4 мостика к стенам, лестница 2 × 35 ступеней вдоль стены −Y с площадкой-разворотом, 3 консоли лицом к ядру |
| `dm_reactor_console` | 544 | отдельный пульт оператора (тот же, что стоит на обходе) |

Итого 59 464 треугольника, 15 материалов.

## Материалы

Материалы собирает `scripts/dm_surface.py`: на каждый материал — albedo PNG →
VTF и normal-map (DirectX, зелёный канал перевёрнут), плюс VMT с полным набором
свойств. Проверка — `scripts/check_dm_materials.py`.

| Материал | Шейдер | Ключевое в VMT |
|---|---|---|
| `dm_glass_clear` | VertexLitGeneric | `$translucent 1`, `$nocull 1`, `$allowalphatocoverage 1`, `$bumpmap`, `$envmap env_cubemap`, `$phong 1` (boost 3.0, exponent 14), `$surfaceprop glass`; альфа 0.30 |
| `dm_glass_tint` | VertexLitGeneric | то же; альфа 0.42 |
| `dm_glass_deep` | VertexLitGeneric | то же; альфа 0.52 |
| `dm_glass_frost` | VertexLitGeneric | то же; альфа 0.46, матовый нормаль-шум |
| `dm_plasma` | VertexLitGeneric | `$additive 1`, `$nocull 1`, `$selfillum 1`, `$selfillumtint [1.9 2.3 2.6]`, без бампа |
| `dm_steel`, `dm_steel_dark`, `dm_brass`, `dm_copper`, `dm_ribbed` | VertexLitGeneric | `$bumpmap`, `$normalmapalphaenvmapmask 1`, `$phong 1`, `$envmap` |
| `dm_paint`, `dm_paint_dark`, `dm_paint_red`, `dm_concrete` | VertexLitGeneric | `$bumpmap`, `$phong`, слабый envmap |
| `dm_lamp` | VertexLitGeneric | `$selfillum 1` |

**Прозрачность — это альфа-канал текстуры.** Поэтому `check_dm_materials.py`
требует, чтобы базовая VTF стекла была в формате с альфой (RGBA8888 / ABGR8888 /
IA88 / ARGB8888 / BGRA8888 / DXT3 / DXT5). DXT1 без альфы означает «стекло —
серая стена», именно этот случай проверка и ловит.

`$mostlyopaque` в VMT не пишется никогда — это команда QC. Она стоит у пульта
и у обхода (там прозрачны только экраны консолей), и **не** стоит у ядра: у него
прозрачна вся внешняя оболочка, и `$mostlyopaque` превратил бы сферу в матовый шар.

## Сборка

```bash
python3 scripts/build_darkmatter_reactor.py --out /tmp/dmr --tex-size 256 --report /tmp/dmr/report.json
python3 scripts/check_dm_materials.py /tmp/dmr/gr_darkmatter_reactor
python3 scripts/render_dm_reactor_previews.py \
    --pack /tmp/dmr/gr_darkmatter_reactor/modelsrc/gr/props \
    --dir previews/darkmatter_reactor_2026-12-19
```

Превью: [`previews/darkmatter_reactor_2026-12-19/PREVIEW.md`](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/arena/7fc2cdb4-groennerlandbackuprepo/previews/darkmatter_reactor_2026-12-19/PREVIEW.md)
· отчёт: [`reports/DM_REACTOR_V8_RU.md`](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/arena/7fc2cdb4-groennerlandbackuprepo/reports/DM_REACTOR_V8_RU.md)

**Распакуйте v8 в новую папку** — если оставить рядом старые SMD из v6, в
`modelsrc/` окажутся две разные сферы с одинаковыми именами материалов.
