# Тест инструментов и версий моделей — 2026-12-23

Машинно-читаемый итог: `reports/tools_test_2026-12-23.json`.
Всё ниже реально запускалось в этой песочнице (логи — в `/tmp/testrun/`).
Там, где запуск заблокирован хостом, написано «не тестировалось» —
ничего не выдаётся за проверенное.

## 0. Ограничения хоста (почему часть «не тестируется»)

- 2 CPU, 3.8 ГБ RAM, **GPU нет**, нет Docker/Ollama/Wine/.NET/Cargo/git-lfs.
- Сеть только к `github.com`, `api.github.com`, `pypi.org`,
  `registry.npmjs.org`. `deb.debian.org` и
  `release-assets.githubusercontent.com` недоступны (GitHub release
  assets не скачиваются — EOF).
- В рабочем дереве **1869 файлов — LFS-указатели**: все 666 `.vtf`,
  все пакеты `toolchain/`, `pylib.abi3.so`, `sources_v35.zip` (241 МБ).
  `git lfs pull` здесь невозможен (нет git-lfs). Поэтому сначала
  восстановил Blender через PyPI (`bpy`), а не через `toolchain/restore.py`.

## 1. Blender через PyPI + заглушки X/GL — работает

`bpy` не стартует без системных `libXrender/libGL/libICE/...`
(apt недоступен). Сгенерировал stub-библиотеки на gcc (163 символа,
version script для `xkb_*@V_0.5.0`): в фоновом режиме окна не нужны.

- `bpy==4.5.9` — **«4.5.9 LTS»**, ровно версия из `toolchain/LOCK.json`.
  Базовые операции, Cycles CPU-рендер 64×64 → PNG 4426 байт. ✅
- `bpy==5.0.1` (самая новая на PyPI) — тоже стартует с теми же заглушками. ✅
  → Требование Blender Master (5.0+) **не ломает** проектные инструменты
  (см. §2), но это только уровень регистрации/импорта, не полный пайплайн.

## 2. Проектные инструменты (SourceIO + Blender Source Tools)

**SourceIO** — чистые Python-тесты (без Blender):

- `unittest discover` по `tools/SourceIO/tests`: 108 тестов, 4 ошибки,
  5 skip. Все 4 — окружение, а не код: 3 модуля требовали `pytest`
  (после установки `kv1` — **84/84 passed**), 1 — `pylib.abi3.so`
  оказался LFS-указателем (13,9 МБ настоящего файла).
- Клонировал upstream `REDxEYE/SourceIO` (master): его `pylib.abi3.so`
  **SHA256 бит-в-бит совпадает** с LFS-указателем бэкэпа
  (`ef0657a4…`). Деревья кода идентичны, кроме бинарных ассетов
  (в бэкэпе — указатели). Регистрация аддона под bpy **4.5.9 и 5.0.1** — ✅.
- Внимание: `bpy.ops.sourceio.smd` **нет** в 6.1.0 — SMD импортируется
  только через Blender Source Tools; SourceIO — для MDL/VTF.

**Blender Source Tools**:

- `test_datamodel.py`: **24/24 OK**.
- Импорт реального `part_belt.smd` (592 КБ): `FINISHED`,
  1163 вершин / 2029 полигонов — на **4.5.9 и на 5.0.1 одинаково**.
  Экспорт через `export_scene.smd` — не по `filepath`, а через
  UI-состояние `scene.vs.export_list` (по замыслу, не баг).

## 3. Внешние инструменты из присланного списка

| Инструмент | Что реально проверено | Итог |
|---|---|---|
| **blender-open-mcp** | `pip install -e .[dev]`, pytest: **81 passed, 5 failed**. Все 5 — баг upstream: в `tests/test_addon.py` нет `import threading` (`TestMainThreadDispatch`). `addon.py` загружается и регистрируется под настоящим bpy 4.5.9 ✅. Сервер стартует без Ollama (FastMCP 4.2.11, `:8000`, дефолт `ollama`/`llama3.2`) ✅ | Подключается. LLM-вызовы не проверены — Ollama и веса недоступны |
| **FreeCode-Ultra** | `npm ci` + `npm run build` — ✅ собирается. Но это Vite-фронтенд-шаблон (`"name": "sandbox-workspace"`). **Ollama, Fastify и Tauri в коде нет вообще** — README описывает бэкенд, которого в репо нет | Мок, не агент |
| **OpenMonoAgent.ai** | Только инспекция: `LICENSE` — настоящий AGPL-3.0 (API GitHub ошибался), нужен .NET SDK **10.0.403** + Docker + GPU. Каталог моделей: `Qwen4-35B-A3B`, `Qwen3.8-27B`, «Muse Glimmer 1.5 30B» — таких моделей в реальных каталогах нет | Не тестировалось; маркетинг с выдуманными моделями |
| **DanDan4 / image-to-3d** | `requirements.txt`: пины есть, но установка через Windows `Setup.bat` + AMD PyTorch, веса с Hugging Face | Не тестировалось (нет Windows/AMD/HF) |
| **ComfyUI-Trellis2** | `requirements.txt` без пинов (torch берёт ComfyUI), `trellis2/` на месте | Не тестировалось (нет ComfyUI/GPU/весов) |
| **Polyzon Maker** | Tauri/Rust, v0.3.6, фокус STL/3MF | Не тестировалось (нет Cargo) |

## 4. Старые и новые версии моделей (внутри репозитория)

- **`main` ⊂ `characters/civil-service-women-full-fix05`**: все blob'ы
  `main` в fix05 байт-в-байт одинаковы, плюс 7822 файла, минус
  `SpecialFolderOriginals`. fix05 (340 коммитов, 13 924 файла,
  `projects/civil_service/*`, V13) — единственная ветка, где `main`
  полностью сохранён. Каноном по составу является она, а не `main`.
- Объём по форматам: `main` — 1757 SMD / 93 QC / 666 VTF;
  fix05 — 5140 SMD / 156 QC / 1257 VTF; props-ветка — 3429 SMD /
  296 QC. Все «старые» ветки `uniform-v04*`/`women-fix04`/`arena/2cbfe01a`
  имеют **тот же** базовый состав (1757/93/666), отличия — скрипты и zip.
- `compile/v35/` — без свободных `.qc`/`.smd`: всё внутри
  `sources_v35.zip` (LFS-указатель; oid совпадает с SHA256 из README).
- `check_source_project.py` на `main` падает по всем 8 вариантам, но
  ошибки `Invalid/POT texture` — это **131-байтные LFS-указатели**,
  а не реальные текстуры. Не дефект текстур, а не-вытянутый LFS.
- `BACKUP_MANIFEST.json`: **5569 из 5571** записей сверены с HEAD
  (3801 plain + 1768 указателей). Расходятся только
  `GROENNERLAND_MEMORY.md` и `toolchain/NEXT_AGENT.md` — дописаны
  после генерации манифеста. Бэкэп не «битый».

## 5. Что осталось сделать на вашей машине

1. `git lfs pull` (все 1869 указателей) + `python3 toolchain/restore.py --verify --blender`.
2. GPU-машина: Ollama (`qwen2.5-coder:7b` / `llama3.2`) + повторный
   прогон blender-open-mcp против живого бэкенда; ComfyUI + Trellis.2
   для черновых пропов.
3. Windows + Garry's Mod: Crowbar + настоящий studiomdl (здесь —
   только Windows-EXE, не запускался).
4. Исправить в upstream blender-open-mcp: добавить `import threading`
   в `tests/test_addon.py` (5 падений — только это).

## 6. Чего НЕ проверялось (явно)

LLM-инференс (нет Ollama/весов), компиляция MDL (нет studiomdl/Wine),
GPU-генерация (нет GPU), GUI Crowbar. Статусы в отчётах проекта
«STATIC_INPUTS_*» — корректно не притворяются нативным тестом.
