# Сводное Markdown-наставление будущим агентам

Полная сводная копия разделов проверенной передачи. Активная модельная база — V12,10 персонажей/60QC, без Wraith. Старые записи ниже — история, а не разрешение восстановить исключённого персонажа.

[Проверенная публикация по папкам](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12) · [Исходники текущего пака](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current) · [238 частей/коммитов](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/PUBLICATION_CHUNKS.md).

Проверено5523 Git-файла/указателя и652 уникальных бинарных объекта обратным скачиванием SHA256. Это не приёмка StudioMDL/GMod: ограничения перечислены ниже.



---

# Документ: 00_START_HERE.md

# Передача проекта будущим агентам — женский FIX05

Здесь отдельно опубликованы **развёрнутые исходники по папкам**, все сохранённые рабочие скрипты/отчёты/логи, исторические контрольные точки и наставление в Markdown.

1. [AGENTS.md](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/AGENTS.md) — обязательные ограничения и порядок работы.
2. [CURRENT_STATE.md](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/CURRENT_STATE.md) — текущий состав и проверенный базовый снимок.
3. [KNOWN_ISSUES.md](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/KNOWN_ISSUES.md) — открытые проблемы, что НЕ принято.
4. [RECOVERY_AND_CHECKS.md](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/RECOVERY_AND_CHECKS.md) — получение частей, проверки, восстановление.
5. [LINKS.md](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/LINKS.md) — актуальные и исторические публикации.
6. [WORKBENCH_MAP.md](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/WORKBENCH_MAP.md) — карта всех наработок.
7. [Полная сохранённая хронология](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/workbench/notes/WORK_STATE_HEADWEAR_REWORK.md) — детали решений/ошибок/точных хешей; читать как историю, последнее состояние приоритетно.

## Главное
**Актуальный пак: V12,10 персонажей,60 QC, БЕЗ Wraith.** Текущая модельная база в [source_current/](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current). История с Wraith и отвергнутыми скальпами сохранена ТОЛЬКО как рабочая история, не входит в активный пак.

Данные source_current в точности соответствуют полному архиву V12 из коммита `d1944f63636362816458529856bae7c17002a046`. Эта передача не меняет модели, ремни, кобуры, UV, веса или материалы и не является новой игровой/визуальной приёмкой. Полный список частей/коммитов появится в PUBLICATION_CHUNKS.md, итоговая проверка — в PUBLICATION_VERIFICATION.json. До статуса COMPLETE в последнем файле выгрузка могла быть промежуточной.

[Текущий полный ZIP и публикация V12](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/d1944f63636362816458529856bae7c17002a046/projects/civil_service/female_fix05_full_sources/without_wraith_v12). Весь ZIP остаётся удобным готовым снимком; здесь те же исходники доступны отдельно по персонажам, ведомствам и общим материалам.



---

# Документ: AGENTS.md

# Наставление будущим агентам

Область этой передачи — женский FIX05. Начинайте с [00_START_HERE.md](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/00_START_HERE.md), [CURRENT_STATE.md](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/CURRENT_STATE.md), затем [KNOWN_ISSUES.md](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/KNOWN_ISSUES.md). Это указания по проекту, не утверждение о готовом игровом релизе.

## Авторитетное текущее состояние
- Рабочая модельная база — **source_current/**, точная развёрнутая копия опубликованного V12. **10 персонажей ×6 ведомств =60 QC. Wraith полностью исключена по прямому указанию пользователя.** Не возвращать её из истории без нового явного разрешения.
- MODEL IDs: female_01/02/03/04/06/07, female_fang, female_hawke, female_rochelle, female_zoey. Не перенумеровывать их и не придумывать female_05.
- MODELS.json, CURRENT_ROSTER.csv и действующий manifest в source_current определяют состав, не старые логи, старые количества11/66 и не исторические архивы.
- Сборочный список брать ТОЛЬКО из source_current/MODELS.json. Никогда не собирать все QC рекурсивным glob по всей передаче: история содержит исключённые модели.
- workbench/ — сохранённые наработки, НЕ текущая сборочная база. Там есть отвергнутые/удалённые варианты и устаревшие тексты NOT_PUBLISHED/ACCEPTED/READY. Не переносить их статусы на актуальную модель.

## Что пользователь запретил портить
1. Оставшиеся60 ремней приняты и заблокированы: сверять SHA из source_current/qa_reports/without_removed_character_v12/USER_ACCEPTED_BELTS_RETAINED.json. Не править кобуры ради подгонки ремня; использовался адаптер на самом ремне.
2. Мужские модели, FIX04 и их повязки не менять; киборги отложены. Army без повязки.
3. Не удалять тканевый воротник и Ribbons. Не перекрашивать общие текстуры лица/юбки/обуви ради ног. Сохранять подол, UV, веса, все варианты, pants2/3. Проверять оба типа обуви под одним светом относительно лица/кистей.
4. Нужны настоящие отдельные меши уборов под внешние волосы. Headwear0 пустой,1/2/3 — базовые уборы,4/5/6 — реальные копии. Дубликат причёски не заменяет копию убора. Имя beret не гарантирует, что файл содержит именно берет: смотреть геометрию/материалы.
5. Не поднимать целиком берет для сокрытия пересечений и не срезать исходные волосы. Сохранять козырёк, тулью, эмблемы/канты и жёсткие веса Head1=1 у уборов. Подгонка индивидуальная по каждому владельцу; встроенные волосы не превращать в вымышленные внешние.
6. Родные головы/лица/основные причёски оставшихся моделей без прямого нового разрешения не менять. Hawke сейчас сохранена как V10, это не новая визуальная приёмка. Hair7 Hawke — отдельная короткая база, не старый гладкий скальп.
7. Ранги — реальные17 вариантов00–16, не переименование одинакового меша. Army — исходный набор V35, не V16. Сохранять рельеф, крепёж, UV и деформации, не зеркалить рисунки.
8. Порядок bodygroups и существующие body-множители оставшихся моделей не менять молча. При новых количествах пересчитать числовые множители/пресеты и явно описать несовместимость сохранений. Удаление Wraith НЕ изменило эти значения для остальных.

## Проверки и честность
- Источники и checksum PASS не равны StudioMDL/GMod. Native compile/game/flex не пройдены. Rank motion остаётся FAILED. Старый лимит32 материалов против фактических48 не подтверждён.
- Нужны одинаковые камеры спереди/сбоку/сзади/сверху, с/без внешних волос,17 рангов на обоих плечах,20 оставшихся вариантов юбок, поворот/наклон головы, руки вперёд/вверх и присед. Повязки проверять отдельно.
- Белые глаза в ранних Blender-изображениях — неполное отображение EyeRefract; поздние Wraith-превью показывали исходную синюю радужку приближённо, без правки файлов лица/глаз. Рендер не объявлять игровым скриншотом.
- Нельзя выдавать черновик за принятую финальную модель. Не спрашивать пользователя снова «продолжать ли», если продолжение уже поручено; вопросы о действительно неизвестном стиле допустимы по необходимости.

## Работа с файлами/историей
- Не запускать старые install/restore/publish/patch скрипты автоматически. Многие ожидают старые4 состояния или конкретный BASE commit, повторное применение меняет форму накопительно либо возвращает исключённого персонажа.
- Тяжёлые промежуточные каталоги /var/tmp могли исчезать между сессиями. Они не источник истины. Используйте развёрнутые текущие файлы, manifests и опубликованные ссылки.
- При hardlink-стейджинге перед изменением файла разрывать ссылку, иначе портится эталон. Делать отдельную копию/ветку и снимать хеши до изменений.
- Не включать ключи, токены, .env, .git/config или закрытую auth-конфигурацию в коммиты/архивы. В историческом коде приватные пути заменены __SET_* / __REDACTED_*; их нельзя использовать как рабочие настройки.
- Пользователь просит публикации на GitHub и полные редактируемые исходники. При порученной публикации сохранять историю, не делать force push, проверять remote HEAD и не трогать чужие ветки. Давать конкретные ссылки и явно указывать незакрытые ограничения.



---

# Документ: CURRENT_STATE.md

# Текущее состояние

## Авторитетная база
- Опубликованный пак V12: `d1944f63636362816458529856bae7c17002a046`;10 персонажей /60 самостоятельных QC.
- ZIP: `CIVIL_SERVICE_WOMEN_10_CHARACTERS_6_DEPARTMENTS_FIX05_WITHOUT_WRAITH_V12_FULL_SOURCES_WORKING.zip`.
- SHA256: `429ad59abfcc4458276b7934599dcd2b48731bc50f20ea80b3ea8086c068bdad`; размер1,342,009,754 байта.
- Внутри4605 файлов,4604 записи manifest,0дубликатов. Все файлы проверены локально; архив после загрузки скачан обратно и проверен. Здесь source_current является точной распакованной копией.

## Состав
female_01, female_02, female_03, female_04, female_06, female_07, female_fang, female_hawke, female_rochelle, female_zoey. Ведомства FG/ORPO/Gestapo/Komitet/Army/Party, по10QC на каждое.

Wraith удалена по прямому указанию пользователя из всех6 ведомств, каталогов, пресетов, миграций и списка сборки. Её уникальные исходники/материалы/изображения не входят в source_current. Общие ресурсы оставлены, если нужны другим. При старой установке игры старые .mdl/Lua нужно удалять/отключать отдельно — исходный ZIP не деинсталлятор.

Остальные10 персонажей и их модельные записи/пресеты/числовые body-значения сохранены. Не менялись меши/QC/UV/веса/материалы/текстуры/причёски/уборы/кобуры/повязки оставшихся.60 принятых ремней совпадают с замком SHA. При исключении проверены2441 входной файл и314 достижимых материальных ресурсов, default compile dry run выдаёт60 команд, удалённый ID отклоняется.

## Что действительно проверено
- Структура всех60QC, локальные входы и определения материалов, согласованность каталогов/состояний.
- Математика пресетов/множителей оставшихся моделей, отсутствие новых переименований IDs.
-50 непартийных семейств с17 исходными рангами,10Party blank-only; Army без повязки.
-60 замков ремней, сохранность остальных данных; max48 материальных слотов.

## Что не подтверждено
StudioMDL/GMod/native flex/полная нативная анимация/производительность — NOT_RUN. Rank motion — FAILED, не исправлен фактом удаления Wraith. Остальные посадки/позы/материальные ограничения см. KNOWN_ISSUES.md. Публикация и checksum не означают пользовательскую визуальную приёмку.



---

# Документ: KNOWN_ISSUES.md

# Открытые замечания и границы приёмки

- Локальный контакт/пятно на боковине берета female_03 остаётся открытым.
- Кромки внешних волос female_04/Hawke у задней части кепи/берета и другие мелкие посадки требуют точечной проверки. Нельзя закрывать их поднятием всего убора или удалением исходных волос.
- Полная Party/все сочетания/позы всей оставшейся коллекции не закрыты. Частичные картинки одного владельца не доказывают совместимость всех10.
- Погоны в движении FAILED: ранее были существенные пересечения в arms_forward/arms_up на представительных FG/Army рангах00/09/16. Точные старые цифры/логи сохранены в истории и текущем retained rank-motion report. Не маскировать это проверками в rest-позе.
- Звёзды рангов09–12 восстанавливались из подлинного07-шаблона того же проекта; это раскрытое, не получившее новой приёмки решение, не считать автоматически утверждённым.
- Фактический максимум48 материалов превышает старый32-слотовый предел. Совместимость конкретного StudioMDL не установлена. Нативный компилятор и GMod не запускались; не обещать рабочий игровой релиз.
- Исходные игровые eye/hair shader в Blender отображались неполно. Поздний показ оригинальной синей радужки — только упрощённая визуализация EyeRefract по родным текстурам/QC, не правка лица и не точная проверка игрового шейдера.
- Исторические Wraith: V5 egg-shaped smooth caps отклонены; V10 её тяжёлый зачёс/пятно макушки признаны неудачными; V11 короткий crop затем полностью исключён пользователем вместе с персонажем. Не пытаться «довести» её в активном паке без нового запроса.
- Киборги отложены. Мужчины/FIX04 не входят в эту доработку и не должны меняться.

## Как не повторить ошибки
Не путать «есть замкнутый шов/хеши/много полигонов» с хорошим силуэтом и волосами. Показать реальный рендер, оценить каждую голову, стыки и материал. Не считать analytical LBS/BVH/roof-rays полноценной нативной/визуальной приёмкой. Не использовать неподходящие пересчёты по одной общей эллипсоидальной голове для всех.

Ранее отмечались: filename beret с одной причёской; повторяемые/неидемпотентные patch-скрипты; partial refit отчёт, ошибочно заменивший полный; OOM при параллельных тяжёлых рендерах/denoise; приватные temp-каталоги исчезали между сессиями. Исторические журналы сохранены, а не выданы за действующие результаты.



---

# Документ: RECOVERY_AND_CHECKS.md

# Получение частей, проверки и безопасное восстановление

## Брать исходники по папкам
Эта папка находится в `projects/civil_service/female_fix05_full_sources/agent_handoff_v12` ветки `characters/civil-service-women-full-fix05` репозитория `https://github.com/DrStrasse/GroennerlandBackUpRepo`. Используйте sparse checkout/partial clone, а не старые runtime-кэши. Бинарные VTF/PNG/PDF/архивы хранятся через Git LFS; SMD/QC/VTA и код — обычные Git-файлы, кроме действительно слишком больших файлов.

Пример (замените WORK на свою папку):
```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --filter=blob:none --no-checkout --single-branch --branch characters/civil-service-women-full-fix05 https://github.com/DrStrasse/GroennerlandBackUpRepo.git WORK
cd WORK
git sparse-checkout init --cone
git sparse-checkout set projects/civil_service/female_fix05_full_sources/agent_handoff_v12
git checkout characters/civil-service-women-full-fix05
git lfs pull --include="projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/**" --exclude="projects/civil_service/female_fix05_full_sources/agent_handoff_v12/workbench/history/**"
```
Для одной головы/ведомства выбирайте `source_current/modelsrc/<model>/common` + нужную папку ведомства; зависимости материалов смотрите в QC `$cdmaterials` и VMT, не удаляйте общие ресурсы по названию. Для гарантированно полного набора удобнее весь source_current или проверенный ZIP V12.

## Автономные проверки
Из source_current:
```bash
python verify_sources.py
python compile_all.py
python tools/short_hair_v10/rebuild_texture_masters.py --verify-only
```
Первая команда проверяет4604 записи/размеры/хеши. Вторая только печатает60 команд, не запускает StudioMDL. Третья проверяет сохранившиеся PNG→VTF мастера Hawke (NumPy/Pillow). Для actual compile нужны ваши легальные StudioMDL/game paths и явный --run; успешная компиляция ещё не игровая приёмка.

## Эталоны и откат
Сначала сделать отдельную копию source_current или новую Git-ветку. Зафиксировать SHA и перечень изменений; перед записью разрывать hardlink. После правок повторно проверить все локальные ссылки/состояния и защищённые активы. Не перезаписывать старые опубликованные ZIP/PDF и не менять историю force push.

Авторитетный полный ZIP и SHA находятся в LINKS.md/CURRENT_STATE.md. Старые restore_local_wraith_v11/restore_current_for_short_base/install_dual_headwear и похожие скрипты относятся к другим базовым версиям. Они могут восстановить Wraith/не тот состав/повторно сжать геометрию. Читать как историю, не запускать на текущем паке.

## Секреты и среда
В выгрузке нет ключей, токенов, .env или auth-каталогов. Исторические auth-path ссылки заменены __SET_* / __REDACTED_*. Если действительно нужна новая публикация/восстановление из закрытого ресурса, используйте собственную разрешённую конфигурацию. Не копируйте секреты в коммиты/логи. Скрипты workbench сохраняют исходные /var/tmp и соседние пути; это не сертифицированная переносимая one-click сборка. Поддерживающие generic Python-модули сохранены рядом, но пути/версии всё равно проверять вручную.



---

# Документ: LINKS.md

# Ссылки и контрольные точки

- [Текущий пак без Wraith — V12](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/d1944f63636362816458529856bae7c17002a046/projects/civil_service/female_fix05_full_sources/without_wraith_v12) — `d1944f63636362816458529856bae7c17002a046`.
- [V11 — Wraith позже исключена, история](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/027415a1fb2cdf765831f13e3f505f2519c48504/projects/civil_service/female_fix05_full_sources/rework_wraith_short_crop_v11) — `027415a1fb2cdf765831f13e3f505f2519c48504`.
- [V10 — Hawke сохранена, Wraith отвергнута](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/0c44005207d101de1de6a559f5b7bbd6c4be337c/projects/civil_service/female_fix05_full_sources/rework_short_hair_v10) — `0c44005207d101de1de6a559f5b7bbd6c4be337c`.
- [V8c — исторические уборы/отклонённые smooth caps](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/9db453fe8fd081ba97299338f5aee3564ca919cd/projects/civil_service/female_fix05_full_sources/rework_dual_headwear_scalps_v8c) — `9db453fe8fd081ba97299338f5aee3564ca919cd`.

- [Ранний FIX05, до раздельных уборов](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/88e526936eefaeaa80762a15493addb528401e80/projects/civil_service/female_fix05_full_sources) — история, не текущие головы.
- [Известный исходный commit FIX04](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/49d74926ece19bb19d1035e87cc4d646aa17538c) — не модифицировать.
- [Известный commit спецификации](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/52f6995f060fe23907c302bf9a1b67b4ceeaef0e) — исторический контекст; новое указание удалить Wraith приоритетно для состава.

## Текущие локальные доказательства в этой передаче
- [Текущий состав](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/CURRENT_ROSTER.csv), [MODELS](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/MODELS.json), [индекс60QC](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/INDEX.md).
- [Текущий статус](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/NATIVE_ACCEPTANCE.json), [текущая QA](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/qa_reports/without_removed_character_v12), [60 ремней](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/qa_reports/without_removed_character_v12/USER_ACCEPTED_BELTS_RETAINED.json).
- [Manifest исходников](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/FILES_SHA256.json), [правила удаления старой установки](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/REMOVAL_MIGRATION.md).
- [История рабочих заметок](https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/workbench/notes/WORK_STATE_HEADWEAR_REWORK.md), [отчёты](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/workbench/reports), [журналы](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/workbench/logs), [чекпойнты](https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/e30deb7dd8aede04b32a8122fdd5056fac303862/projects/civil_service/female_fix05_full_sources/agent_handoff_v12/workbench/history/checkpoints).

Все старые ссылки/квитанции внутри workbench относятся к своему моменту. Текущая модельная база — V12 без Wraith. Публикации подтверждают наличие файлов/хеши, а не визуальную/игровую приёмку.



---

# Документ: WORKBENCH_MAP.md

# Карта наработок

| Папка | Что внутри | Как использовать |
|---|---|---|
| source_current/modelsrc/<model>/common | текущие общие меши/анимации конкретного оставшегося персонажа | рабочая модельная база |
| source_current/modelsrc/<model>/{fg,orpo,gestapo,komitet,army,party} | отдельные QC, одежда, реальные ранги, базовые/внешне-волосные уборы | брать вместе с common и материальными зависимостями |
| source_current/addon/materials | текущие VMT/VTF, общие и модельные ресурсы | Git LFS для бинарных файлов; не вырезать общие по догадке |
| source_current/texture_sources и textures | имеющиеся редактируемые PNG-мастера и исходные текстурные входы | не все старые VTF имели PNG-мастера; можно декодировать helper-скриптом |
| workbench/code | все сохранённые рабочие Python-скрипты | исторические, частично sanitised; не запускать слепо |
| workbench/reports/current_v12 | записи удаления/публикации актуального набора | вместе с CURRENT_STATE, не вместо manifest |
| workbench/reports/historical | QA/fit/pose/build/upload-данные старых стадий | статусы действуют только для своей версии |
| workbench/notes | все сохранённые Markdown/TXT заметки | полная хронология; старые команды/числа могут быть устаревшими |
| workbench/logs | отдельные текущие и исторические журналы | приватная конфигурация/подписанные query redacted |
| workbench/history/reviews | прежние JPG/PDF, включая отвергнутые варианты | НЕ текущий состав, не приёмка |
| workbench/history/checkpoints/archives | сохранённые небольшие контрольные архивы | приватные строки внутри при необходимости sanitised; оригинальный/публичный SHA в inventory |
| workbench/history/checkpoints/unpacked | те же исторические редактируемые входы по папкам | могут содержать Wraith — не возвращать в активный пак |
| workbench/uniform_fix02,uniform_v04_modular,approval_v06 | нужные generic helpers из соседних папок | справочные зависимости, не изменение мужчин/других паков |

История сохранена отдельно сознательно: пользователь попросил все наработки, но одновременно исключил Wraith из активного пака. Эти требования не противоречат друг другу. source_current содержит только оставшихся10 персонажей, история не участвует в текущем compile_all.

Скрипты лежат плоско в code для сохранения имён и перекрёстных импортов. Тематический индекс — code/README.md. Полный машинный список с SHA, происхождением и redaction-флагами — EXPORT_INVENTORY.jsonl. Итоговые части/коммиты — PUBLICATION_CHUNKS.md. Отчёт sanitisation — SANITIZATION_REPORT.json.



---

# Документ: workbench/notes/WORK_STATE_HEADWEAR_REWORK.md

# Current working rework: dual V8c hats + approved removable V5 scalps

## Binding user scope
Actual original hats fit each native head without external hair (or integrated native hairstyle); actual *_hair.smd hat duplicates fit external hair. No excessive longitudinal stretching, no whole-beret lift or cutting base hair. Original heads/faces/hairstyles and owner holsters unchanged. Accepted belts LOCKED (66 SHA256). User explicitly selected `add_separate_scalps`: Hawke/Wraith additive removable scalp only for hair-off; do not ask again. No new model handoff until headwear finished.

## Runtime / actual current files
P=/home/user/projects/civil_service/female_fix05
R=/var/tmp/gr_female_fix05
B=R/baseline_FIX04; K=R/candidate; H=R/head_dual_v8.
A fresh runtime originally erased all old R/V7 files. Exact FIX04 and published FIX05 were restored and manifest-verified:3809/4759 baseline/candidate files. `restore_published_for_dual_rework.py`, restore_for_scalps.log, process-ffc63099 succeeded. The OLD snapshot remains preserved; a NEW working snapshot has now been published (see publication section).
Now K ACTUALLY contains the reconstructed dual V8c geometry, NOT just restored published assets. 66QC headwear0blank,1/2/3 actual hat_peaked/cap/beret.smd,4/5/6 actual *_hair.smd hats.198 extra actual hat files.42 fitted hairstyle variants in two FG/Party families, copied into126 department files. Mesh sync522 files, accepted belts all66 SHA PASS. `HEADWEAR_DUAL_V8_GEOMETRY_SYNC.json`.
H has132 actual hat SMD +42 adapted hairstyle SMD =174 inputs, current hashes `HEADWEAR_DUAL_V8_CURRENT_GEOMETRY_MANIFEST.json`. DO NOT mistake old V7 reports or paths for current geometry.

## Approved scalp implementation
- `build_removable_scalps.py` now V5 geometry/material method. Earlier V1/V2 generated visible grooves and were REJECTED internally. Final shape uses owner-sized asymmetric-front cranial ellipsoid + fixed native opening seam and interior fairing; skin tone from actual upper cranial seam atlas, separate new VMT/VTF. No source head/face atlas changes.
- HAWKE4550 triangles,130 refined seam vertices, top69.35; WRAITH4515/129/top69.10. Generated to R/scalp_sources/modelsrc/{owner}/common/fix05_bare_scalp.smd and separate owner materials.
- ALL SIX final new SMD/VMT/VTF files ALSO PERSIST under P/SCALP_WORKING_INPUTS, SHA in SCALP_WORKING_INPUTS.json. This is not a full/final model delivery.
- Integrated into12QC as **Hair7** (8 states total). This is an exclusive complete-bare-head option, never combined with external hairstyle. Original Hair0..3 and original native heads untouched. Legacy blank states retained, so use new Hair7 complete-bare presets, not old open-head blanks.
- Installer recalculated catalogs/66 BODYGROUPS/CSV/body multipliers/presets/compatibility/migrations ONCE from authentic restored published4-headwear metadata. Published4->new7 headwear for66QC; Hair7->8 for12QC. Original group order unchanged. `REMOVABLE_SCALPS_INSTALL.json`, REMOVABLE_SCALPS_STATUS.json.
- `audit_removable_scalp_seams.py` analytic source LBS rest/head_turn35deg/head_tilt20deg/arms_forward/up/crouch12 owner-pose rows. Max seam discrepancy4.987699736098499e-6SU; native animation/flex NOT accepted.
- Rest scalp review render V5 eight images in R/scalp_review_v5. Native headwear four-view sheets for both scalp owners read. Head-turn/tilt front/side8 panels rendered and ALL READ, no reopened upper/rear cranium visible. Pre-existing Wraith dark face/neck texture areas deliberately preserved. Eyes/hair Blender shaders approximate; no face texture edits.

## Source checks / actual completed processes
- Current `preflight_dual_sources.py` PASS66QC/55 distinct17-rank families/max48 materials/protected2835, latest preflight_dual_v8c.log. Protected original heads/Hair/Ribbons/owner holsters/pants/bands verified. Material/source correctness only, not StudioMDL/game.
- Current V8C `HEADWEAR_DUAL_V8C_BASE_ACCESSORIES.json` and ...HAIR...:66 rows each, ALL accessory-overlap counts0 for glasses/Headset. Heads/hair still have opening contacts; diagnostic is not visual/native acceptance.
- Current geometry and accepted66 belts SHA reverified after all patches.
- All started work completed exit0; NO background work remains. Latest publication pipeline process-daa83523 EXIT0 (restore github-2f1a9648 EXIT0).
- Restore process-ffc63099; scalp build hawke-wraith-1fe4d133; V5 rest render process-ba1900da; compact132 hats process-43827f3b;42 subdivided hair process-f883dd35; base44 renders11-f1afee73; external28 renders process-9e97e5a2; V8b base/copy-refit processes process-4addbc58/process-8e593009; V8b sync/preflight process-e26280b4; V8b hair/accessory process-5fdeb78b; V8c refit/sync/preflight/16renders/accessory process01-03-35c42570; scalp8 pose renders hawke-wraith-5b856e92. All EXIT0.

## Individual visual results — STILL NOT FINAL
`HEADWEAR_DUAL_V8_VISUAL_REVIEW_STATUS.json` is current per-owner status, replaces old V7 findings as current evidence. Read all11 native four-view sheets and7 external-hair sheets, plus corrections01/03/Fang.
- Hawke/Wraith missing-cranium blocker now ADDRESSED by removable scalp. Original heads untouched. Scalp owner native four-view and source head-turn/tilt reviewed.
-01 cap former front-band kink removed by coherent compact seating; rear locally extended. Current V8c cap substantially improved in all4 views. Beret tiny rear native-hair edge needs close verification. External rim exits still need final alpha/native check.
-03 native/external beret: tiny dark native head/hair patch REMAINS on left wall/top despite localx patches. Must fix locally, do not call passed. Accessory overlap0 after patches.
-04 external hair: rear tuft/kink at cap/beret boundary still needs local copy conformation.
-Hawke external hair: rear card flares/tufts at cap/beret still need individual conformation. Do NOT add scalp to hair-on.
-Fang native rear beret prominent intrusion removed by V8b local rear patch; all4 native+external views read. Final alpha/native/pose review still open.
-02/06/07/Rochelle/Zoey no obvious huge clipping/elongation in current source sheets; this is NOT native/final acceptance.06/07/Rochelle/Zoey integrated hairstyles untouched, actual hat duplicates intentionally same fit.
-Party final11 native+7external visual sheets NOT rerun for V8c. Updated full headwear/hair poses beyond scalp owners not complete.
-Rank motion remains FAILED and untouched. Native StudioMDL/GMod NOT_RUN. NEW full V8c working archive published at9db453fe8fd081ba97299338f5aee3564ca919cd; visual/native acceptance still FALSE.

## Reconstruction if transient R disappears AGAIN
Persisted scripts and scalp6files are the source of truth. Restore exact archives with existing authenticated SSH443/LFS helper (never print/package credentials). DO NOT re-extract over a mutated K and then confuse it for the published baseline.
Efficient deterministic geometry sequence, Blender4.5.9 -b -t1 --python-exit-code1, OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1:
1 Restore B and truly published K; verify archive and manifests. Or if B/K already current, DO NOT restore/reinstall metadata unnecessarily.
2 Restore P/SCALP_WORKING_INPUTS/{modelsrc,addon} into R/scalp_sources, or rebuild_removable_scalps.py (actual script name **build_removable_scalps.py**).
3 Run `rebuild_dual_headwear_singlepass.py` in Blender. Reconstructs explicit11 owner compact profiles +local roof/contact constraints INCLUDING approved scalp,132 hats in head_dual_v8. This replaces old multi-directory v2..v7 pipeline and saves storage. It is NOT an accepted visual fit simply because numerical samples0.
4 Run `patch_v8_visual_findings.py` ONCE:01/03/Fang local beret corrections and coherent01 cap reset. Then `patch_v8c_rear_seating.py` ONCE:01 cap/beret rear and03 extra wall. These scripts apply additive deltas: do not rerun over already-patched H.
5 Run `refit_subdivided_hair_copies.py` over all owners. Adaptive longest-edge subdivision <=.48SU in original contact region; interpolated UV/normals/skin weights. Native hairstyles untouched.42 copies. Surface conformation still has open visual blockers above. MODELS filter overwrites its report with only that filtered run! Use full current174 hash manifest for complete inventory; final latest per-pass report only12 entries is not missing geometry.
6 ONLY on truly restored published K run `HEAD_ROOT=head_dual_v8 ADD_REMOVABLE_SCALPS=1 python install_dual_headwear.py` ONCE. It installs198 extra actual hat files, fitted hair,6 scalp assets,12 Hair7 states, recomputes all body metadata with authentic published4-state provenance.
7 Later geometry-only changes use `sync_dual_working_geometry.py`, never rerun installer over7-headwear K (would corrupt published4 migration provenance). It handles department header/material remapping and522 files, verifies66 accepted belts unchanged. Rerun preflight.
8 Render with render_headwear_dual.py HEAD_ROOT=head_dual_v8 FIT_ROLE=base/hair STAGE=unique. Optional MODELS, DEPT=party, POSE=head_turn/head_tilt, VIEWS. Renderer now supports proper source-skeleton poses and automatically adds scalp only for native/bare roles. Cache and no denoise; NEVER two render jobs together on2GB RAM. render_removable_scalps.py supports SCALP_REVIEW_DIR. Compose via compose_dual_review_sheets.py.
9 Accessory audit HEAD_ROOT=head_dual_v8 FIT_ROLE=base/hair ACCESSORY_REPORT=uniquejson audit_final_headwear_accessories.py. Native acceptance remains separate.

## Publication / storage
**NEW full standalone working-source publication COMPLETE and remotely re-downloaded/hash-verified:** commit9db453fe8fd081ba97299338f5aee3564ca919cd, same branch characters/civil-service-women-full-fix05, path projects/civil_service/female_fix05_full_sources/rework_dual_headwear_scalps_v8c.
Receipt GITHUB_PUBLICATION_DUAL_V8C.json; ZIP CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_DUAL_HEADWEAR_SCALPS_V8C_SOURCES_WORKING.zip,1469132631 bytes,5013 members/5012 manifest files/0 duplicates, SHA256e4d09c04df8e09a25c0917e45af1aa7ab5195c958a736e6ee5feedb4d4770c00. Archive and8 current scalp JPEG LFS downloads verified by full SHA256 after push.20 Git files changed,9 LFS artifacts. Other branches, FIX04, men and old archive untouched. Label explicitly WORKING/NOT_FINAL;03/04/Hawke fit issues, Party/poses, rank-motion FAILED, StudioMDL/GMod NOT_RUN disclosed.
OLD pre-dual archive remains at parent commit88e526936eefaeaa80762a15493addb528401e80 and root parent folder as history. Root README now points to new V8c subfolder. Original GITHUB_PUBLICATION.json intentionally remains historical; use GITHUB_PUBLICATION_DUAL_V8C.json for latest.

Latest runtime restoration/reconstruction exactly matched ALL174 previous geometry hashes. reconstruct_dual_for_publication.py -> package_dual_v8c_working_sources.py -> publish_dual_v8c_github.py all exited0. Current K is PACKAGED current V8c, no longer merely pre-package staging. Its root FILES_SHA256/docs/NATIVE_ACCEPTANCE/receipts now current. Old review/fix05 and qa_reports/fix05 were moved into explicit history_published_FIX05_before_dual_headwear folders. Current QA/review in dual_headwear_scalps_v8c folders. Do not rerun package script blindly: its historical moves require pristine layout.
Current R/archives holds exact baseline754611213B and published1076165425B archives, hashes in existing publication receipts. Last disk R~3.3GB free, home~754MB free. New ZIP under R/publication_dual_v8c is hardlinked into /var/tmp/gr_female_fix05_v8c_github/repo and its LFS object; no need to redownload unless runtime resets. P current~122MB regular-file bytes, near128MB snapshot cap: do not copy large renders/PDF/new geometry dumps into P.6 scalp assets protected persistently;174 hats/hair reconstruct via scripts and exact hash manifest.
Main80560741B FIX05_FITTING_INPUTS_CHECKPOINT.zip remains P. Obsolete12880047B rank checkpoint previously copied+SHA verified then unlinked from P, transient copy subsequently lost across runtime. Current rank inputs remain published archive; do not pretend rank checkpoint still exists.
K metadata/manifests/docs were refreshed for the new WORKING publication. Further geometry changes will make those manifests stale again; do not claim final acceptance. Do not run old finalize_publication_candidate.py/publisher blindly. New publisher assumes remote parent88e5269 and a new temp folder: DO NOT rerun it unchanged after successful publication at9db453f.

## Latest local correction — Hawke/Wraith short-hair bases V9 (not published)
- User scope: change only Hawke and Wraith; female01/02/04/06/07 are read-only references.
- Replaced rejected egg/dome trials with native01/02 surface-guided cranial closures and thin real-strand-textured short-hair overlays. Original heads/faces, original Hair0–6 and separate external-hair hat copies untouched.
- Installed locally into candidate's existing Hair7 file, no state-count/multiplier changes. Two bases, 8 material files, 12 QC material-path additions and labels. Belts66 SHA locked/verified; original holsters/bands untouched. 4960 published files SHA-verified unchanged; original FIX04 protection2835 PASS.
- Consequential fit: only the same two owners' 36 native-role hats locally seated around new short bases. No whole-hat lift or scale. UVs/materials/weights/triangle order preserved. Final geometry: V9g bases + V9h hats, Party material alias corrected V9i. V9e/f shrinking-to-old-hat experiments were rejected and NOT installed.
- `SHORT_BASE_V9_INSTALL.json`, `SHORT_BASE_V9_BUILD.json`, `SHORT_BASE_V9_LOCAL_OWNER_HAT_FIT.json`, `SHORT_BASE_V9_SEAM_POSE_DIAGNOSTIC.json` document implementation. Seam12 model/pose cases max ~7.05e-8 SU; analytic LBS only, not native/game proof.
- Source preflight PASS66/55, max49 materials (was48). Old compiler/material-limit compatibility remains UNVERIFIED. Ranks motion FAILED and other pre-existing FIX05 limitations remain open.
- Review deliverables: `HAWKE_WRAITH_SHORT_BASE_V9_REVIEW.jpg` (before/after four views) and `HAWKE_WRAITH_SHORT_BASE_V9_REVIEW.pdf` (10 pages: original hairstyle comparisons, FG/Army/Party hats, head-turn/tilt).
- New working sources are LOCAL ONLY; no V9 GitHub publication/user acceptance. Latest published commit remains9db453fe8fd081ba97299338f5aee3564ca919cd.
- Full trial source tree `/var/tmp/gr_female_fix05/short_base_v9`; local installed full candidate `/var/tmp/gr_female_fix05/candidate`. Persistent compact resume archive `SHORT_BASE_V9_PERSISTENT_INPUTS.tar.xz` contains two full base SMDs + eight materials + sparse native-hat point patches from the immutable published ZIP. Use companion reconstruction script and verify output hashes before reuse. Do not rerun the installer on an already-installed candidate (it intentionally requires exact published state).

## Current local revision: V10 short-hair refinement (Hawke/Wraith only)
- Latest user request: refine hairstyle, texture/mesh joins, texture graphics and polygon level of short hair. No new visual acceptance or publication requested/recorded.
- Runtime was reset at start of this cycle. Restored exact B FIX04 and K published9db453f with manifests; extracted persistent V9 inputs and reconstructed36 exact V9 native-role owner hats. These V9h/V9i fits were replayed unchanged, NOT newly redesigned.
- Selected V10c continuous spherical hair sheet, native-source strand diffuse bake, tangent-frame normal rebake, colour/alpha/mipmap padding, subtle fine-fibre finish. Removes overlapping source UV hair islands. Lower occipital transition locally smoothed <=.052 SU, original head untouched. One own material per base, with padded owner-skin underlayer rectangle. Editable PNG masters are installed under `candidate/texture_sources/`.
- Final Hawke: 6076 triangles =1950 closure+4126 hair (V9 17498, -65.28%). Wraith:6114=1935+4179 (V9 16502,-62.95%). Initial V10a/b QEM tests reached69% reduction but were NOT selected/installed because they retained problematic source islands. Intermediate wireframe-modifier previews had miter artifacts; NOT delivered. Clean wire review uses actual SMD edges as curves.
- Final mesh: zero degenerate triangles/zero normals/duplicate hair triangles/nonmanifold >2-face hair edges. Radial fallback samples occur only outside retained hair faces: retained fallback faces0 and opaque fallback vertices0. Shape diagnostics are alpha-positive centroid samples, NOT Hausdorff/native-game proof.
- Native weighted closure seam130/129 samples, 12 model/pose checks max7.04435e-8 SU; native flex/game acceptance NOT established. Reference01/02/04/06/07 source files read-only. Native heads/faces, original Hair0-6, external-hair hats, holsters and bands unchanged. Belts66 SHA locked and rechecked.
- Installed V10 from exact publication baseline:52 modified published files (includes replay of36 previous owner-hat fits),10 new material/PNG-master files plus working scope;4960 published files SHA verified unchanged. Preflight PASS66/55 rank families,2835 FIX04 protected files, max48 materials (V9 local49). Old compiler material-limit compatibility, ranks motion and all prior FIX05 open blockers REMAIN OPEN.
- Deliverable review: `HAWKE_WRAITH_SHORT_HAIR_V10_REVIEW.jpg` +11-page PDF. Raw final images in R/short_base_v10_final_review, clean wire in R/short_base_v10_wire_clean,24 FG/Army/Party hat views and8 head-turn/tilt views in R/head_dual_review.
- `SHORT_BASE_V10_COMPLETION_RECEIPT.json`, `SHORT_BASE_V10_INSTALL.json`, `SHORT_BASE_V10_CONTINUOUS_MESH.json`, `SHORT_BASE_V10_FINAL_GEOMETRY_AUDIT.json`, `SHORT_BASE_V10_SEAM_POSE_DIAGNOSTIC.json` are current evidence.
- PERSISTENT INPUTS: `SHORT_BASE_V10_PERSISTENT_INPUTS.tar.xz` (2,992,076B; SHA29cc6e15d335c70b2935a209e0b9586447231ab5bff367ec7ff0c4c7ee5cece9) stores two full editable SMDs, four PNG masters, two VMTs, exact V9 native-hat sparse patches and SHA manifest. Four VTFs rebuild EXACTLY from PNGs with `rebuild_short_base_v10_vtfs.py`, verified this cycle. Existing V9 persistent inputs remain for reference/comparison and hat reconstruction.
- After reset: `restore_local_short_base_v10.py` automates immutable publication restore + V9/V10 input extraction + exact VTF and hat reconstruction + install + preflight. DO NOT run on an existing candidate. Current full local candidate exists and is already V10. Heavy raw artifacts stay in /var/tmp, not snapshotted.
- Older intermediate logs moved intact, hash/byte verified, into `HISTORICAL_BUILD_LOGS_BEFORE_SHORT_BASE_V10.tar.xz` to keep snapshot under cap; listing `HISTORICAL_BUILD_LOGS_ARCHIVE.json`. User deliverables were not deleted/modified.
- V10 is LOCAL ONLY, not user-accepted and not published. GitHub latest remains9db453fe8fd081ba97299338f5aee3564ca919cd. No compilation/GMod execution. No model-file delivery while broad headwear acceptance remains open.

## LATEST — user requested «Всё на гитхаб»; publication COMPLETE
- Authoritative latest receipt: `GITHUB_PUBLICATION_SHORT_HAIR_V10.json` statuscomplete/publishedtrue. Compact pointer `PUBLISHED_CURRENT_V10.json`.
- RepoDrStrasse/GroennerlandBackUpRepo, branchcharacters/civil-service-women-full-fix05.
- Source commit9fc851671023febc9464b353828d290d3771a1d2 directly extends9db453fe8fd081ba97299338f5aee3564ca919cd. Final tip **0c44005207d101de1de6a559f5b7bbd6c4be337c** adds the verified public receipt. No force push.
- Current directory: `projects/civil_service/female_fix05_full_sources/rework_short_hair_v10`.
- Full standalone ZIP `CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_SHORT_HAIR_V10_FULL_SOURCES_WORKING.zip`:1,481,952,035B,5118 members/5117manifest/0duplicates, SHA256 **ae04c028c6c04f133af4b69c358400b690f6ae1d4ed497c877a4d539334fab23**. Every member verified before upload; ZIP and all52 LFS binary objects independently streamed back and SHA/size verified.
- Uploaded full66QC sources, current materials/PNG masters, V10 base meshes and inherited V9h/i native-role hat fits,42 individual final review views,11-page PDF/mainJPG, QA, selected real development scripts, browser-friendly two-base/PNG/VMT extract, focused editable-input archive. Added and verified a portable offline PNG→VTF utility inside full package. No auth/upload/restore credentials or key files packaged.
- 107 Git paths changed total:106 source-publication/navigation paths +1 verified receipt. Old V8c subtree/tree and all earlier archives untouched; unrelated remote branches unchanged. Source packaging changed documentation/review/tooling metadata only, NOT geometry/material/PNG data, belts or holsters. Working-source/native/unaccepted limitations remain explicit.
- GitHub folder: https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/0c44005207d101de1de6a559f5b7bbd6c4be337c/projects/civil_service/female_fix05_full_sources/rework_short_hair_v10
- Packaging script `package_short_hair_v10_publication.py` completed; log `short_hair_v10_publication_package.log`; new receipt `DELIVERY_RECEIPT_SHORT_HAIR_V10.json`. Archive and public-stage files remain R/publication_short_hair_v10. Candidate K now includes the published V10 documentation/review/tool additions and refreshed manifest.
- Publisher first staging attempt failed cross-device hardlink for the small P checkpoint BEFORE any commit/push. Fixed copy fallback for EXDEV; reran in a NEW staging root. Successful process`v10-github-d6d29db4` exit0, log `short_hair_v10_github_publication_retry1.log`; repo staging `/var/tmp/gr_female_fix05_v10_github_retry1/repo`. Never rerun publishers/packager unchanged on their existing staging/candidate.
- After a future runtime reset, restore **this published V10 full ZIP directly** by the current receipt/OID and verify its5117-entry manifest. Old `restore_current_for_short_base.py` targets9db453f and `restore_local_short_base_v10.py` reconstructs a pre-publication local tree; they are NOT authoritative latest-publication restore scripts anymore. Immutable FIX04 baseline archive identity remains unchanged.
- Previous LOCAL_NOT_PUBLISHED notes above are historical and superseded by this completed publication, not acceptance. StudioMDL/GMod NOT_RUN, rank motion FAILED and other headwear acceptance limitations remain open.

## CURRENT AFTER USER REJECTED WRAITH — local V11 short crop COMPLETE, NOT PUBLISHED
- User posted Wraith screenshot: «Вторая выглядит слишком уродливо». Assistant proposed removing the heavy long comb/part, a compact crown, short natural strands and a non-pointed nape, preserving face/original hairstyle. User: «Делай». Active scope is now **ONLY WRAITH**. Hawke is preserved as existing V10, not a new user acceptance claim. `WRAITH_V11_USER_SCOPE.json`.
- Runtime reset at start of this cycle. `restore_published_v10_for_wraith_v11.py`, process`wri-be86097f` restored latest actual published ZIP SHAae04... with5117 manifest entries to R/published_V10, then hardlinked R/candidate. All writes unlink first. B is now R/published_V10, NOT baseline_FIX04; no baseline_FIX04 directory is assumed for current Wraith scripts.
- Selected V11d: new Wraith-only compact cranial closure (copied native weighted seam129 samples unchanged; closure top68.3125 SU); original head/face not edited. Thin new close surface, **1320 real curved tapered short strand bundles**, including120 additional crown bundles, laid forward without centre-part comb. Rounded/shallow nape, no old pointed wedge. Own generated fine-fibre material swatch + procedural short-fibre detail, own PNG/VTF/VMT only. First flat-cap trial and alpha-chip/native-fringe trial were rejected, NOT installed or delivered. No native original Hair0-6 edits.
- Final component **11537 triangles** =1935 closure+3002 thin base+6600 strand triangles. More geometry than V10's6114, intentionally prioritizing physical short strands; do NOT claim further poly reduction against V10. One material, full-model max48 material slots unchanged, old32-slot compiler compatibility UNVERIFIED.
- Renderer-only correction: original native `EyeRefract` uses `eye-iris-blue`; old Blender helper ignored it and showed white eyes. New previews project the ORIGINAL iris asset from ORIGINAL QC eye centres, identically for V10/V11, without any native head/eye/face UV/file edit. It is an approximation of the native shader, not native/game proof. Posed previews use original rest points for iris UV, so pupils rotate with the head.
- Actual previews: R/wraith_v11d_final_review/{front,side,back,top}.png (V10 left, V11 right); R/wraith_v11d_beauty/{front,threequarter}.png (new crop on original uniform/collar); R/wraith_v11d_hat_{1,2,3}/{front,side}.png; R/wraith_v11d_{head_turn,head_tilt}/front.png. Selected-source render process`wraith-v11-b6381017` exit0. These are actual Blender mesh renders, no retouched model screenshots.
- QA `WRAITH_V11_SOURCE_AUDIT.json`: zero degenerate/duplicate triangles, normal/weight checks;129 boundary samples in6 skeletal poses max7.044349196e-8 SU. Native flex/StudioMDL/GMod NOT_RUN. Headset/all-character visual/rank-motion acceptance remains OPEN/FAILED as previously; not claimed solved.
- Installed locally via`install_wraith_v11_local.py`, process`wraith-05f268e6`exit0:9 published files modified (Wraith base1, her QC6, MODELS/CSV2),5 new material/PNG files plus local status docs. **5108 published files SHA verified unchanged**, all Hawke model/material files and metadata records unchanged, original Wraith head/face/eyes/Hair0-6 and ALL hat meshes/holsters/bands unchanged,66 locked belts rechecked. New full integrity manifest5124 entries,0 errors. All66 QC structure/state/material paths PASS, max48. `WRAITH_V11_INSTALL.json`, `WRAITH_V11_ALL66_STRUCTURE.json`.
- Final user review `WRAITH_SHORT_CROP_V11_REVIEW.jpg` and5-page PDF: hero portrait, before/after4 views, hat seating and pose/QA. `WRAITH_V11_COMPLETION_RECEIPT.json` records exact hashes/status. DO NOT show failed V11a/b trial images as the selected current result.
- Persistent editable input archive `WRAITH_V11_EDITABLE_INPUTS.tar.xz`:4,652,520B, SHA **83e5c49325b416cae3d6062c75467b3b5f89a3b47dc954f7a8aa0e118e59b1d1**. Includes full final SMD, two PNG masters, VMT, procedural surface/alpha/closure support and lossless WebP art swatch. Original generated PNG->WebP decoded RGB was verified identical. Two VTFs rebuild EXACTLY from masters with `rebuild_wraith_v11_vtfs.py` (verified after install). No auth/private files in archive.
- After future reset: `restore_local_wraith_v11.py` restores exact published V10 to immutable B and candidate K, extracts V11 inputs, reconstructs exact VTFs, applies Wraith-only install and structure checks. Refuses an existing candidate/B. Do NOT rerun installer on the already installed K. Optional full source regen uses `build_wraith_v11_crop_surface.py` ->`texture_wraith_v11_short_crop.py` ->`finalize_wraith_v11_crop_mesh.py`; art swatch falls back to archived lossless WebP.
- To keep snapshot space, six obsolete user-rejected smooth V5 cap inputs were archived intact and byte-verified into `HISTORICAL_REJECTED_SMOOTH_SCALP_V5_INPUTS.tar.xz` (284908B); extracted old SCALP_WORKING_INPUTS files removed, explanatory README left. Metadata in matching JSON. Extract only for historical reconstruction, never reuse unchanged as current hair. Earlier logs archive remains intact. No user deliverables were deleted.
- **No new GitHub publication this cycle.** Latest remote remains commit **0c44005207d101de1de6a559f5b7bbd6c4be337c** (V10), as recorded by PUBLISHED_CURRENT_V10/GITHUB_PUBLICATION_SHORT_HAIR_V10. Current V11 is local working, not user-accepted; do not overwrite the published snapshot or imply remote was updated.

## LATEST AUTHORITATIVE STATE — Wraith V11 publication COMPLETE
- User explicitly requested «Гитхаб. Всё на гитхаб.» after reviewing the local V11. This cycle published the complete current66-model sources, not a Wraith-only patch. No new model geometry or texture edits were made during publication.
- `GITHUB_PUBLICATION_WRAITH_V11.json`: statuscomplete/publishedtrue/all remote binaries verified. Compact current pointer `PUBLISHED_CURRENT_WRAITH_V11.json`. Earlier LOCAL/NOT_PUBLISHED notes above are historical and superseded by this publication, NOT by visual/game acceptance.
- RepoDrStrasse/GroennerlandBackUpRepo, branchcharacters/civil-service-women-full-fix05. Source commit **4f8f737c5c8a34779517e1d1d754826baf7826ab** directly extends0c44005207d101de1de6a559f5b7bbd6c4be337c. Final tip **027415a1fb2cdf765831f13e3f505f2519c48504** adds the independently verified publication receipt. No force push.
- Current directory `projects/civil_service/female_fix05_full_sources/rework_wraith_short_crop_v11`.
- Full ZIP `CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_WRAITH_SHORT_CROP_V11_FULL_SOURCES_WORKING.zip`: **1,492,719,789B**,5185members/5184manifest/0duplicates. SHA256 **c4b0f471e24330f1d4c87b0718a0963442d6b514a3de3fac75c2d50644f017f0**. Every source member verified locally, then full ZIP and all23 binary objects streamed back from GitHub and independently SHA/size verified.
- New publication includes full SMD/QC/VTA/VMT/VTF for66 models, unchanged Hawke V10, current Wraith V11, two editable PNG masters and lossless source-art WebP, portable verified PNG→VTF export, actual reference scripts/procedural support, QA,5-page PDF and14 selected current render views. Failed flat-cap/alpha-chip trials were NOT presented as the current result. Old V10/V8c and older archives remain unchanged.
- 67 Git paths changed:66 publication/navigation paths +1 public verified receipt. Changes confined to the new directory and parent women README. Old V10 tree hash and unrelated remote branches verified unchanged. Original heads/faces/eyes/hairstyles, ALL source hats, holsters/bands and accepted66 belts unchanged. Rank-motion FAILED and StudioMDL/GMod/native-flex NOT_RUN remain explicit. Max48 material slots, old32-slot compiler compatibility UNVERIFIED. Publication is NOT final visual acceptance.
- Folder: https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/027415a1fb2cdf765831f13e3f505f2519c48504/projects/civil_service/female_fix05_full_sources/rework_wraith_short_crop_v11
- New scripts `package_wraith_v11_publication.py` and `publish_wraith_v11_github.py` completed successfully. Processes`fix05-wraith-v11-github-3aafa4a5` and`wraith-v11-github-be9e2f6f` exit0. Logs`wraith_v11_publication_package.log`,`wraith_v11_github_publication.log`. Receipt`DELIVERY_RECEIPT_WRAITH_V11.json`.
- Runtime files: full candidate R/candidate includes published V11 documentation/review/tooling additions; archive/stage R/publication_wraith_v11; transient Git stage `/var/tmp/gr_female_fix05_wraith_v11_github/repo`. Immutable B is STILL R/published_V10, the V11 starting reference, not the newly published tree.
- After future runtime reset, restore the **published V11 full ZIP directly** via current V11 receipt/OID and verify5184 manifest entries. Old `restore_local_wraith_v11.py` recreates PRE-publication local V11 from immutable V10, not the exact latest published metadata. Do not rerun the crop generator blindly on an already-V11 cap (would reapply closure compression). Do not rerun publication scripts on existing staging/candidate; their guards intentionally reject it.
- V10 pointer files remain immutable historical records; do not overwrite them to name V11. Use PUBLISHED_CURRENT_WRAITH_V11 and GITHUB_PUBLICATION_WRAITH_V11 as current authority.

## CURRENT AUTHORITATIVE SCOPE — WRAITH REMOVED, V12 PUBLISHED
- Latest user: «Лучше тогда wraith убрать из пака совсем». Implemented complete removal from the ACTIVE pack across all6 departments, not another hairstyle attempt. **DO NOT restore/re-enable Wraith in the current roster without a new explicit user request.** Older V11/V10 assets/publications remain historical only.
- Current10 IDs: female_01, female_02, female_03, female_04, female_06, female_07, female_fang, female_hawke, female_rochelle, female_zoey. **10×6=60 independent character QC**;50 nonparty17-rank families;10Party blank-only. All retained IDs/state counts/body multipliers/presets unchanged.
- Dependency analysis BEFORE deletion:2441 retained local model inputs,314 reachable material assets, no retained input/material dependency on Wraith-named paths. Quoted/unquoted VMT closure conservatively checked. Removed all owner source/art paths and14 owner-only material dependencies, active catalogs/presets/migrations/compile entries, obsolete owner/mixed reference generators and mixed old reviews. Kept only250 old individual retained-character preview images under clearly historical review paths, no mixed Wraith reviews in new ZIP. Old complete history preserved remotely and locally in B.
- `remove_wraith_from_current_pack.py`, process`wraith-bb7a7533`exit0. Source V11 candidate first integrity-checked5184 rows, renamed to immutable **R/published_V11**; new R/candidate created with hardlinks. Every write unlinks first. Existing R/published_V10 remains a still-older reference.841 distribution files removed (includes obsolete mixed QA/docs/reviews/reference tools); no surviving character model/QC/geometry/UV/rig/material/texture/belt/holster/band asset edits. Hawke V10 preserved.60 retained accepted belts SHA verified against original lock;6 excluded-owner belt records intentionally no longer active.
- Reports: `WITHOUT_WRAITH_V12_REMOVAL.json`, `WITHOUT_WRAITH_V12_STRUCTURE.json`, compact `WITHOUT_WRAITH_DEPENDENCY_SUMMARY.json`. Large dependency/raw removed-file/unchanged-input lists stay transient under R/without_wraith_*.json, not snapshot. A first foreground dependency scan timed out with no mutation; the successful streaming background analyses completed. No changes to men/FIX04/cyborgs.
- Fresh source checks:all60 QC/input/material paths and catalog states valid; retained migration/preset records and numeric body math unchanged; default compile_all.py dry-run lists exactly60 character commands; --model female_wraith rejects unknown ID. No native compiler/game run. New current QA carries60-belt lock and retained rank-motion FAILED history. Old32-material compatibility remains UNVERIFIED (max48); other headwear/Party/pose blockers remain open. Removing the source pack character does NOT uninstall old game .mdl/Lua on the user's computer; migration instructions explain this.
- Latest full standalone ZIP **CIVIL_SERVICE_WOMEN_10_CHARACTERS_6_DEPARTMENTS_FIX05_WITHOUT_WRAITH_V12_FULL_SOURCES_WORKING.zip**: **1,342,009,754B**,4605members/4604manifest/0duplicates; SHA256 **429ad59abfcc4458276b7934599dcd2b48731bc50f20ea80b3ea8086c068bdad**. Every source member locally verified and complete ZIP independently streamed back from GitHub and SHA/size verified.
- RepoDrStrasse/GroennerlandBackUpRepo, branchcharacters/civil-service-women-full-fix05. Source commit **493c2d9cf5354eb7c9780eb97d7dd95b8a6fe153** directly extends027415a1fb2cdf765831f13e3f505f2519c48504. Final current tip **d1944f63636362816458529856bae7c17002a046** adds verified public receipt.37 Git paths changed total (36 source/navigation+1receipt), only new directory and parent women README. Old V11 tree/archives and unrelated branches unchanged; no force push.
- Current folder `projects/civil_service/female_fix05_full_sources/without_wraith_v12`:
  https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/d1944f63636362816458529856bae7c17002a046/projects/civil_service/female_fix05_full_sources/without_wraith_v12
- Receipts/current authority: `PUBLISHED_CURRENT_WITHOUT_WRAITH_V12.json`, `GITHUB_PUBLICATION_WITHOUT_WRAITH_V12.json` statuscomplete/publishedtrue, `DELIVERY_RECEIPT_WITHOUT_WRAITH_V12.json`. Old pointer files are immutable historical records; do not treat V11/V10 as current membership.
- Successful package process`wraith-8ccb11a4`exit0, log`without_wraith_v12_package.log`; successful publisher`10-wraith-447c9cf1`exit0, log`without_wraith_v12_github_publication.log`. Scripts`package_without_wraith_v12.py`,`publish_without_wraith_v12_github.py`. Git stage `/var/tmp/gr_female_fix05_without_wraith_v12_github/repo`; archive R/publication_without_wraith_v12. No new visual artwork generated for a pure roster removal.
- After a future reset restore **the published V12 full ZIP directly** by this current receipt/OID and verify4604 entries. DO NOT run old V11/V10 local reconstruction or hairstyle installers into the current active candidate: that would resurrect the explicitly excluded character. Current R/candidate already has the published60-QC V12 tree and manifest. Publication/removal scripts refuse stale/repeated staging; do not rerun them unchanged on existing state.
