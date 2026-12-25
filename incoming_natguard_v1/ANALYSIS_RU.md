# Разбор присланных файлов (3 коммита в `main`: 73825e4, 463b4c3, 3a149e0)

Всё сложено в `incoming_natguard_v1/` — 28 файлов. Это **три разные вещи**, а не один комплект:

| группа | что это | файлы |
|---|---|---|
| **Caste** | player model + NPC одной фракции | `body.smd`, `head.smd`, `backthings.smd`, `caste_pm_physics.smd`, `caste_npc_physics.smd`, `caste_pm.qc`, `caste_npc.qc` |
| **Protoguard** | «Prospekt Nova» штурмовик в 3 вариантах | `protoguard_reference.smd`, `protoguard_2_reference.smd`, `pm_protoguard_reference.smd`, 2 physics, 3 QC |
| **NatGuard** | L4D2 National Guard, 4 варианта | `NatGuard_base_male_combat.smd`, `NatGuard_Head_mask.smd`, 4 physics, 4 VTA, 4 QC |

## 1. Что из этого реально можно скомпилировать

| QC | требует SMD | есть | нет | физика | костей | bodygroups |
|---|---|---|---|---|---|---|
| `caste_pm.qc` | 4 | **4** | 0 | есть | 56 | 3 |
| `caste_npc.qc` | 4 | **4** | 0 | есть | 56 | 3 |
| `pm_protoguard.qc` | 2 | **2** | 0 | есть | 45 | 1 |
| `protoguard.qc` | 1 | **1** | 0 | **НЕТ в QC** | 45 | 1 |
| `protoguard_2.qc` | 2 | **2** | 0 | есть | 48 | 1 |
| `natguard_01.qc` | 27 | 2 | **25** | есть | 56 | 6 |
| `natguard_02.qc` | 27 | 2 | **25** | есть | 56 | 6 |
| `natguard_mopp_01.qc` | 7 | 2 | **5** | есть | 56 | 4 |
| `natguard_mopp_01_od.qc` | 7 | 2 | **5** | есть | 56 | 4 |

**Готовы к компиляции полностью: Caste (2 QC) и Protoguard (`protoguard_2`, `pm_protoguard`).**
**NatGuard не соберётся ни в одном варианте** — не хватает 37 SMD (список: `INCOMPLETE_MISSING.txt`).

## 2. Геометрия (рендеры без текстур — `previews/incoming_v1/incoming_models.jpg`)

| файл | трисы | кости | материалы |
|---|---|---|---|
| `body.smd` (Caste) | 2 990 | 56 | `caste_sheet` |
| `head.smd` (Caste) | 1 350 | 56 | `caste_sheet`, `caste_head` |
| `backthings.smd` (Caste) | 657 | 56 | `caste_sheet` |
| `protoguard_reference.smd` | 9 591 | 45 | 9 шт. (`riot_gear_RU`, `riot_met_RU`, `face`, `riot_vest_RU`, `riot_RU`, `riot_met`, `face_shield`, `pockets_rU`, `ojos`) |
| `protoguard_2_reference.smd` | 9 591 | 48 | те же 9 |
| `pm_protoguard_reference.smd` | 9 591 | 45 | те же 9 |
| `NatGuard_base_male_combat.smd` | 2 252 | 56 | `Base_M_D`, `eyeball_l`, `eyeball_r` |
| `NatGuard_Head_mask.smd` | 1 023 | 56 | `Military_Balaclava_head_01` + глаза |

Скелет везде `ValveBiped.*`: 56 костей у Caste и NatGuard (полный citizen-скелет с пальцами),
45 у protoguard/`pm_protoguard`, 48 у `protoguard_2` — у него добавлены `ValveBiped.forward`,
`Anim_Attachment_RH`, `Anim_Attachment_LH` (это уже заготовка под player model).

## 3. Что не так / чего не хватает

1. **NatGuard**: прислан только «голый» базовый меш (`base_male_combat`) и маска головы, а QC ждут ещё 25 файлов
   (`Military_male_Body*` с вариантами разгрузки/рюкзаков, `Military_male_Hand`, `sleeves`,
   шлемы `Militray_acces_Helmet01/02*`, очки, противогазы, перчатки, кобура).
   Сейчас получается модель без тела — компилятор упадёт на первом же отсутствующем `$model`.
2. **Материалы** (VMT/VTF) не приложены ни к одной из трёх групп. Пути прописаны:
   `models\JF\Humans\Military_National_Guard\`, `models\prospektnova\protoguard\`, `models\playermodels\caste\`.
   Без них модели скомпилируются «шахматкой»/розово-чёрными.
3. **`protoguard.qc`** — единственный QC **без `$collisionjoints`**: физики не будет (в игре — непроходимый/без коллизии).
   Нужно добавить строку с physics-моделью; подойдёт `protoguard_2_physics.smd` (470 трис), если тебе ок его скелет.
4. **Caste**: у головы нет `$eyeball` и нет `$flexfile`/VTA — лицо статичное, глаза нарисованы текстурой.
   Если нужна мимика как у L4D/NatGuard — надо прислать VTA.
5. **VTA есть только у NatGuard** (4 файла, 1,9–4,3 МБ): `natguard_01_01.vta`, `natguard_02_01.vta`,
   `natguard_mopp_01_01.vta`, `natguard_mopp_01_od_01.vta`. У Caste и Protoguard VTA нет и не требуется (нет флексов).
6. **Имена моделей** конфликтуют с твоим проектом: NatGuard пишет в `JF/Humans/L4D/National_Guard/…`,
   Caste — в `playermodels/…`, Protoguard — `prospektnova\…` (с обратными слэшами, это норально для Windows-StudioMDL,
   но внутри VMT/QC лучше привести к прямым). Для единого пака их надо переименовать в `models/groennerland/…`.

## 4. Как проверял

* скрипт `scripts/analyze_incoming_v1.py` — парсит QC (`$model`, `$body`, `$collision`, `$cdmaterials`,
  `$includemodel`, `$definebone`, `$attachment`, bodygroups) и SMD (кости, материалы, треугольники),
  результат: `ANALYSIS.json`, `REFS.json`;
* скрипт `scripts/render_incoming_v1.py` — рендер собранных моделей с 4 сторон без текстур:
  `previews/incoming_v1/incoming_models.jpg`;
* проверка «что есть / чего нет» по каждому QC — таблица выше, список отсутствующего: `INCOMPLETE_MISSING.txt`.

## 5. Что нужно от тебя, чтобы я довёл до сборки

* NatGuard: остальные 25 SMD (папка `Military_*` / `Militray_*`) — или скажи, что их не будет, тогда я вычищу
  из QC отсутствующие `$model` и оставлю то, что есть (получится «облегчённый» NatGuard);
* VMT/VTF на все три группы (или разрешение нарисовать свои);
* решение по `protoguard.qc`: добавить физику или удалить этот вариант как дубль `protoguard_2`.
