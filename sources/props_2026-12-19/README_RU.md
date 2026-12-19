# Пропы Грённерланда — исходники и пак v4 (2026-12-19)

Здесь лежит всё, из чего собран пак `gr_congress_props_v4`: исходный логотип,
референс зала съезда, готовый архив и машинный отчёт.

В v4 исправлена ошибка компиляции «Too many materials used, max 64» (в v3 имя
материала писалось один раз на блок `triangles`, StudioMDL читает строки вершин
как имена материалов). Геометрия, UV и материалы не менялись — только текст SMD;
проверка — `scripts/check_smd_materials.py`.

В v3 переделаны флагштоки (точёные базы, штоки, наконечники, кольца, кронштейны,
пьедестал мачты) и трибуна (пилястры, три филёнки, карниз, поручень, гнёзда
под микрофоны, ступени). Микрофоны — из v2, полотнища и буквы — без изменений.

## Файлы

| Путь | Что это |
|---|---|
| `packs/gr_congress_props_v4.zip` | **актуальный** пак: `modelsrc/` (59 QC + 210 SMD) и `materials/` (18 VMT + VTF) |
| `packs/gr_congress_props_v3.zip` | прошлая версия — **не компилируется** (формат SMD), оставлена для истории |
| `art_src/groennerland_reich.jpg` | ваш логотип 700×1700 — источник всех текстуры флагов |
| `art_src/congress_hall_reference.jpg` | референс зала (трибуна, транспаранты) |
| `report.json` | полный отчёт сборки: габариты, треугольники, список букв с ширинами |
| `MANIFEST.json` | описание пака, sha256, команды пересборки |

## Пак

`gr_congress_props_v4.zip` — 1 188 381 байт, 392 файла, 16.3 МБ распакованного,
sha256 `f5952e8ee5dcc28663e52a4b0a0e7fe4edf05bd96f547e0d28ea61f1dff20d4c`.

Внутри:

* 8 статических пропов — `flag_desk`, `flag_wall`, `flag_mast`, `banner_wall`,
  `banner_wide`, `tribune`, `mic_desk`, `mic_floor`;
* 50 моделей букв/цифр — 33 заглавные русские, 10 арабских, 7 римских;
* 1 демонстрационная растяжка `demo_slogan` («ДА ЗДРАВСТВУЕТ XII СЪЕЗД»);
* 18 материалов в общей папке `models/gr/props/congress/` (5 из них — новые материалы микрофонов).

Все модели — `$staticprop` с `$contents "solid"` и бокс-халлом.
Компиляция StudioMDL в этом окружении не выполнялась (`"compiled": false`).

## Пересборка

```
python3 scripts/build_prop_art.py --out props/congress/art
python3 scripts/build_props.py --spec props/congress/props.json --out /tmp/out
python3 scripts/build_prop_letters.py --out /tmp/out/gr_congress_props_v4 \
        --height 48 --depth 6 --demo "ДА ЗДРАВСТВУЕТ XII СЪЕЗД"
```

Спецификация геометрии — `props/congress/props.json`, библиотека материалов —
`props/congress/materials.json`, подробное описание — `reports/PROPS_CONGRESS_2026-12-19_RU.md`.
