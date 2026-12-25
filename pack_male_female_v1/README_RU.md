# Единый пак: мужские и женские модели Groennerland

Один архив + сборщик, который сводит мужчин и женщин в **одно дерево `modelsrc`** для StudioMDL.

## Что в паке

* `male/modelsrc/` — мужские модели: `humans/male_04` (army/sec/orpo/fg, field/office/parade),
  `male_07`, `male_09`, `cyborgs/core` (parade/field/urban/winter/woodland). **В `male_04/army/field`
  уже новый ремень v7** (замкнутое кольцо, фурнитура на месте).
* `female/<модель>/field_helmet.smd`, `field_hair.smd` — женские шлемы и волосы для 10 моделей:
  01, 02, 03, 04, 06, 07, fang, hawke, rochelle, zoey.
* `build_pack.py` — собирает единое дерево и (по флагу) единый архив.
* `MANIFEST.json`, `SHA256SUMS.txt` — состав и контрольные суммы.

## Чего в паке НЕТ и почему

* **Женские тела/жилеты** (2,7 ГБ SMD, архив 390 МБ) в GitHub не влезают. Их берут из базы
  `civil-service-women-full-fix05` → накладывают V13 → затем головные уборы V14 (`headwear_v14/apply_v14.py`).
* **Наколенники и налокотники** — убраны по решению заказчика. Сборщик сам выкидывает
  `part_knee.smd` и `part_elbow.smd` из женского дерева. Не возвращать.

## Сборка

```bat
python build_pack.py --male male\modelsrc --female <путь к FIX05_V13 modelsrc> ^
       --hats_v14 <путь к headwear_v14> --out build --zip build.zip
```

На выходе `build/modelsrc` — копируй целиком в свою рабочую папку компиляции и запускай StudioMDL
по `model.qc` внутри каждой папки (как обычно).

## Проверка

* мужской комплект (8 азимутов): `previews/kit_male_v7/full_body.jpg`
* пояс крупно: `previews/kit_male_v7/waist.jpg`
* мужчины против женщин: `previews/field_fit_v2/men_vs_women.jpg`
* головные уборы V14 (приняты): `previews/headwear_v14/`
