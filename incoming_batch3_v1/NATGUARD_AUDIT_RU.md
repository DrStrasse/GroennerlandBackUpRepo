# Аудит полноты NatGuard после коммита `7996fbb`

Ранее в `incoming_natguard_v1/ANALYSIS_RU.md` и `INCOMPLETE_MISSING.txt` было указано, что QC NatGuard требуют **37 отсутствующих SMD**.
При сверке всего корня репозитория (включая самый первый коммит загрузки в `main` — **`7996fbb`**) установлено, что **10 из этих 37 файлов уже загружены пользователем в корень репозитория** и имеют идентичный 56-костный скелет `ValveBiped.*`.

> **Важно**: ни один файл `natguard_*.qc` и ни один файл в `incoming_natguard_v1/` не изменялись. Решение — догрузить оставшиеся 27 SMD или вычистить отсутствующие `$model` из QC — принимает пользователь.

## 1. Найдены в корне репозитория (коммит `7996fbb`) — 10 из 37

Рендеры без текстур: [`previews/incoming_batch3/batch3_natguard_found10.jpg`](../previews/incoming_batch3/batch3_natguard_found10.jpg)

| файл (в корне репозитория) | трисы | костей (исп.) | материалы | подходит к NatGuard (56 костей)? |
|---|---|---|---|---|
| `Military_acces_Glasses01_BMS.smd` | 300 | 56 (1) | `Military_accessories`, `marine_shades_glass` | да |
| `Military_acces_Glasses01_Skimask.smd` | 300 | 56 (1) | `Military_accessories`, `marine_shades_glass` | да |
| `Military_acces_Glasses02_BMS.smd` | 726 | 56 (1) | `Military_accessories`, `marine_shades_glass` | да |
| `Military_acces_Glasses02_Skimask.smd` | 726 | 56 (1) | `Military_accessories`, `marine_shades_glass` | да |
| `Military_access_Gasmask_BMS.smd` | 3 222 | 56 (1) | `Military_accessories`, `marine_shades_glass` | да |
| `Military_access_Gasmask_Skimask.smd` | 3 222 | 56 (1) | `Military_accessories`, `marine_shades_glass` | да |
| `Military_accessories_Beret_new.smd` | 668 | 56 (1) | `Military_accessories` | да |
| `Military_accessories_Cap.smd` | 668 | 56 (1) | `NationalGuardBody` | да |
| `Military_accessories_Gloves.smd` | 1 788 | 56 (34) | `Military_accessories` | да |
| `Military_accessories_holster.smd` | 108 | 56 (4) | `Military_accessories` | да |

## 2. Статус полноты по каждому QC NatGuard

| QC | требуется SMD | в `incoming_natguard_v1` | найдено в корне (`7996fbb`) | **реально не хватает** |
|---|---|---|---|---|
| `natguard_01.qc` | 27 | 2 | 7 | **18** |
| `natguard_02.qc` | 27 | 2 | 7 | **18** |
| `natguard_mopp_01.qc` | 7 | 2 | 2 (`Gloves`, `holster`) | **3** |
| `natguard_mopp_01_od.qc` | 7 | 2 | 2 (`Gloves`, `holster`) | **3** |

## 3. Реально отсутствующие SMD — ровно 27 файлов

### Тело, руки и разгрузка (13 файлов `Military_male_*`)
1. `Military_male_Body.smd`
2. `Military_male_Body_Mopp.smd`
3. `Military_male_Body_backpack01.smd`
4. `Military_male_Body_backpack01_utility_vest.smd`
5. `Military_male_Body_backpack01_vest.smd`
6. `Military_male_Body_backpack02.smd`
7. `Military_male_Body_backpack02_utility_vest.smd`
8. `Military_male_Body_backpack02_vest.smd`
9. `Military_male_Body_utility_vest.smd`
10. `Military_male_Body_vest.smd`
11. `Military_male_Hand.smd`
12. `Military_male_rolled_sleeves.smd`
13. `Military_male_sleeves.smd`

### Шлемы МИРАТ / MOPP (14 файлов `Militray_*` — именно с опечаткой `Militray` в текстах QC!)
14. `Militray_Body_Mopp_acces_Helmet01.smd`
15. `Militray_Body_Mopp_acces_Helmet02.smd`
16. `Militray_acces_Helmet01_Head_BMS.smd`
17. `Militray_acces_Helmet01_Head_Skimask.smd`
18. `Militray_acces_Helmet01_GogglesU_Head_BMS.smd`
19. `Militray_acces_Helmet01_GogglesU_Head_Skimask.smd`
20. `Militray_acces_Helmet01_GogglesD_Head_BMS.smd`
21. `Militray_acces_Helmet01_GogglesD_Head_Skimask.smd`
22. `Militray_acces_Helmet02_Head_BMS.smd`
23. `Militray_acces_Helmet02_Head_Skimask.smd`
24. `Militray_acces_Helmet02_GogglesU_Head_BMS.smd`
25. `Militray_acces_Helmet02_GogglesU_Head_Skimask.smd`
26. `Militray_acces_Helmet02_GogglesD_Head_BMS.smd`
27. `Militray_acces_Helmet02_GogglesD_Head_Skimask.smd`

*(Примечание: в исходных QC имена шлемов действительно написаны через `Militray_`, а не `Military_` — при дозагрузке файлов нужно либо сохранять это имя, либо править QC по правилам `USER_QC_RULES.md`.)*

## 4. Что осталось решить пользователю

* **Вариант А**: догрузить оставшиеся 27 SMD (особенно для `natguard_mopp_01` и `natguard_mopp_01_od` не хватает всего 3 файла: `Military_male_Body_Mopp.smd` и два шлема `Militray_Body_Mopp_acces_Helmet01/02.smd`).
* **Вариант Б**: дать команду вычистить отсутствующие `$model` из `natguard_*.qc` (строго по синтаксису `USER_QC_RULES.md`) и собрать то, что есть.
