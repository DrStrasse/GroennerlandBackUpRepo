# Изучение репозитория: все ветки, направления, инструменты, дневники и моделирование

**Дата снимка:** 2026-12-22. **Текущая рабочая ветка:** `arena/2cbfe01a-groennerlandbackuprepo`
(от `499b6fa3` / `main`). Чужие ветки не переключались и не менялись: они прочитаны через
`git fetch origin '+refs/heads/*:refs/remotes/origin/*'`, `ls-tree`, `log`, `diff --name-only`,
`show <ref>:<path>`. Клон мелкий (shallow) — `merge-base` может возвращать `main` с exit 1,
поэтому ahead/files считались через `rev-list --count origin/main..<ref>` и `diff`.

Запрошенные точки входа:

- `.../tree/1f408a9e91ad4581c010505e80a63a0cc1e77998/projects/civil_service` —
  это тип ветки `characters/civil-service-women-full-fix05` (340 коммитов ahead of main,
  7822 файла только в `projects/civil_service/`, актуальна на 2026-12-21).
- Корень на `main` (`499b6fa3`, «Create SpecialFolderOriginals») — там `projects/civil_service`
  ещё нет: весь civil_service живёт в ветках `characters/*`, а не в main.

Этот файл — снимок изучения, а не новая «основная память»: каноном остаются
`GROENNERLAND_MEMORY.md`, `USER_QC_RULES.md`, `toolchain/NEXT_AGENT.md` и handoff внутри
конкретных проектов. При противоречии приоритет у самого нового профильного документа ветки.

---

## 1. Карта репозитория на main

- **V35 офицеры (главная поставка main).** 16 комплектов: люди `m04/m07/m09 × {army,fg,orpo,sec}_svc`
  + `army_fld` ×3 + киборг `cyb_core_unified`. Полный архив `compile/v35/sources_v35.zip`
  (241 584 392 байт, SHA256 `5d7b734b…8528`). Имена MDL: `m4_army_svc.mdl` и т.п.
- **-authoritative пользовательская кобура.** Пользователь сам исправил `holster.smd`
  (Drive `holster.7z`, 548 треугольников) и прямо запретил повторять прежние правки ассистента:
  геометрия/UV/нормали/веса не трогать, меняется только совместимость (скелет-заголовок и имя
  материала целевого комплекта). Оригинал сохранён в `source_assets/user_holster/`.
- **Эмблемы-пропы V1** (`compile/emblems/v1/`): 4 независимых аддона FG/ORPO/Gestapo/Комитет,
  по 2 размера (1 и 2 м), настоящий рельеф по альфа-контуру логотипов, фаски, закрытая тыльная
  сторона, 3 LOD, простая выпуклая коллизия. Персонажи V35 не затронуты.
- **design/v01–v16** — Blender-сцены и рендеры: полевой человек V01–V04, офисные/парадные V05,
  фуражки V07–V08, коса/погоны V09–V10, ведомства V11, экспорт V12–V15, киборг V16, далее V20–V35
  в `compile/`, `reports/`, `previews/`, `sources/`.
- **scripts/** — 274 файла: build/inspect/audit/fit/pose/render/package/publish по этапам.
  Многие скрипты — одноразовые (`one-shot, DO NOT RERUN`), неидемпотентные, идут последовательно
  поверх промежуточной сцены. Сначала читать входной путь и done-статус в MEMORY/квитанциях.
- **toolchain/** — восстановление среды (см. §5). **tools/** — SourceIO, BlenderSourceTools,
  Crowbar 0.74, архивы пакетов, `refs/source_sdk_2013`.

## 2. Все ветки: группировка

Всего на origin найдено 45 веток (без учёта ещё не опубликованной текущей arena-ветки).
Полная машинная таблица — в Приложении. Группы:

| Направление | Веток | Смысл |
|---|---:|---|
| `main` | 1 | V35-офицеры + эмблемы-пропы, снимок 2026-12-19 |
| `characters/civil-service-*` | 31 | единая цепочка гражданской службы: approval → headwear → uniform → fix → women FIX05 (§3) |
| `characters/heads-christoph-waltz-landa-wip-*` | 8 | голова Ланды WIP v01, v02, v04–v09 (ветки v03 нет), ответвилась от `93071abc` (uniform_v04_complete) |
| `props/cyberpunk-monorail-v01` | 1 | монорельс/железная дорога v01–v07.4, 2732 файла |
| `study/scifi-citizens-v4-female` | 1 | исследование женских Sci-Fi Citizens v4 без изменений оригиналов |
| `arena/109385aa-*` | 1 | GR-07 «cyborg_reborn» R01–R11 |
| `arena/7fc2cdb4-*` | 1 | пропы конгресса + darkmatter-реактор + аудит/превью civil_service от 2026-12-19 |

Признак всех веток относительно main: `SpecialFolderOriginals` в diff числится удалённым
(1-байтный файл main), остальное — аддитивные папки проектов, main не переписывается.

### 2.1 Цепочка civil_service (хронология по ahead)

1. **approval-v01…v03** (`bfd28941`→`37bb42c9`): превью на утверждение — кобуры A/B/C, уборы H1–H4
   (пилотка/фуражка/берет/кепка), затем 3 новых военных силуэта кепки. Только превью.
2. **c-visor варианты** (`3d243572` +12,5 см; `0a24254a` −3,5 см кривой; `a26e71ab` −3 см;
   `8102a89f` −3,5 см): игра с длиной козырька варианта C при неизменной тулье и посадке.
3. **headwear-v04…v11** (`b0f37a5f`→`2f56fb86`): партийная фуражка — кожаный бант/транспоперчность,
   чёрная peaked + герб в виде поезда, закрытие щели тулья–козырёк, единый бант, один ремешок,
   возврат к оригинальной конструкции кепки (только козырёк), вваренный стык, и финал **V11**:
   наклон козырька восстановлен из параметров V09, перенос только по Z (−0,08 SU = 2,032 мм)
   **без вращения**, локальная подгонка двух прикорневых строк, триангуляция до разрезания,
   нормали по материалу козырька, manifold-стык тулья+козырёк. Урок: перенос ≠ поворот.
4. **uniform-v01…v04** (`d1767c45`→`93071abc`): первый 3D-проход пошива по всем ведомствам →
   полный состав 14 персонажей / 150 конфигураций → чистые фронты, оригинальные высокие банты,
   200 конфигураций → модульный V04: **70 раздельных QC** (14 персонажей × 5 ведомств),
   независимые оси рангов (мужчины 0–16 реальные геометрии, 17 нет, 18 чистый погон)/очков/
   одежды/обуви/повязок, 2972 проверяемых состояния, PARTY-повязка снимается (blank индекс 2).
5. **female-government-armband-fit/aligned** (`7bbaf8de`, `4213c0df`): только посадка верхней
   панели женских государственных повязок (44 меша), UV/высоты/веса/QC-индексы неизменны.
6. **uniform-fix01…fix04** (`4e3f3493`→`40f45825`): частичный fix01 (очки женщин, нижние пуговицы,
   PARTY-ткань/бант) → FIX02 (81 модуль, женские погоны, army-модули) → FIX03 ( upright print:
   55 женских текстур, геометрия та же) → FIX04 (верхний кант повязок: 55 замкнутых strip-мешей,
   165 позных рендеров).
7. **women-full-fix04** (`49d74926`): полный женский пакет — 11 женщин × 6 ведомств = 66 QC.
8. **party-men-only-full** (`6edb15ce`): отдельно мужчины PARTY (male04/07/09, 3 QC).
9. **women-full-fix05** (`1f408a9e`, тип): женский FIX05 → **V12** (10 персонажей × 6 = 60 QC,
   **Wraith исключена по прямому указанию пользователя**) + handoff из 238 чанков +
   консолидированный Markdown-handbook → **V13** (индивидуальная посадка уборов, см. §3).

### 2.2 Прочие направления

- **Landa head WIP** (`projects/character_heads/christoph_waltz*`): MediaPipe canonical cage,
  процедурные глаза, тестовый лицевой риг. Линия уроков: v04 соединённая кожа голова-шея-уши;
  v05 объём черепа при сохранённом лице; v06 лок-слои; v07 убрана задняя избыточность, ушной
  рельеф-эксперимент отвергнут; **v08 шея увеличена по ширине/глубине/основанию, лицо не тронуто;
  v09 впервые по прямому запросу изменены 501 «защищённая» вершина наружной щеки**, уши опущены/
  наклонены, силуэт волос. Нативный Source/GMod не делался ни на одной версии.
- **GR-07 cyborg_reborn R01–R11** (`projects/cyborg_reborn/`): параметрический генератор
  (frame/helmet/finish/export), GLB+SMD, 53292 треугольника, проверки `check.py`/`contacts.py`
  (лучи от излучателей, контакты в позах), рендеры Mitsuba. Не замена V35, не playermodel.
- **Monorail** (`projects/cyberpunk_monorail/` v01–v07.4): блокинг → детали → кабина → доступ →
  грузовой/путевой кит → полный SMD/QC-релиз 71 модели, двери-риги/bodygroups, физика open/closed.
- **Sci-Fi Citizens study**: 12 женских QC, 113 SMD по 70 костей, каталог голов, аудит
  skeleton/bind/weights/flex. Ключевые уроки — в §6.
- **arena/7fc (пропы/реактор)**: конгресс-пропы v8/v9 (трибуна без ступеней), darkmatter-реактор
  v8.2, compile-kit v2 (preflight двух паков + запускалка StudioMDL), а также **аудит и рендер-превью
  civil_service от 2026-12-19** (`sources/civil_service_2026-12-19/`, `previews/civil_service_2026-12-19/`,
  `reports/CIVIL_SERVICE_SOURCES_AUDIT_2026-12-19_RU.md`, `BODYGROUPS_AUDIT_...`).

## 3. civil_service в глубину (ветка fix05)

Подпапки: `approval_v01…v11`, `variant_c_visor_*` (4), `uniform_v01…v04(+modular/complete)`,
`uniform_fix01…fix04`, `female_government_band_fit/alignment`, `female_fix04_full_sources` (10 файлов —
только упаковка), `female_fix05_full_sources` (**6407 файлов**, основная работа), `men_original_sources_readonly_v13` (16).

Женский FIX05, актуальные слои:

- **V12** (`agent_handoff_v12/`): точная распакованная копия архива `429ad59a…`, 1 342 009 754 байт,
  4605 файлов. Состав: female_01/02/03/04/06/07, fang, hawke, rochelle, zoey × FG/ORPO/Gestapo/Komitet/Army/Party.
  Читать: `00_START_HERE.md` → `CURRENT_STATE.md` → `KNOWN_ISSUES.md` → `AGENTS.md` → `WORKBENCH_MAP.md`.
  Запрещено: возвращать Wraith, собирать все QC рекурсивным glob (в истории лежит исключённое),
  трогать 60 принятых ремней (SHA-замок), менять мужчин/FIX04/киборгов, удалять воротник и Ribbons.
- **V13** (`headwear_source_delivery_v13/`): только уборы и fitted-hair копии. Новые принципы:
  **без анизотропной растяжки тульи по голове** — недеформированные мужские архетипы
  (фуражка/берет) и короткий козырёк female06 (кепи), на владельца — равномерный XYZ-масштаб;
  Rochelle — локальный задний проём под хвост; головы/волосы/ремни/кобуры/повязки побайтно целы;
  Party без погон; ранги 00–16 на 50 непартийных семействах; звёзды 09–12 восстановлены из
  настоящего знака 07 (раскрыто, новой приёмки нет); знак 16 — приближённая реконструкция V35/V08.
  Отдельная параллельная линия V13 в arena/7fc: `v13_headwear_fit/` — патч только сдвинутыми
  вершинами (до 54 SMD/модель), убор касается головы с зазором 0,10 SU, и правка группы
  `armband` (`blank, band1, band2`, в army `blank, armband.smd`).
- **Мужчины отдельно** (`men_original_sources_readonly_v13/`): 15 QC (m04/m07/m09 × 5 ведомств,
  **мужского Army QC в исходнике нет и его нельзя выдумывать**), 890 ассетов SHA-идентичны,
  аудит кобура–ремень read-only (Spine1 жёстко vs смешанные веса ремня; расстояние меняется в позах — зафиксировано, не «исправлено»).
- **Открытый блокер FIX05:** погоны в `arms_up`/`arms_forward` пересекают деформированный китель —
  **FAILED, не закрыт ни V12, ни V13** (экспериментальная перепривязка не включена).
  Материалов до 48 на модель (> старого лимита 32), StudioMDL/GMod/flex — **NOT_RUN**.

## 4. Дневники, заметки, замечания (где что искать)

- `GROENNERLAND_MEMORY.md` (1765 строк) — единый дневник: требования автора (§2), мир/канон (§3),
  инвентаризация (§5–6), история V01–V35, техника шлема/глаз/VTA/физики (§8), открытые вопросы (§9),
  «ошибки, которые нельзя повторять» (§11, 20 пунктов), среда/инструменты (§12), QA-чек-лист (§16).
  Верхние блоки — самое свежее (кобура пользователя, V35-фиксы), ниже — хронология обратным слоем.
- `USER_QC_RULES.md` — строгий QC-формат пользователя (см. §6) + все V35-фиксы.
- `toolchain/NEXT_AGENT.md` (520 строк) — почти зеркальный дневник передачи с акцентом на версии;
  при расхождении с MEMORY смотреть дату/раздел сверху.
- `project_notes/GROENNERLAND.md`, `MODELING_QA.md` — короткие заглушки-указатели на MEMORY;
  прежние версии сохранены в `project_notes/archive/*_before_unification_2026-12-14.md`.
- GR-07: `projects/cyborg_reborn/REVISIONS.md` — журнал R01–R11 с замерами.
- Monorail: `BRIEF_V01.md`, `BLOCKOUT_QA.json`, далее `REVISION_V02.md`, `DETAIL_V03.md` и т.д. по версиям.
- Sci-Fi study: `LESSONS_RU.md` — 10 практических правил (§6).
- Arena/7fc: `docs/AUDIT_RULES_RU.md` (R1–R9: опора/проход/высота/дубли/крепление/функция лампы/
  шаг/ориентация мебели/10–20 прогонов аудита) и `docs/REMARKS_LOG_RU.md` — журнал замечаний:
  12 закрытых (лампы-«излучатели» без функции, перегородки на лестницах, консоли в проходе обхода,
  щиты в воздухе, марш под мостиком…) + прогоны `scripts/audit_scene_logic.py` до 0 блокирующих.
- Approval-ветки: `USER_REMARKS.json`, `VISUAL_REVIEW.json` в каждой версии уборов.
- FIX05: `workbench/notes/WORK_STATE_HEADWEAR_REWORK.md` — полная хронология (приоритет — у CURRENT_STATE).
- Google Drive (подключён): профильные находки в свежем списке — `female_02/03/04/06.zip`,
  `female_rochelle/wraith/zoey.zip`, `male_04/07/09.zip` (2026-12-19, это паки
  `sources/civil_service_2026-12-19/` в arena/7fc), `ORPO_workbench.blend` (ID совпадает с MEMORY §13),
  там же Drive-ID исходников из MEMORY §13 и `holster.7z` из USER_QC_RULES. Прочие документы
  списка (кодексы/списки по другим играм) к моделированию отношения не имеют и не читались.

## 5. Инструменты, оставленные проекту

`toolchain/README.md` + `restore.py` + `LOCK.json`/`ARCHIVES.json` (хеши/размеры/происхождение):

- **Blender 4.5.9** Linux x64 (архив 377 929 956 байт, официальный SHA256 сверен) + исходники Blender.
  Бинарник может лежать в исключаемой из снимков `.local` — восстанавливается `restore.py --blender`.
- **SourceIO** (`tools/SourceIO`, commit `2e7a2294…`) и **BlenderSourceTools**
  (`tools/BlenderSourceTools`, commit `3d5fd9bf…`): регистрация через `sys.path` + `register()`.
  Примеры: `scripts/test_source_import.py`, `prepare_source_v11.py`, `roundtrip_source_v11.py`.
  Импорт male_04.mdl давал 35 мешей/25844 вершин, но паритет материалов не установлен
  (отсутствуют `Engine/eye-cornea`, `models/body/mp_arm`, ошибка detailblendmode).
- **Crowbar 0.74** — только декомпилятор/фронтенд, **не компилятор**. В репозитории нет
  `studiomdl.exe` и игровых DLL: компилятор берётся из легитимной установки GMod, путь пишется
  в `compiler_paths.example.json` (намеренно null). Wine 10.0 запускался (`--version` ок),
  но Crowbar GUI и studiomdl под rootless Wine **не верифицированы** (падали на NLS/DLL путях).
- **Git LFS 3.8.1**, CPython 3.13 wheels, Debian trixie Wine-пакеты, PRoot — архивы в
  `tools/packages/` с хешами в LOCK/WINE_PACKAGES. Docker-образ не собран (нет Docker/сети/пина дайджеста).
- Headless-рендер без Blender-бинарника (arena/7fc): pip `bpy` + CPU Cycles + GL/X-заглушки,
  `scripts/render_smd_preview.py` — рендерит реальные SMD даже без текстур (условная палитра).
- GR-07: параметрические `tools/{frame,helmet,finish,export,check,contacts,look}.py`,
  Mitsuba/OIDN опционально; Landa: `build_vNN.py` каждая от предыдущей неизменённой версии.

Итог по компиляции честно везде один: **нативный StudioMDL и игра в этих ветках не запускались**.
Исключения — только пользовательские компиляции с обратной связью (V34/V35: ошибка `studio`,
VRD `Missing control bone`, предупреждения NoMIP/NoLOD) — они исправлялись в исходниках
и фиксировались как точечные фиксы, без заявления «собралось».

## 6. Моделирование: конспект по проекту + внешней проверке

### 6.1 Вершины, меши, полигоны, сглаживание

- Рабочая единица Source — треугольник; но авторская топология — квады: петли по суставам
  (концентрические 2–3 петли на локоть/колено/плечо), полюса — в плоские недеформируемые зоны,
  n-гоны на экспорте непредсказуемо триангулируются и ломают нормали. [4](https://www.blendertutoring.com/blog/good-vs-bad-topology)
  [2](https://cada-edu.com/guides/retopology-for-games-what-it-is-and-how-to-do-it-in-blender)
- Чистка перед ригом/экспортом: Merge by Distance малым порогом, Degenerate Dissolve,
  удаление loose/non-manifold/interior faces, проверка направленности нормалей; длинные тонкие
  треугольники и вырожденные (площадь ~0) — брак. [2](https://app.cinevva.com/guides/blender-weight-painting-problems)
  [5](https://salivity.github.io/blender/article/how-to-merge-vertices-by-distance-in-blender)
- **Проектное исключение:** общий Merge by Distance по голове с VTA запрещён (MEMORY §11.12) —
  только локальное удаление подтверждённо вырожденных граней (в V04 найдено 634, итог 0).
  В Sci-Fi study 5 вырожденных треугольников в hair сохранены как находка, а не «починены молча».
- Сглаживание ≠ subdivision: Shade Smooth + split/custom normals на жёстких кромках,
  hard edge = UV-seam, weighted normals; триангулировать **так же, как движок**, и до запекания.
  [1](https://bitsoulhosting.com/marketplace/blog/character-mesh-topology-edge-flow-game-engine-export)
  [5](https://quickpoly.com/blog/texture-baking-in-blender-high-poly-detail-on-low-poly-assets)
- Уроки репозитория: плоская нашивка на кривой плите прорезается большим полигоном —
  нужна достаточная сетка (20×8 в V04); bevel шире толщины детали даёт нулевые грани;
  в approval_v11 нормали козырька заданы по углам граней **его материала**, а крупные n-гоны
  триангулируются до разрезания по материалу.

### 6.2 Риггинг и веса

- Source: **максимум 3 влияния на вершину**, сумма нормирована к 1; веса ниже порога
  StudioMDL отбрасывает (в стоковом ~5%) — поэтому в Blender крайний лимит ставить 3, а не 4
  (4 — дефолт Blender/Unity, не Source). Limit Total → Normalize All, после росписи — снова. [1](https://asfmcompile.com/blender-to-sfm/)
  [3](https://www.blendertutoring.com/blog/blender-rig-deforms-badly)
  [2](https://thunderysteak.github.io/model-into-sfm)
- Имена костей = имена вершинных групп 1:1, без пробелов/чужих символов; незавешенные вершины
  «замерзают» при движении скелета. Применять трансформации (Ctrl+A) до привязки. [1](https://asfmcompile.com/blender-to-sfm/)
- **Не копировать веса по числовому ID кости.** Sci-Fi study: у всех SMD 70 костей, но bind-матрицы
  расходятся до **31,9707°** (SO(3)-угол относительно `f_tunic.smd`, `R_Forearm`), у f02/female_02
  переставлены 4 индекса. Перенос — только по именам через source-bind → target-bind с проверкой
  на позах; привилегированные кости, иерархию и `$definebone` сохранять.
- Проектная практика: новые тканевые детали наследуют веса **барицентрической интерполяцией
  по ближайшему исходному треугольнику** (не inverse-distance — она давала скачки на туловище),
  максимум 3 влияния; жёсткие кожухи киборга — одним узлом к Spine2; уборы — жёстко Head1=1.
- Лимиты: GMod MAXSTUDIOBONES=256 (включая неявный корень), Source 2013 — 128; материалы:
  классический лимит 32, современный GMod StudioMDL поднял до 64 (V35 использует ≤39,
  FIX05 — до 48, uniform_v04 — 35–43: старые 32-слотовые компиляторы их не примут).
  [5](https://developer.valvesoftware.com/wiki/Skeleton) [2](https://thunderysteak.github.io/model-into-sfm)

### 6.3 Позы и проверка деформации

- Позировать **до** росписи весов и обязательно в худших позах: рука вверх/вперёд, глубокий
  сгиб колена/локтя, поворот головы, присед. Проблемы существуют только в позах. [2](https://app.cinevva.com/guides/blender-weight-painting-problems)
  [3](https://www.blendertutoring.com/blog/blender-rig-deforms-badly)
- Проектный strain-скрининг: ребро >1,6× или <0,55× при исходной длине ≥0,03 SU — только флаг
  осмотра, не приговор; нулевые/сумма весов OK ≠ нет пересечений (наколенник V03: растяжение
  перемычки 7,78× отвергнуто, но и rigid-Calf чашка на глубоком сгибе не принята).
- Межобъектные измерения — только BVH в **мировом** пространстве evaluated-вершин
  (локальный BVH давал ложные 47/57 единиц); контакт убор–голова в V13 меряется проникновением
  вершин и зазором обода (целевой 0,10 SU ≈ 2,5 мм).
- Аналитический LBS/BVH/лучи (GR-07 contacts, FIX05 pose-рендеры) — диагностика, не нативная
  анимация и не VPhysics: ragdoll-SMD с 101 одинаковым кадром прямо назван «не игровые клипы».
- Эталонные позные наборы: V03_TEST_* (neutral/head_turn/knee_flex/arms_up/torso_twist/jaw_open,
  fake user обязателен), FIX05 arms_forward/arms_up/crouch, GR-07 наборы check/contacts.

### 6.4 Текстуры, UV, запекание

- Финальный bake — только high→low после стабилизации геометрии: low с чистыми UV (острова
  в 0–1, без пересечений, плотность текселей ровная), **margin ≥16 px на 2K**, триангуляция как
  в движке, Cage/Extrusion по размеру детали, Selected→Active (low — активный последним),
  нормаль — Non-Color, tangent-space; зеркальные острова перед запеканием сдвигают +1.0 U. [5](https://quickpoly.com/blog/texture-baking-in-blender-high-poly-detail-on-low-poly-assets)
  [4](https://cada-edu.com/guides/what-is-a-normal-map-normal-mapping-for-game-artists)
  [2](https://www.meshy.ai/tutorials/bake-high-poly-to-low-poly-normal-map)
- Конвенция нормалей: Blender запекает OpenGL (зелёный вверх), Source — проверять отдельно
  (в проекте нормаль исходников инвертировалась под Blender; финальная конвенция в движке
  не верифицирована). PBR roughness/metallic не равны Source-параметрам напрямую.
- Проектный V03-bake (2048², 32836 вершин детализированной геометрии) прямо назван **пробным,
  не финальным high-to-low**; после V04 атлас устарел. После любой правки геометрии/UV старое
  запекание признавать мёртвым.
- UV-уроки: не Object-проекция для радужки (Eye_Stable_UV в V03–V04); острова не перекрывать;
  отсутствующий UV у части фурнитуры (73 объекта в V04) — открытый долг, а не норма.

### 6.5 VTF/VMT, QC/bodygroups, LOD/физика

- VTF: power-of-two, mipmaps генерировать; **одномиповый VTF обязан иметь NOMIP (0x0100) +
  NOLOD (0x0200)** — именно этот фикс (только поле flags, байты 20–23) починил 8 файлов V35
  и снял предупреждения StudioMDL. [1](https://developer.valvesoftware.com/wiki/VTF_(Valve_Texture_Format))
  [2](https://craftablescience.info/blog/posts/format_deep_dive_vtf/)
  [3](https://jamesiv.es/blog/making-sprays-in-browser/)
- **Строгий QC пользователя (USER_QC_RULES):** `$bodygroup`, `{`, `studio`/`blank`, `}` —
  каждая запись на своей строке, пустые строки внутри, регистр не менять, порядок вариантов =
  номера состояний bodygroup, сначала идёт дефолт; уплотнение в одну строку запрещено
  (именно оно дало `ERROR: unknown command "studio"` в V34). Блоки можно группировать по
  назначению целиком, не меняя состав/номера. Внешняя справка подтверждает семантику:
  blank — значимое пустое состояние, порядок определяет body value и множители. [3](https://asfmcompile.com/sfm-bodygroups-skins/)
- VRD-ловушка: в ошибке `Missing control bone` helper/driver печатаются наоборот;
  фикс V35 (`vrd_fix1`) убрал только namespace `ValveBiped.` в 12 ссылках `knee.vrd`.
- Коллизия — отдельный low-poly набор выпуклых кусков, никогда не рендер-меш;
  персонажу — `$collisionjoints`, пропам — `$collisionmodel` (+`$concave` при нужде),
  при «COSTLY COLLISION MODEL» упрощать меши, а не поднимать лимит без нужды. [1](https://asfmcompile.com/blender-to-sfm/)
  В проекте расхождение `$mass 0` vs `collisiontext totalmass 90` зафиксировано, не переписано вслепую.
- LOD — требование Source бесплатно не даётся: силуэт делают полигоны (нормаль силуэт не подменяет),
  у эмблем-пропов и монорельса LOD сделаны отдельными ступенями, у персонажей — открытый долг.

## 7. Сводные открытые блокеры

1. **Нативная сборка/игра не пройдена нигде**, кроме пользовательских логов обратной связи:
   StudioMDL/GMod/flex/анимации/ragdoll — NOT_RUN для civil_service, GR-07, Landa, монорельса, пропов.
2. **FIX05 погоны в движении FAILED** (`arms_up` пересекает китель) — главный визуальный блокер женщин.
3. Совместимость компиляторов по материалам: 48 (FIX05) / 35–43 (uniform_v04) / 39 (V35) слотов —
   нужен современный GMod StudioMDL с лимитом 64, старый 32 не подойдёт.
4. V35/дизайн: анатомия наколенника на глубоком сгибе, плечевой пояс исходной одежды,
   неоднозначные AU12/AU18 в VTA, экспорт ременной мимики, финал UV/LOD/bake.
5. Landa: портретное сходство не утверждено, шея v08 не примерена к телу/воротнику,
   рот/зубы/уши — WIP, ретопология не финальна.
6. GR-07: масса 170 и лимиты суставов — стартовые, не игровые; GLB-PBR ≠ Source Phong.
7. Глаза в Blender отображаются неполно (EyeRefract) — «белые глаза» на рендере не брак лица.

## 8. Правила продолжения работы (выжимка из дневников)

1. Начинать с MEMORY §1–4, 9–12 и профильного handoff ветки; не вести параллельных памятей.
2. Оригиналы не перезаписывать; новая версия — новая папка; одноразовые скрипты не перезапускать.
3. Перед правкой — хеши; при hardlink-стейджинге разрывать ссылку; после — SHA-сверка нетронутого.
4. QC — только в строгом пользовательском формате, diff каждого QC построчно.
5. Рендеры — со всех сторон (front/3-4/side/back/low), одинаковые камеры до/после,
   статичная галерея без JS-зависимости + прямые PNG.
6. Каждое замечание — строкой в журнал с причиной и действием; прогоны аудита 10–20 раз
   (урок arena/7fc), отчёт честно: `compiled: false`, если не запускался StudioMDL.
7. Пользовательская кобура V35 и 60 ремней FIX05 — заморожены; чужие ветки не трогать,
   force push не делать, ключи/токены в репозиторий не класть.

## Приложение. Машинная таблица веток (origin, 2026-12-22)

Формат: ветка | tip | дата | ahead of main | файлов в diff | последний коммит (сокр.) | главные папки diff.

```
arena/109385aa-gr...        | 5bef9ba | 2026-12-19 | 63  | 93   | GR-07 R11 limbs/helmet fittings        | projects/cyborg_reborn:84
arena/7fc2cdb4-gr...        | 0ccfc7d | 2026-12-22 | 80  | 627  | Пропы v9 трибуна без ступеней            | previews+ sources civil_service_2026-12-19, props/darkmatter
characters/civil-service-approval-v01            | bfd2894 | 2026-12-16 | 51 | 24   | holster A/B/C, headwear H1-H4 preview   | civil_service:23
characters/civil-service-approval-v02            | 38173b2 | 2026-12-16 | 52 | 44   | revised cap/pilotka, berets, holsters   | civil_service:43
characters/civil-service-approval-v03            | 37bb42c | 2026-12-16 | 53 | 74   | three military cap alternatives         | civil_service:73
characters/civil-service-c-visor-plus-12-5cm     | 3d24357 | 2026-12-17 | 54 | 85   | Variant C visor +12.5cm                 | civil_service:84
characters/civil-service-c-visor-trimmed-curved  | 0a24254 | 2026-12-17 | 55 | 96   | visor -3.5cm curved blunt               | civil_service:95
characters/civil-service-c-visor-shorter-3cm     | a26e71a | 2026-12-17 | 56 | 107  | visor another -3cm                      | civil_service:106
characters/civil-service-c-visor-shorter-3-5cm   | 8102a89 | 2026-12-17 | 57 | 118  | visor another -3.5cm                    | civil_service:117
characters/civil-service-headwear-v04-party-design-v01 | b0f37a5 | 2026-12-17 | 58 | 155 | leather band, party concepts #242424    | civil_service:154
characters/civil-service-headwear-v05-party-peaked     | 43feca4 | 2026-12-17 | 59 | 182 | peaked visor intersections, party caps  | civil_service:181
characters/civil-service-headwear-v06-integrity-fix    | b5c14d1 | 2026-12-17 | 60 | 204 | close crown-visor gap structural band   | civil_service:203
characters/civil-service-headwear-v07-unified-band     | a9fa178 | 2026-12-17 | 61 | 227 | curved low band unified with crown      | civil_service:226
characters/civil-service-headwear-v08-single-strap     | 64e3d62 | 2026-12-17 | 62 | 251 | single strap only, visor rear joint     | civil_service:250
characters/civil-service-headwear-v09-original-cap-visor-only | 88d8a82 | 2026-12-17 | 63 | 282 | original cap, visor only                | civil_service:281
characters/civil-service-headwear-v10-welded-visor-joint       | 8a472d7 | 2026-12-17 | 64 | 321 | weld visor into original cap            | civil_service:320
characters/civil-service-headwear-v11-original-inclination     | 2f56fb8 | 2026-12-17 | 65 | 362 | restore V09 inclination, Z-shift only   | civil_service:361
characters/civil-service-uniform-v01-first-3d-pass             | d1767c4 | 2026-12-17 | 66 | 413 | first tailoring meshes all depts        | civil_service:412
characters/civil-service-uniform-v02-full-roster               | 609cbbb | 2026-12-17 | 67 | 580 | 14 roster, 150 configurations           | civil_service:579
characters/civil-service-uniform-v03-clean-fronts-original-bands | cccb7ab | 2026-12-17 | 68 | 903 | clean fronts, original tall bands, 200  | civil_service:902
characters/civil-service-uniform-v04-printed-bands-close-cap-pin | 517a6d8 | 2026-12-17 | 69 | 1021 | printed party armbands, close cap pin   | civil_service:1020
characters/civil-service-uniform-v04-modular-bodygroups        | b9c208a | 2026-12-17 | 70 | 1078 | modular correction 70 QC, 200 presets   | civil_service:1077
characters/civil-service-uniform-v04-unified-compile-kit       | 41fff18 | 2026-12-17 | 70 | 1070 | unified compile kit, rigid Head1 caps   | civil_service:1069
characters/civil-service-female-government-armband-fit         | 7bbaf8d | 2026-12-17 | 71 | 1090 | female gov armband fit, 44 meshes       | civil_service:1089
characters/civil-service-female-government-armband-aligned     | 4213c0d | 2026-12-17 | 72 | 1104 | straighten upper panel, 44 meshes       | civil_service:1103
characters/civil-service-uniform-v04-complete-modular          | 93071ab | 2026-12-17 | 73 | 1172 | complete modular V04, 70 QC, 2972 states| civil_service:1171
characters/civil-service-uniform-fix01                         | 4e3f349 | 2026-12-18 | 74 | 1200 | partial fix01 eyewear/buttons/band       | civil_service:1199
characters/civil-service-uniform-fix02                         | 14cb0ea | 2026-12-18 | 75 | 1281 | FIX02 WIP 81 modules, female epaulettes  | civil_service:1280
characters/civil-service-uniform-fix03-female-print            | 012f28d | 2026-12-18 | 76 | 1333 | female-only upright print, 55 textures   | civil_service:1332
characters/civil-service-uniform-fix04-band-rim                | 40f4582 | 2026-12-18 | 77 | 1390 | band upper-rim geometry, 55 strip meshes | civil_service:1389
characters/civil-service-women-full-fix04                      | 49d7492 | 2026-12-18 | 78 | 1400 | women-only FIX04 11x6=66 QC              | civil_service:1399
characters/civil-service-party-men-only-full                   | 6edb15c | 2026-12-18 | 79 | 1410 | PARTY men only m04/m07/m09               | civil_service:1409
characters/civil-service-women-full-fix05                      | 1f408a9 | 2026-12-21 | 340 | 7823 | V13 verified, men separate, rank open    | civil_service:7822
characters/heads-christoph-waltz-landa-wip-v01                 | d18ce87 | 2026-12-18 | 74 | 1185 | WIP01 cage/eyes/test rig                 | civil_service:1171 + heads:13
characters/heads-christoph-waltz-landa-wip-v02                 | 276d33d | 2026-12-18 | 75 | 1199 | WIP02 multiview, nostrils, blink         | civil_service:1171 + heads:27
characters/heads-christoph-waltz-landa-wip-v04                 | af1d716 | 2026-12-18 | 76 | 1212 | WIP04 unified head-neck-pinna            | civil_service:1171 + heads:40
characters/heads-christoph-waltz-landa-wip-v05                 | 22995e5 | 2026-12-18 | 77 | 1249 | WIP05 cranial volume, face preserved     | civil_service:1171 + heads:77
characters/heads-christoph-waltz-landa-wip-v06                 | 918d1c3 | 2026-12-18 | 78 | 1276 | WIP06 swept locks, hair fibres           | civil_service:1171 + heads:104
characters/heads-christoph-waltz-landa-wip-v07                 | b2dab7b | 2026-12-18 | 79 | 1311 | WIP07 posterior excess reduced           | civil_service:1171 + heads:139
characters/heads-christoph-waltz-landa-wip-v08                 | 5fb25a4 | 2026-12-18 | 80 | 1336 | WIP08 neck-only correction               | civil_service:1171 + heads:164
characters/heads-christoph-waltz-landa-wip-v09                 | 4d7c049 | 2026-12-18 | 81 | 1371 | WIP09 cheek/ears/hair silhouette         | civil_service:1171 + heads:199
main                                                            | 499b6fa | 2026-12-19 | 0  | 0    | Create SpecialFolderOriginals            | —
props/cyberpunk-monorail-v01                                    | a53a856 | 2026-12-16 | 62 | 2732 | Railway V07.4 doors/physics, 71 models   | projects/cyberpunk_monorail:2715
study/scifi-citizens-v4-female                                  | 18eba55 | 2026-12-16 | 51 | 411  | female assets audit, unchanged sources   | studies/scifi_citizens_v4_female:410
```
