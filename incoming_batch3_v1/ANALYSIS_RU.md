# Разбор третьей загрузки (`main`, коммиты `1d2647f..f677701`) — 42 файла

> Все 42 исходных файла (101,0 МБ) уже лежат в корне репозитория (влиты из `main`) и намеренно **не дублируются** в `incoming_batch3_v1/`, чтобы не раздувать git. Полный список путей, коммитов, размеров и SHA-256 — в [`MANIFEST.json`](MANIFEST.json) и [`ANALYSIS.json`](ANALYSIS.json).

## 1. Состав загрузки (3 независимые группы, 7 коммитов `main`)

| группа | коммиты `main` | файлы | назначение |
|---|---|---|---|
| **1. 6Б5 / М88 / КГБ / кожаная куртка** | `1d2647f`, `08a858e` | **12 SMD + 1 VRD** | Модульный комплект формы М88 + бронежилет 6Б5 + полевая амуниция + шеврон КГБ (стыкуется с `incoming_batch2_v1`) |
| **2. Star Wars (DeathTrooper + Darth Vader)** | `33ef8b5`, `83a8b9b` | **12 SMD + 2 QC + 1 VRD** | Донорские модели (броня/подсумки/ремень DeathTrooper, Вейдер с накидкой и юбкой) |
| **3. Resident Evil Requiem (USS Commander + Elite Grunt)** | `dac3749`, `aa742ab`, `f677701` | **10 SMD + 2 QC + 2 VRD** | Тактический комплект USS (противогаз-шлем, бронежилет-плитник, подсумки, рация) + скелетные QC/VRD для Grunt |

---

## 2. Группа 1 — Советско-германский модульный комплект (`1d2647f`, `08a858e`, 13 файлов)

По рендерам без текстур: [`previews/incoming_batch3/batch3_groenner_6b5_m88.jpg`](../previews/incoming_batch3/batch3_groenner_6b5_m88.jpg)

| файл | коммит | трисы | костей (исп.) | вырожд. | неманиф. | материалы | что это |
|---|---|---|---|---|---|---|---|
| `TORSO_6B5_01.smd` | `08a858e` | 15 938 | 86 (12) | 0 | 348 | `T_RU_6B5_01`, `T_RU_AK_6L20MAG_01`, `T_RU_HARNESS_01` | Бронежилет 6Б5 с воротником и подсумками |
| `EQ_GASBAG_01_6B5.smd` | `1d2647f` | 3 878 | 86 (6) | 0 | 0 | `T_RU_GASBAG_01`, `T_RU_VOG25_BAG_01` | Сумка противогаза с плечевым ремнём (замкнутый меш!) |
| `EQ_VOG25BAG_01_6B5.smd` | `1d2647f` | 3 645 | 86 (7) | 0 | 129 | `T_RU_VOG25_BAG_01`, `T_RU_VOG25_SHELL_01` | Сумка под гранаты ВОГ-25 с ремнём |
| `EQ_RADIO_01_6B5.smd` | `1d2647f` | 1 930 | 86 (5) | 0 | 66 | `T_RU_RADIO_EQUIP_01` | Полевая радиостанция с антенной и гарнитурой |
| `EQ_BUTTPAD_01.smd` | `1d2647f` | 1 781 | 86 (4) | 0 | 107 | `T_RU_BUTTPAD_01` | Кожаный «поджопник» с двумя петлями на ремень |
| `TORSO_M88COLLAR_02.smd` | `08a858e` | 1 059 | 86 (4) | 0 | 33 | `T_RU_M88UNIFORM_01` | Верхняя стойка/плечевой пояс М88 (**не полный торс!**) |
| `TORSO_SLEEVE_M88_01.smd` | `08a858e` | 4 881 | 86 (22) | 0 | 121 | `T_RU_M88UNIFORM_01` | Рукава М88, вариант 1 (длинные) |
| `TORSO_SLEEVE_M88_02.smd` | `08a858e` | 4 881 | 86 (22) | 0 | 135 | `T_RU_M88UNIFORM_01` | Рукава М88, вариант 2 (длинные) |
| `TORSO_SLEEVE_M88_03.smd` | `08a858e` | 3 569 | 86 (17) | 0 | 135 | `T_RU_M88UNIFORM_01`, `T_RU_ROLLEDSLEEVE_01` | Рукава М88, вариант 3 (закатанные) |
| `TORSO_LEATHERJACKET_02.smd` | `08a858e` | 3 761 | **73 (21)** | 0 | 121 | `T_RU_CIV_JACKET_01` | Кожаная куртка (рукава+воротник, **полый торс**) |
| `PATCH_KGB_01.smd` | `08a858e` | 168 | 86 (3) | 0 | 0 | `T_RU_KGB_PATCH_01` | Нарукавный шеврон КГБ (красный пятиугольник) |
| `cloth_sleeves_6b5_a3.vrd` | `1d2647f` | — | 20 helper | — | — | — | Процедурные кости складок ткани (VRD) |

### Что важно по Группе 1

1. **Прямая стыковка с `incoming_batch2_v1`**: все материалы `T_RU_*` совпадают по линейке с `HEAD_BFV_CUSTOM_*`, `HE_BERET_*` (`T_RU_BERET_KGB_01`), `LEGS_M88PANTS_02` (`T_RU_M88PANTS_01`), `ITEM_WATCH_VOSTOK_01`. На рендере видно: М88-воротник + рукава + `LEGS_M88PANTS_02` + голова BFV + берет собираются в единый силуэт, **но между воротником и штанами отсутствует сам меш торса/гимнастёрки** — без отдельного торса на персонаже будет «разрыв» в районе груди и живота.
2. **Несовместимость числа костей (73 vs 86)**: почти вся Группа 1 (и batch2) имеет **86 костей** `ValveBiped.*`, а `TORSO_LEATHERJACKET_02.smd` (как и `LEGS_HAZMAT_01/02.smd` из batch2) — **73 кости**. Смешивать 73-костные и 86-костные SMD в одном QC без приведения скелета нельзя.
3. **Ошибка пространства имён в `cloth_sleeves_6b5_a3.vrd` (риск падения StudioMDL!)**:
   - Все SMD имеют кости с префиксом `ValveBiped.*`, а в `cloth_sleeves_6b5_a3.vrd` **0 из 20** хелперов используют префикс `ValveBiped.` — везде голые `Bip01_*` (`Bip01_Spine4_PROC`, `Bip01_L_Hip` и т.д.).
   - Это та же ошибка, что вызывала `Missing control bone ... for procedural bone "ValveBiped.Bip01_..."` (см. `USER_QC_RULES.md`). Перед использованием VRD нужно добавить префикс `ValveBiped.` (а имена новых `*_PROC` костей — сверить с палитрой костей SMD).
4. **Материалы (VMT/VTF) не приложены** — только имена `T_RU_*`.
5. **Отношение к Groennerland**: это восточноевропейский/NVA/Tarkov-донор с советской броней 6Б5, формой М88 и шевроном КГБ — для проекта это **донор деталей и референс**, а не прямой готовый комплект под скелет `male_04` (58 костей).

---

## 3. Группа 2 — Star Wars: DeathTrooper и Darth Vader (`33ef8b5`, `83a8b9b`, 15 файлов)

Рендеры без текстур: [`previews/incoming_batch3/batch3_star_wars.jpg`](../previews/incoming_batch3/batch3_star_wars.jpg)

| файл | коммит | трисы | костей (исп.) | вырожд. | неманиф. | материалы | примечание |
|---|---|---|---|---|---|---|---|
| `Helmet.smd` | `33ef8b5` | 4 482 | 54 (4) | 0 | 388 | `Helmet`, `Helmet_Metal` | Шлем DeathTrooper |
| `armor.smd` | `33ef8b5` | 24 729 | 54 (18) | 2 | 68 | `Body`, `Body_Metal` | Броня DeathTrooper (2 вырожд. трисы) |
| `suit.smd` | `33ef8b5` | 7 093 | 54 (17) | 0 | 89 | `Body`, `Body_Metal` | Поддоспешный комбинезон |
| `Gloves.smd` | `33ef8b5` | 6 890 | 54 (32) | 0 | 6 | `Gloves` | Перчатки |
| `belt.smd` | `33ef8b5` | 4 648 | 54 (2) | 0 | 16 | `Body`, `Body_Metal` | Ремень с подсумками и петлёй |
| `Vest.smd` | `33ef8b5` | 8 702 | 54 (4) | 0 | 143 | `Body`, `Body_Metal` | Нагрудная разгрузка с лямками |
| `Ammo_Pouch.smd` | `33ef8b5` | 2 028 | 54 (1) | 0 | 84 | `Body`, `Body_Metal` | Тройной подсумок |
| `pauldron.smd` | `33ef8b5` | 3 902 | 54 (4) | 0 | 0 | `Body`, `Body_Metal` | Наплечник (замкнутый меш) |
| `Neuro-Saav Macromotion Monitor.smd` | `33ef8b5` | 2 471 | 54 (1) | 0 | 27 | `NSM` | Наручный компьютер |
| `deathtrooper_physics.smd` | `33ef8b5` | 3 714 | 54 (0) | 0 | 0 | `phy` | Физика (чистая) |
| `Vader.smd` | `83a8b9b` | 24 245 | 56 (53) | **2 854** | **3 271** | `vaderskirt_C`, `vaderBody_C`, `vaderHelmet_C`, `vaderCape_C` | Дарт Вейдер (много вырожд. граней!) |
| `darth_vader_physics.smd` | `83a8b9b` | 762 | 56 (0) | 0 | 0 | `phy` | Физика (чистая) |

### Разбор QC Группы 2

| QC | `$modelname` | меши (есть/нет) | физика | VRD | чего не хватает для компиляции |
|---|---|---|---|---|---|
| `deathtrooper.qc` | `DeathTrooper.mdl` | **9 / 9** (все есть!) | есть (масса 65) | нет | **4 анимационных SMD** в `deathtrooper_anims\` (`a_proportions_corrective_animation.smd`, `a_proportions.smd`, `reference.smd`, `ragdoll.smd`) + VMT/VTF `Nada/DeathTrooper/` + `$includemodel "m_anm.mdl"` |
| `darth_vader.qc` | `player/darth_vader.mdl` | **1 / 1** (`Vader.smd`) | есть (`$mass 0`, `$rootbone ""`) | `darth_vader.vrd` (12 helper, **без `ValveBiped.`**) | **1 анимационный SMD** `darth_vader_anims\ragdoll.smd` + VMT/VTF `models/player/darthvader/` + `$includemodel "m_anm.mdl"` |

Дополнительные дефекты QC/геометрии Группы 2:
* в `deathtrooper.qc` блок `$animation "a_proportions_corrective_animation"` объявлен **дважды** (артефакт Crowbar);
* `Vader.smd` содержит **2 854 вырожденных треугольника** и 3 271 неманифолдное ребро (в основном области юбки/плаща);
* **Вывод**: готовых к компиляции «из коробки» QC в этой загрузке **нет ни одного** — всем 4 QC не хватает минимум 1–4 анимационных SMD (и VMT/VTF).

---

## 4. Группа 3 — Resident Evil Requiem: USS Commander и Elite Grunt (`dac3749`, `aa742ab`, `f677701`, 14 файлов)

Рендеры без текстур: [`previews/incoming_batch3/batch3_uss_commander.jpg`](../previews/incoming_batch3/batch3_uss_commander.jpg)

| файл | коммит | трисы | костей (исп.) | вырожд. | материалы | примечание |
|---|---|---|---|---|---|---|
| `USS_Commander_head.smd` | `f677701` | **38 067** | 66 (5) | 0 | `ch0900_10_01_HelmetA`, `..._Glass` | Шлем-противогаз (очень тяжёлый!) |
| `USS_Commander_Arm.smd` | `aa742ab` | **31 616** | 66 (18) | 0 | `ch0100_02_60_00` | Голая рука (высокополигональная) |
| `USS_Commander_Glove.smd` | `f677701` | **15 826** | 66 (18) | 0 | `ch0900_01_00_Glove`, `ch0100_01_01_Arm` | Рука в перчатке |
| `USS_Commander_Body.smd` | `aa742ab` | **20 502** | 66 (19) | 0 | `ch0900_40_00_Upperbody` | Верх торса |
| `USS_Commander_Body_Carrier.smd` | `aa742ab` | **16 077** | 66 (6) | 0 | `ch0900_40_01_Upperbody01` | Тактический бронежилет-плитник с боковинами |
| `USS_Commander_Body_Pouches.smd` | `f677701` | **28 925** | 66 (2) | 0 | `ch0900_40_00_PropsA/C`, `ch0100_50_00_Props` | Подсумки на бронежилет |
| `USS_Commander_Body_Radio.smd` | `f677701` | **16 267** | 66 (2) | 0 | `ch0900_40_01_Upperbody01`, `..._PropsB` | Рация с антенной |
| `USS_Commander_Body_Magazines.smd` | `aa742ab` | **10 548** | 66 (1) | 0 | `ch0900_00_Magazine` | Магазины в подсумках |
| `USS_Commander_Body_Phone.smd` | `aa742ab` | **4 494** | 66 (5) | 0 | `ch0900_40_01_Upperbody01` | Планшет/телефон на груди |
| `commander_pm_physics.smd` | `dac3749` | 764 | 66 (0) | 0 | `phy` | Физика (чистая) |
| `grunt_ragdoll_physics.smd` | `dac3749` | 862 | 66 (0) | 0 | `phy` | Физика Elite Grunt (чистая) |

### Разбор QC Группы 3

| QC | `$modelname` | меши (есть/нет) | физика | VRD | чего не хватает для компиляции |
|---|---|---|---|---|---|
| `commander_pm.qc` | `Arty/.../Commander/Commander_PM.mdl` | **9 / 16** | есть (`$mass 0`) | `commander_pm.vrd` (8 helper, **без `ValveBiped.`**) | **7 SMD** (`USS_Glove_R.smd`, `USS_Lowerbody.smd`, `USS_Lowerbody_Chemlights.smd`, `USS_Lowerbody_Handgun.smd`, `USS_Lowerbody_Magazines.smd`, `USS_Lowerbody_Tourniquets.smd`, `USS_Lowerbody_Holster.smd`) + `commander_pm_anims/ragdoll.smd` + VMT/VTF |
| `grunt_ragdoll.qc` | `Arty/.../Elite/Grunt_Ragdoll.mdl` | **0 / 19** | есть (масса 65) | `grunt_ragdoll.vrd` (8 helper, **без `ValveBiped.`**) | **все 19 мешей** `USS_Elite_*` / `USS_Lowerbody*` + `grunt_ragdoll_anims/ragdoll.smd` + VMT/VTF |

### Что важно по Группе 3

1. **Критический бюджет полигонов**: только верхняя часть USS Commander (шлем + торс + перчатка + плитник + подсумки + рация + магазин + планшет) даёт **~150 000 трис** (а с `USS_Commander_Arm` и всеми подсумками — **~183 000 трис**). Для GMod-модели игрока это в 5–8 раз выше нормы (типичный бюджет 15–25k трис); годится только как донор/референс для упрощения (ретопопологии/LOD).
2. **Скелет 66 костей**: расширенный `ValveBiped.*` с дополнительными костями `j_helmet`, `j_nvg`, `*_Ulna`, `*_Wrist`, `*_Shoulder`, `*_Trapezius` и `$includemodel "m_anm.mdl"`. Без него и без нижней части тела (`USS_Lowerbody.smd`) модель неполная.

---

## 5. Сводная таблица всех 4 QC третьей загрузки

| QC | всего мешей | есть мешей | нет мешей | нет анимаций | VRD / физ. | компилируется сейчас? |
|---|---|---|---|---|---|---|
| `deathtrooper.qc` | 9 | **9** | 0 | **4** | физ. есть / нет VRD | **НЕТ** (нет 4 аним. SMD и VMT) |
| `darth_vader.qc` | 1 | **1** | 0 | **1** | физ. есть / VRD без `ValveBiped.` | **НЕТ** (нет `ragdoll.smd`, VMT, `$mass 0`) |
| `commander_pm.qc` | 16 | **9** | **7** | **1** | физ. есть / VRD без `ValveBiped.` | **НЕТ** (нет 7 SMD, 1 аним., VMT, `$mass 0`) |
| `grunt_ragdoll.qc` | 19 | **0** | **19** | **1** | физ. есть / VRD без `ValveBiped.` | **НЕТ** (нет всех 19 SMD, 1 аним., VMT) |

Полный список отсутствующих ссылок: [`INCOMPLETE_MISSING.txt`](INCOMPLETE_MISSING.txt) и [`REFS.json`](REFS.json).

---

## 6. Главная находка по NatGuard (коммит `7996fbb`)

При сверке `incoming_natguard_v1/INCOMPLETE_MISSING.txt` с корнем репозитория выяснилось, что пользователь **уже залил 10 из 37 недостающих SMD NatGuard** самым первым коммитом в `main` (`7996fbb`, 10 файлов `Military_acces_*` и `Military_access_*`, все 56 костей `ValveBiped.*` — точное совпадение со скелетом `NatGuard_base_male_combat.smd`!).

* **Было недостающих по отчёту v1**: 37 SMD.
* **Реально уже есть в корне репозитория (`7996fbb`)**: **10 SMD** (очки ×4, противогаз ×2, берет, кепка, перчатки, кобура).
* **Реально не хватает**: **27 SMD** (подробный разбор по каждому QC и список оставшихся 27 файлов — в [`NATGUARD_AUDIT_RU.md`](NATGUARD_AUDIT_RU.md) и на рендере [`previews/incoming_batch3/batch3_natguard_found10.jpg`](../previews/incoming_batch3/batch3_natguard_found10.jpg)).
* **QC-файлы `natguard_*.qc` не изменялись** — решение (долить оставшиеся 27 SMD или вычистить отсутствующие `$model` из QC) остаётся за пользователем.
