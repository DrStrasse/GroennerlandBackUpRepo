# Пропы Грённерланда — исходники и пак (2026-12-19)

Здесь лежит всё, из чего собран пак `gr_congress_props_v1`: исходный логотип,
референс зала съезда, готовый архив и машинный отчёт.

## Файлы

| Путь | Что это |
|---|---|
| `packs/gr_congress_props_v1.zip` | готовый пак: `modelsrc/` (59 QC + SMD) и `materials/` (13 VMT + VTF) |
| `art_src/groennerland_reich.jpg` | ваш логотип 700×1700 — источник всех текстуры флагов |
| `art_src/congress_hall_reference.jpg` | референс зала (трибуна, транспаранты) |
| `report.json` | полный отчёт сборки: габариты, треугольники, список букв с ширинами |
| `MANIFEST.json` | описание пака, sha256, команды пересборки |

## Пак

`gr_congress_props_v1.zip` — 876 069 байт, 360 файлов, 12.5 МБ распакованного,
sha256 `8437d4d41696f57c6256d0e7e4dd25696894a1e2d06470481c8f55a47a14356d`.

Внутри:

* 8 статических пропов — `flag_desk`, `flag_wall`, `flag_mast`, `banner_wall`,
  `banner_wide`, `tribune`, `mic_desk`, `mic_floor`;
* 50 моделей букв/цифр — 33 заглавные русские, 10 арабских, 7 римских;
* 1 демонстрационная растяжка `demo_slogan` («ДА ЗДРАВСТВУЕТ XII СЪЕЗД»);
* 13 материалов в общей папке `models/gr/props/congress/`.

Все модели — `$staticprop` с `$contents "solid"` и бокс-халлом.
Компиляция StudioMDL в этом окружении не выполнялась (`"compiled": false`).

## Пересборка

```
python3 scripts/build_prop_art.py --out props/congress/art
python3 scripts/build_props.py --spec props/congress/props.json --out /tmp/out
python3 scripts/build_prop_letters.py --out /tmp/out/gr_congress_props_v1 \
        --height 48 --depth 6 --demo "ДА ЗДРАВСТВУЕТ XII СЪЕЗД"
```

Спецификация геометрии — `props/congress/props.json`, библиотека материалов —
`props/congress/materials.json`, подробное описание — `reports/PROPS_CONGRESS_2026-12-19_RU.md`.
