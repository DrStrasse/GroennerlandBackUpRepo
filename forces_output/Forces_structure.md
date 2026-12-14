# Грённерланд — разбор ORPO, армии и CWTC

Исходный дизайн и геометрия не менялись. Все рендеры получены из реальной SMD-геометрии в Blender 4.5.9 LTS.

## Сводка

| Набор | Моделей | Мешей всего (с альтернативами) | Костей в модели | Bodygroup в модели | Семейств скинов QC |
|---|---:|---:|---:|---:|---:|
| OrdnungPolizei | 4 | 60 | 58 | 10 | 0 |
| Регулярная армия | 4 | 99 | 58 | 9 | 4 |
| CWTC SuperSoldier | 1 | 14 | 75 | 7 | 2 |

## OrdnungPolizei

Рабочая сцена: [orpo_workbench.blend](https://drive.google.com/file/d/1Te77BlTzGrGvv1ndDj1rmHMTSda5Ipce/view)

### Варианты bodygroup (первая модель)

| Группа | SMD-варианты |
|---|---|
| Body | `ordnungpolizeibody.smd` |
| Badge | пусто; `ordnungpolizei_badge.smd` |
| Hats | пусто; `male_04_ordpol_helmet.smd`; `male_04_hat_eric.smd`; `male_04_beret.smd` |
| Visor | пусто; `visorup.smd`; `visordown.smd` |
| Bodycam | пусто; `bodycam.smd` |
| Armband | пусто; `mp_armband.smd` |
| ArmorUndVest | пусто; `armor.smd` |
| Hands | `hand_white.smd`; `hand_glove.smd` |
| Belt | пусто; `officer_belt.smd` |
| Pistol Holster | пусто; `officer_holster.smd` |

### Модели

| ID | Мешей | Костей | Треугольников суммарно с альтернативами |
|---|---:|---:|---:|
| orpo_male_04 | 15 | 58 | 25047 |
| orpo_male_07 | 15 | 58 | 25004 |
| orpo_male_08 | 15 | 58 | 25358 |
| orpo_male_09 | 15 | 58 | 25153 |

### Неполные материалы

`citizen_sheet`. Отсутствующие VMT оставлены с нейтральным Blender-материалом; авторская текстура не выдумывалась.

## Регулярная армия

Рабочая сцена: [army_workbench.blend](https://drive.google.com/file/d/1IAuVBxP25w4MgkWqFQQxzQPC8LOqFlQJ/view)

### Варианты bodygroup (первая модель)

| Группа | SMD-варианты |
|---|---|
| Body | `wehrmachtbody.smd`; `wehrmachtbody_lbv.smd` |
| Hands | `hand_white.smd`; `hands_glove.smd` |
| hats | пусто; `male_04_hat_eric.smd`; `male_04_beret.smd`; `male_04_beretMP.smd`; `male_04_beretLuftwaffe.smd`; `stahlhelm_04_male.smd`; `male_04_stahlhelm_feuerwehr.smd`; `worker_hat.smd`; `cap_MP_MAI_male04.smd` |
| Armor and etc | пусто; `armor.smd`; `wvest.smd` |
| Armbands | пусто; `MP_Armband.smd`; `Medic_Armband.smd` |
| Badges | пусто; `Army_Badge.smd`; `MP_Badge.smd`; `Gestapo_Badge.smd` |
| Radio | пусто; `radio_onvest.smd`; `radio_onuniform_1.smd`; `radio_onuniform_2_razgruz.smd` |
| Belt | пусто; `officer_belt.smd` |
| Pistol Holster | пусто; `officer_holster.smd` |

### Модели

| ID | Мешей | Костей | Треугольников суммарно с альтернативами |
|---|---:|---:|---:|
| army_male_04 | 25 | 58 | 60308 |
| army_male_07 | 25 | 58 | 60263 |
| army_male_08 | 24 | 58 | 58250 |
| army_male_09 | 25 | 58 | 60414 |

### Неполные материалы

`citizen_sheet`, `waffen_gear_fuerwehr`. Отсутствующие VMT оставлены с нейтральным Blender-материалом; авторская текстура не выдумывалась.

### Семейства скинов из QC

- Skin 0: `wehrmachttop`, `wehrmachtlower`, `patrolcap1`
- Skin 1: `wehrmachttop_bdu`, `wehrmachtlower_bdu`, `patrolcap1_bdu`
- Skin 2: `wehrmachttop_dcu`, `wehrmachtlower_dcu`, `patrolcap1_dcu`
- Skin 3: `wehrmachttop_od`, `wehrmachtlower_od`, `patrolcap1_od`

## CWTC SuperSoldier

Рабочая сцена: [cwtc_workbench.blend](https://drive.google.com/file/d/1gqpgDWTAFPzEHXNCVMsrso5qUOHRzLqa/view)

### Варианты bodygroup (первая модель)

| Группа | SMD-варианты |
|---|---|
| Body | `CWTC_SS_Body.smd`; `CWTC_SS_Body2.smd`; `CWTC_SS_Body3.smd` |
| Head | `CWTC_SS_Head.smd` |
| helmet | пусто; `CWTC_SS_Shtalhelm.smd`; `Helmet_Gasmask.smd`; `Helmet.smd` |
| MP Armband | пусто; `MP_Armband.smd` |
| Back Power | пусто; `Back_SS_Power.smd` |
| Radio | пусто; `Radio.smd` |
| Badges | пусто; `MP_Badge.smd`; `Gestapo_Badge.smd`; `Army_Badge.smd` |

### Модели

| ID | Мешей | Костей | Треугольников суммарно с альтернативами |
|---|---:|---:|---:|
| cwtc_cwtc_supersoldierv2 | 14 | 75 | 85813 |

В исходном `Helmet_Metal` путь normal map слит: `models/cwtcss/helmetT_Imperial_Deathtrooper_01_Helmet_N`. В Blender подключён существующий файл `models/cwtcss/helmet/t_imperial_deathtrooper_01_helmet_n.vtf`. Исходный VMT не изменён.

Полный `.blend` — около 150 МБ, поскольку изображения упакованы в полном разрешении. Он сохранён на Drive через возобновляемую загрузку без уменьшения текстур.

### Семейства скинов из QC

- Skin 0: `id_2_d_clean_grey`, `id_3_d_clean_grey`, `Helmet`
- Skin 1: `id_2_d_clean`, `id_3_d_clean`, `helmet_3`

## Управление в Blender

В каждом `.blend` есть текстовый блок `MODEL_CONTROLS.py`. Откройте его в Text Editor и выполните Run Script. Функции становятся доступны в этом модуле; для консоли можно выполнить:

```python
exec(bpy.data.texts["MODEL_CONTROLS.py"].as_string())
# Примеры для армейского файла:
show_model("army_male_07")
set_skin("army_male_07", 1)
set_bodygroup("army_male_07", "Armbands", 1)
```

Индексы вариантов начинаются с 0. Смотрите CONFIG внутри текстового блока. Вьюпорт и рендер переключаются вместе. Геометрию также можно включать вручную через Outliner.

## Что не следует считать завершённым

- Это подготовленные Blender-сцены, не перекомпилированные и проверенные в GMod аддоны.
- Principled, прозрачность, свечение и глаза — адаптация для просмотра, не точное воспроизведение Source.
- Оригинальные текстуры глаз подключены с приближённой проекцией EyeRefract.
- VTA, анимации и физика сохранены в исходных архивах, но в сцены пока не импортированы.
- Дополнительные VMT/текстуры в архиве не обязательно используются конкретным мешем. Не подменять материалы только из-за похожих имён.
- На рендерах выбраны явно записанные в structure.json комбинации существующих bodygroup. Это не утверждённые автором окончательные комплекты и не обязательно состояния QC по умолчанию.

## Диагностированные детали с отсутствующими материалами

- orpo_male_07 / `male_07_reference.smd`: `citizen_sheet`
- orpo_male_08 / `male_08_reference.smd`: `citizen_sheet`
- army_male_07 / `male_07_stahlhelm_feuerwehr.smd`: `waffen_gear_fuerwehr`
- army_male_08 / `male_08_reference.smd`: `citizen_sheet`
## Повязки: не унифицировать сторону и риг автоматически

- ORPO: `mp_armband.smd`, 576 вершин, все веса на **ValveBiped.Bip01_L_UpperArm** — левая рука.
- Армия: `MP_Armband.smd` и `Medic_Armband.smd`, по 576 вершин, все веса на **ValveBiped.Bip01_R_UpperArm** — правая рука.
- CWTC: `MP_Armband.smd`, 504 вершины, все веса на **NPCMedium-R-UpperArm**.

Эти привязки сохранены как в исходниках. CWTC использует другую схему костей; совместимость анимаций с ValveBiped не подтверждена. Перед переносом частей или анимаций потребуется проверка сопоставления костей и деформаций.
