# Исходники и пак: реакторный зал ДМ-4 (v8.2, 2026-12-19)

**Это переработка с нуля, не правка v6.** Установка `gr_darkmatter_core_v6`
(сфера r 74 в октагоне, высота 578) осталась в
[`sources/darkmatter_2026-12-19/`](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/arena/7fc2cdb4-groennerlandbackuprepo/sources/darkmatter_2026-12-19)
для истории. Новый пак v8 — кубический зал 1600 × 1600 × 1120 юнитов
(≈ 40 × 40 × 28 м) и сферическое ядро r 300 из **четырёх разных стёкол**.

| Файл | Что это |
|---|---|
| `packs/gr_darkmatter_reactor_v8_2.zip` | **актуальный** пак: `modelsrc/` (5 QC + 47 SMD: 37 деталей по материалам + 5 `phys.smd` + 5 `idle.smd`) и `materials/` (15 VMT + 28 VTF + 28 PNG) |
| `packs/gr_darkmatter_reactor_v8_1.zip` | предыдущая версия (старый пульт-шкаф, кресла нет) — оставлена для истории |
| `packs/gr_darkmatter_reactor_v8.zip` | первая версия (два марша лестницы, консоли на обходе) |
| `report_v8_2.json` | отчёт актуальной сборки: габариты, треугольники, детали по частям |
| `report_v8_1.json`, `report.json` | отчёты предыдущих сборок |
| `MANIFEST.json` | ведомость паков: байты, sha256, число файлов, команды сборки |

`gr_darkmatter_reactor_v8_2.zip` — 7 023 400 байт, 123 файла, 28 796 780 байт
распакованного, sha256 `227a2bb24fe0c799f85e9d6d5523b7c00a96abf3fe8e75b036e1d7780eca6465`.
Отличия v8.2 от v8.1 — в [`reports/DM_REACTOR_V8_2_RU.md`](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/arena/7fc2cdb4-groennerlandbackuprepo/reports/DM_REACTOR_V8_2_RU.md).
StudioMDL не запускался (`"compiled": false`, `"game_executed": false`) —
геометрия и материалы проверены программным рендером по тем же SMD.

## Что в паке

| Модель | Треугольников | Что это |
|---|---|---|
| `dm_reactor_hall` | 11 192 | куб-зал: 64 кессона пола, 4 панельные стены с рёбрами, цоколь, фриз со световыми кессонами, балки перекрытия, потолочное кольцо r 420, 4 настенных щита с кабельными лотками, гермодверь 260 × 420 в стене +X |
| `dm_reactor_core` | 23 320 | сферическое ядро: 4 стеклянные оболочки (clear 300 / tint 262 / deep 232 / frosted-пояс) + плазма r 150, каркас 12 меридиан и 3 обруча, ступенчатый подиум r 520, 6 лап-захватов, корона на 6 лучей, 3 подвеса к потолку |
| `dm_reactor_gantry` | 20 896 | обход r 470…560 на z 560 (24 сектора с зазорами), поручни с проёмами на 4 мостика и на лестницу, 4 мостика к стенам, лестница — один марш 70 ступеней вдоль стены −Y (подъём 8 / проступь 10) |
| `dm_reactor_console` | 8 508 | **рабочее место оператора**: плита 284 × 96 см, цоколь, тумба с дверцей на петлях, столешница 76 см с бампером, клин с наклонной панелью 28.57°, утопленный экран 78.7 × 39.1 см в корпусе с козырьком, табло 4 × 3, четыре прибора со стрелками, клавишное поле 11 × 4, блок из двух ручек и рычага, аварийная кнопка `dm_lamp`, кабельный стояк с фланцем, кресло на пяти лучах с роликами |
| `dm_reactor_terminal` | 1 584 | **терминал доступа** (новый проп): плита на четырёх анкерах, стойка с рёбрами и поясом, голова-клин 22° с утопленным экраном в стальной рамке, три клавиши, считыватель карты, четыре индикатора, кабельный сальник и кабель в пол |

Итого 65 500 треугольников, 15 материалов. Геометрия зала, ядра, обхода и
лестницы не менялась — правки только в рабочем месте оператора и новый терминал.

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

`$mostlyopaque` в VMT не пишется никогда — это команда QC. Она стоит у рабочего
места оператора (прозрачен только экран), и **не** стоит у ядра: у него
прозрачна вся внешняя оболочка, и `$mostlyopaque` превратил бы сферу в матовый шар.

## Сборка

```bash
python3 scripts/build_darkmatter_reactor.py --out /tmp/dmr --tex-size 256 --report /tmp/dmr/report_v8_2.json
python3 scripts/check_dm_materials.py /tmp/dmr/gr_darkmatter_reactor
python3 scripts/render_dm_reactor_previews.py \
    --pack /tmp/dmr/gr_darkmatter_reactor/modelsrc/gr/props \
    --dir previews/darkmatter_reactor_2026-12-19
```

Превью: [`previews/darkmatter_reactor_2026-12-19/PREVIEW.md`](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/arena/7fc2cdb4-groennerlandbackuprepo/previews/darkmatter_reactor_2026-12-19/PREVIEW.md)
· отчёт: [`reports/DM_REACTOR_V8_2_RU.md`](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/arena/7fc2cdb4-groennerlandbackuprepo/reports/DM_REACTOR_V8_2_RU.md)

Проверка логики расстановки: `python3 scripts/audit_scene_logic.py --repeat 12`
(847 деталей, 0 нарушений; правила — [`docs/AUDIT_RULES_RU.md`](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/arena/7fc2cdb4-groennerlandbackuprepo/docs/AUDIT_RULES_RU.md)).

**Распакуйте пак в новую папку** — если оставить рядом старые SMD из v6, в
`modelsrc/` окажутся две разные сферы с одинаковыми именами материалов.
