# Рендеры моделей из частей: field_sets_v1 и headwear_refit_v1

Источник правок: ветка `arena/076a604c-groennerlandbackuprepo`, коммит `37644c08`.
Это свой программный рендер SMD в позе покоя, не StudioMDL и не игра. Текстуры (Git LFS) не использованы, **цвета условные**.

## Главное

1. **headwear_refit_v1 ухудшает посадку, ставить его целиком нельзя.** У женщин с отдельными волосами уборы `_hair` пробиты волосами, у части персонажей `hat_peaked` пробит черепом. См. [female_04](compare_female_04.jpg), [female_01](compare_female_01.jpg), [hawke](compare_female_hawke.jpg).
2. **У Hawke уборы `_hair` пробиты и в V13** (peaked 30%, cap 73%); в V12 чисто.
3. **Наколенники:** ремни отходят от ноги у женщин и у male_07/09; плотно сидят на male_04.
4. **Налокотники** мелкие, ремешок не облегает рукав.
5. **Шлем с родными волосами** (Hair 0) у ряда персонажей пробит волосами: [проверка](check_helmet_with_native_hair.jpg). У female_03 виден прокол на лбу и без волос.
6. **`field_cap` у женщин** взят из refit (без волос): при отдельных волосах их придётся выключить.
7. У male_07/09 тело из `compile/v16` (fg/parade) уже содержит фуражку. На рендерах она вырезана; в игре она пересечётся со шлемом, если брать это тело.

## Пробитие уборов, %

Доля силуэта убора, где сквозь него видны кожа или волосы (4 вида: сверху, спереди, с боков). Формат: V12 / V13 / refit. У беретов около 3–4% есть во всех версиях.

| персонаж | peaked | cap | beret | peaked_hair | cap_hair | beret_hair |
|---|---|---|---|---|---|---|
| female_01 | 2 / 0 / **7** | 0 / 0 / **0** | 5 / 3 / **5** | 1 / 0 / **24** | 0 / 0 / **80** | 4 / 4 / **33** |
| female_02 | 0 / 0 / **3** | 0 / 0 / **1** | 4 / 4 / **6** | 0 / 0 / **14** | 0 / 0 / **55** | 4 / 4 / **33** |
| female_03 | 0 / 0 / **0** | 0 / 0 / **0** | 4 / 4 / **6** | 0 / 0 / **23** | 0 / 0 / **60** | 4 / 4 / **33** |
| female_04 | 0 / 0 / **19** | 0 / 0 / **0** | 4 / 4 / **4** | 0 / 0 / **12** | 0 / 0 / **51** | 4 / 4 / **30** |
| female_06 | 0 / 0 / **9** | 0 / 0 / **0** | 4 / 4 / **5** | 0 / 0 / **9** | 0 / 0 / **0** | 4 / 4 / **5** |
| female_07 | 0 / 0 / **1** | 0 / 0 / **0** | 4 / 3 / **1** | 0 / 0 / **1** | 0 / 0 / **0** | 4 / 3 / **1** |
| female_fang | 0 / 0 / **8** | 0 / 0 / **0** | 4 / 4 / **5** | 0 / 0 / **34** | 0 / 2 / **80** | 5 / 4 / **71** |
| female_hawke | 0 / 0 / **0** | 0 / 0 / **0** | 2 / 2 / **3** | 0 / 30 / **33** | 0 / 73 / **32** | 5 / 5 / **41** |
| female_rochelle | 0 / 0 / **0** | 0 / 0 / **0** | 4 / 4 / **5** | 0 / 0 / **0** | 0 / 0 / **0** | 4 / 4 / **5** |
| female_zoey | 0 / 0 / **7** | 0 / 0 / **0** | 4 / 4 / **4** | 0 / 0 / **7** | 0 / 0 / **0** | 4 / 4 / **4** |

## Полевые наборы

### female_01
![female_01](field_female_01.jpg)

### female_02
![female_02](field_female_02.jpg)

### female_03
![female_03](field_female_03.jpg)

### female_04
![female_04](field_female_04.jpg)

### female_06
![female_06](field_female_06.jpg)

### female_07
![female_07](field_female_07.jpg)

### female_fang
![female_fang](field_female_fang.jpg)

### female_hawke
![female_hawke](field_female_hawke.jpg)

### female_rochelle
![female_rochelle](field_female_rochelle.jpg)

### female_zoey
![female_zoey](field_female_zoey.jpg)

### male_04
![male_04](field_male_04.jpg)

### male_07
![male_07](field_male_07.jpg)

### male_09
![male_09](field_male_09.jpg)

## Уборы refit v1 по персонажам

- [female_01](headwear_female_01.jpg)
- [female_02](headwear_female_02.jpg)
- [female_03](headwear_female_03.jpg)
- [female_04](headwear_female_04.jpg)
- [female_06](headwear_female_06.jpg)
- [female_07](headwear_female_07.jpg)
- [female_fang](headwear_female_fang.jpg)
- [female_hawke](headwear_female_hawke.jpg)
- [female_rochelle](headwear_female_rochelle.jpg)
- [female_zoey](headwear_female_zoey.jpg)

## Что показано

- Из полевых наборов показана копия `army`. Геометрия копий ведомств совпадает (сравнены вершины fg/army/gestapo/komitet/orpo для уборов и все отделы для наборов), различаются материалы. Партийные уборы отдельно не рендерились.
- Женщины: V12 `source_current`; волосы под уборами из патча V13. Мужчины: тела из `compile/v16`.
- [Опись файлов всех веток](FILES_ALL_BRANCHES.md).

Скрипт: `scripts/render_split_parts.py` (нужны numpy, numba, pillow и распакованные исходники, см. его описание).
