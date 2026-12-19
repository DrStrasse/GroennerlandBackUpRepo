# Пропы Грённерланда — исходники и пак v2 (2026-12-19)

Здесь лежит всё, из чего собран пак `gr_congress_props_v2`: исходный логотип,
референс зала съезда, готовый архив и машинный отчёт.

В v2 переделаны только микрофоны (сетка капсюля, купол, ярмо, накатка, литые
базы, кабель). Остальные модели идентичны v1.

## Файлы

| Путь | Что это |
|---|---|
| `packs/gr_congress_props_v2.zip` | готовый пак: `modelsrc/` (59 QC + SMD) и `materials/` (18 VMT + VTF) |
| `art_src/groennerland_reich.jpg` | ваш логотип 700×1700 — источник всех текстуры флагов |
| `art_src/congress_hall_reference.jpg` | референс зала (трибуна, транспаранты) |
| `report.json` | полный отчёт сборки: габариты, треугольники, список букв с ширинами |
| `MANIFEST.json` | описание пака, sha256, команды пересборки |

## Пак

`gr_congress_props_v2.zip` — 931 435 байт, 381 файл, 13.8 МБ распакованного,
sha256 `485ee99d5e5fc34942dbdf63fbddffab69b248f6d8ed87646fc4906eea59e628`.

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
python3 scripts/build_prop_letters.py --out /tmp/out/gr_congress_props_v2 \
        --height 48 --depth 6 --demo "ДА ЗДРАВСТВУЕТ XII СЪЕЗД"
```

Спецификация геометрии — `props/congress/props.json`, библиотека материалов —
`props/congress/materials.json`, подробное описание — `reports/PROPS_CONGRESS_2026-12-19_RU.md`.
