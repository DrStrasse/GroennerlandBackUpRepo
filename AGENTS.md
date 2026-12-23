# AGENTS.md — быстрый протокол работы (токено-экономный)

Действует для любой задачи в этом репозитории. Цель: тот же результат за ~5–10× меньше
контекста. Анализ предыдущего (расточительного) запуска — в
`project_notes/TOKEN_EFFICIENCY_AND_FAST_WORKFLOW_2026-12-22_RU.md`.

## 0. Публикация — сразу, без вопросов

- Сделал → `git add` только своих файлов → commit → `git push origin <текущая ветка>` **в этом же ходе**.
  Не спрашивать «можно ли». Не создавать PR/релизы без запроса.
- Пушить только в текущую ветку сессии. Чужие ветки, force push, переименование ветки — запрещены.
- Исключения, где сначала стоп: деструктивные удаления, секреты/ключи в коммит, чужая ветка.
  Всё остальное — делать и публиковать.

## 1. Компактно прежде всего (главная экономия)

- **Сначала агрегат, потом деталь.** Инвентаризация — скриптом в файл, в контекст — только
  счётчики/итоги/выборку. Инструмент: `python3 scripts/fast_agent.py ...` (см. §4).
- Запрещены в контекст: рекурсивные листинги тысяч файлов, полные дампы больших MD/JSON,
  параллельные вызовы с большим выводом каждый (выводы суммируются в контекст!).
- Параллельность — только для коротких независимых проверок с `head`/лимитами строк.
- Любой `bash`/`read_file`/`grep`: лимит вывода сразу в команде (`head -n 60`, `--lines 120`,
  `grep -n '^#' file | head`). Дальше контекста — только в файл.
- Файлы >30 КБ: сначала `fast_agent.py headings`, затем `show --offset/--lines/--grep` кусками
  ≤150 строк. Целиком читать только короткие правила (USER_QC_RULES — кусками).
- Повторные проверки делать скриптами с диффом/хешами, а не перечитыванием.

## 2. Коннекторы: НЕ вызывать list_connector_tools

Схемы этих инструментов уже известны и стоят ~30–50k токенов за вызов. Если нужен именно
новый инструмент, которого нет в шпаргалке ниже, — тогда вызывать, один на ход.

Шпаргалка (вызов: `call_connector_tool(connector, tool, {"input": {...}})`, лишние поля — `null`):

- `google_drive/list_files` — input: `corpora:"user", drive_id:null, fields:"files(id,name,mimeType,size,modifiedTime),nextPageToken", include_items_from_all_drives:true, include_labels:null, include_externality_state:null, include_permissions_for_view:null, include_rich_metadata:null, order_by:"modifiedTime desc", page_size:50, page_token:null, q:"trashed=false", spaces:null, supports_all_drives:true, supports_team_drives:null, team_drive_id:null, snippet_verbosity:null, exclude_content_snippets:null`. Страница указана в `next_page_token` ответа.
- `google_drive/search_files` — input: `query, page_size, page_token:null, fields:"nextPageToken,files(id,name,mimeType,size,modifiedTime)", include_all_drives:true, order_by:null`. Запрос — только предикаты вида `name contains 'x' or name contains 'y'`, без order_by при fullText.
- `google_drive/get_file` — `file_id` + остальные поля `null` (поля можно `"id,name,mimeType,size,modifiedTime,parents"`).
- `google_drive/read_file_text` — `{"file_id":..., "max_chars":20000, "supports_all_drives":true}` (читать PDF/DOCX/XLSX/текст; для Docs — `export_file`).
- `google_drive/download_file` — `{"file_id":..., "acknowledge_abuse":false, "supports_all_drives":true}`; сначала проверять размер через get_file, лимит 100 МБ.
- `google_docs/get_document_text` — `{"document_id":...}`; `find_text` — `{"document_id":..., "query":..., "limit":20}`.

Drive по умолчанию: первое письмо — недавние файлы; профильные для проекта уже известны
(см. `project_notes/STUDY_ALL_BRANCHES_MODELING_2026-12-22_RU.md` §4) — новый поиск только точечный.

## 3. Веб-поиск

- Не больше 2–3 запросов за задачу, depth 1 (2 — только если нужны выдержки), 1 тема = 1 запрос.
- Результаты сразу фиксировать файлом (ссылка + 1–2 предложения), не тащить в каждый следующий ход.
- В ответе цитировать как `[id](url)` по формату tool-результата.

## 4. Инструмент fast_agent (scripts/fast_agent.py)

```bash
python3 scripts/fast_agent.py branches --out project_notes/BRANCH_INVENTORY_FAST.md  # в контекст: 1 строка итога
python3 scripts/fast_agent.py headings --limit 40 GROENNERLAND_MEMORY.md
python3 scripts/fast_agent.py ls origin/characters/civil-service-women-full-fix05:projects/civil_service
python3 scripts/fast_agent.py count origin/main:scripts --ext .py
python3 scripts/fast_agent.py show origin/main:USER_QC_RULES.md --lines 80 --offset 100
python3 scripts/fast_agent.py show origin/main:GROENNERLAND_MEMORY.md --grep holster --lines 40
```

- Другие ветки читать только через `show/ls/count` по ref, без переключения ветки.
  Клон shallow: `git fetch origin '+refs/heads/*:refs/remotes/origin/*'` один раз на задачу.
- `branches --out` считает ahead/files/top-папки локально — это заменяет циклы с дампом.

## 5. Бюджет задачи (ориентир)

| Этап | Лимит в контекст |
|---|---|
| Инвентаризация/поиск по репо | ≤6k токенов (скрипты → файлы) |
| Чтение документов | заголовки + ≤3 куска ≤150 строк |
| Коннекторы | 0 вызовов list_*; поиск/чтение — ≤3 вызова, page_size ≤50 |
| Веб | ≤3 запроса, depth ≤2 |
| Ответ пользователю | только итоги, пути файлов, коммит; детали — в опубликованном файле |

Если задача не влезает — сначала написать промежуточный файл и запушить, затем продолжать
следующим ходом со ссылки на файл, а не с перечитывания.

## 6. Проектные инварианты (не нарушать)

- Канон — `GROENNERLAND_MEMORY.md` + профильный handoff ветки; не плодить параллельных памятей.
- Оригиналы не перезаписывать, одноразовые скрипты не перезапускать, пользовательская кобура V35
  и 60 ремней FIX05 заморожены, StudioMDL/GMod без фактического запуска — NOT_RUN.

## 7. Протокол v2 (второй проход, проверяемый)

Первый проход (скрипт+бумажный протокол) сам по себе ничего не «исправляет» в агенте:
работают только внешние механизмы, которые агент обязан использовать. Поэтому:

- Перед чтением любого файла >30 КБ: `fast_agent.py budget <path>`; читать только если оценка
  в бюджете, иначе — `headings` + `show --grep/--offset`.
- Поиск по репо/веткам: только `fast_agent.py grep PATTERN [--ref REF] [--path PATH] [--count]`
  (сначала `--count`, детали — `--lines 40`). Сырой `grep -r` по дереву запрещён.
- Проверка инструментария перед большой задачей: `python3 scripts/fast_agent.py selfcheck`
  (PASS/FAIL одной строкой на проверку; упал — чинить инструмент, а не обходить дампами).
- Регрессии: `python3 scripts/test_fast_agent.py` после правок `fast_agent.py`.
- Конец каждого незавершённого хода: `fast_agent.py handoff --task ... --done ... --next ...`
  → `project_notes/SESSION_HANDOFF.md` и публикация. Следующий ход начинает с этого файла
  (~1–2k токенов), а не с перечитывания истории.
- Чекпоинты внутри длинной задачи: подзадача готова → файл → commit+push, не «в конце разберёмся».
- Замер экономии — цифрами (`len(output)` до/после), а не обещаниями; см. отчёт v2.

## 8. Превью/рендеры/публикация без токенов на картинки (v3)

- **Картинки в контекст не читать** (`read_file` по png/jpg — запрещён по умолчанию).
  Визуальный контроль — только HTML, который открывает пользователь.
- Инвентарь рендеров: `fast_agent.py images REF:DIR --out FILE.md` (число, МБ, топ файлов, preview-HTML).
- Индекс предпоказов проекта: `fast_agent.py previewindex REF --out preview_index.html`
  (ссылки на blob/<sha>/... — только имена путей, рендер не выполняется).
- Контакт-лист из локальной папки рендеров: `fast_agent.py contactsheet DIR --out sheet.html --limit 40`
  (относительные ссылки + размеры кадра через PIL, если есть; байты картинок агент не видит).
- Рендер-скриптам проекта: писать рядом `*_manifest.json` (камера/источник/хеши) + contact sheet.
  Агент читает манифест через `grep --count`/куски, а не картинки.
- Исключение: явно названный пользователем один ракурс можно посмотреть — не больше 1–2 за ход,
  с фиксацией «посмотрел N картинок» в handoff.
- Подготовка GitHub-публикации: `fast_agent.py publishprep --out project_notes/PUBLICATION_PREP_<date>.md`
  перед релизным коммитом; затем commit+push в том же ходе, preview-index перезапустить на новом HEAD
  и запушить следом (ссылки строятся по sha).

## 9. Конвейер подготовки публикации проектов (v4)

На каждый проект/ветку, по порядку, всё — в файлы, в контекст только однострочные итоги:

1. `fast_agent.py images <ref>:<dir> --out IMAGES_<proj>.md` — инвентарь рендеров.
2. `fast_agent.py previewindex <ref> --out PREVIEW_INDEX_<proj>.html` — предпоказ.
3. `fast_agent.py catalog --out PROJECT_CATALOG_<date>.md` — сводка по всем проектам одним прогоном
   (tip/ahead/файлы/картинки/превью). `--refs a,b` — подмножество.
4. `fast_agent.py publishprep --out PUBLICATION_PREP_<date>.md` + `handoff`, затем commit+push.

Анти-петля: preview-index перегенерировать только когда изменился сам набор превью в том ref
(сверить sha в шапке индекса через `grep`), а не после каждого нашего служебного коммита.
Правки одного файла — строго последовательно, не параллельно (параллельные edit одного файла
теряют вставки; урок v4: потерянный `catalog`, пойман тестом).
