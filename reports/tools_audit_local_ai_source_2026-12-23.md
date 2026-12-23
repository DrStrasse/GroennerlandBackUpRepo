# Разбор присланного списка «локальных безлимитных» инструментов + ветки

Дата проверки: 2026-12-23. Источники: GitHub API / README репозиториев
(проверены напрямую через `gh api`), Valve Developer Community, сайты
инструментов. Звёзды/даты — на момент проверки.

Главный вывод: **полностью «безлимитных» сервисов нет и в этом списке.**
Локальные инструменты бесплатны только после установки, а их качество
зависит от железа (особенно GPU/VRAM). Несколько пунктов исходного
списка неверны по сути: одно расширение — облачное и с лимитом,
«AI PBR Material Studio» под этим именем не находится, а OpenClaw и
FreeCode не «без токенов» в том смысле, как написано. Подробности ниже.

---

## 1. Ветки: подключено, ничего не переключено

Рабочая ветка осталась `arena/076a604c-groennerlandbackuprepo`
(от `main@499b6fa`). В `.git/config` fetch-refspec разрешал только
`main` и текущую ветку, поэтому `git fetch --all` остальные ветки **не
подтягивал**. Подключил их явным refspec'ом, без checkout:

```bash
git fetch origin '+refs/heads/*:refs/remotes/origin/*'
```

Итого на GitHub **45 веток** (полный инвентарь:
`reports/branch_inventory_2026-12-23.csv` — ветка, SHA, число коммитов,
дата и subject последнего коммита, число файлов).

Структура истории — важнее всего:

- **`main` — сирота-бэкэп, 1 коммит** (`499b6fa Create SpecialFolderOriginals`,
  6103 файла). Не предок и не потомок ни одной другой ветки: это
  развёрнутый снапшот, а не история разработки.
- Все остальные 44 ветки **делят общую линейную историю** (общий
  предок, напр. `93071abc` — V04 civil-service). Это цепочки итераций:
  `characters/civil-service-*` (approval → visor → headwear v04–v11 →
  uniform v01–v04 → fix01–fix04 → women-full-fix04 → **women-full-fix05**),
  `characters/heads-christoph-waltz-landa-wip-v01…v09` (нет v03),
  `props/cyberpunk-monorail-v01`, `study/scifi-citizens-v4-female`,
  три `arena/*`.
- **Самая содержательная ветка: `characters/civil-service-women-full-fix05`** —
  340 коммитов, 13924 файла, последний `1f408a9e` 2026-12-21
  («Record verified V13 downloads…»). У `main` нет папки `projects/`,
  которая есть там. Если нужен «последний рабочий материал» — это она,
  а не `main`.
- `arena/2cbfe01a-…` (2026-12-23) — каталог публикаций + preview-индексы
  (20 файлов сверх `main`); `arena/7fc2cdb4-…` (2026-12-22) — пропы v9;
  `arena/109385aa-…` — GR-07 R11.
- Ветки **не слиты между собой**: `merge-base` между ветками есть,
  но `main` в истории нет ни у кого. Сливать их в `main` через merge
  нельзя осмысленно — сначала надо решить, какая ветка является
  каноном, а `main` переписать как снапшот от неё (это отдельная
  операция, здесь не делалась).

---

## 2. Что уже есть в проекте (контекст для оценки)

- Тулчейн зафиксирован: **Blender 4.5.9** (`toolchain/BLENDER_SOURCE.json`),
  **SourceIO** и **Crowbar 0.74** в `tools/`. Ollama/ComfyUI в проекте
  **нет** — grep по `scripts/`, `toolchain/`, `tools/` ничего не дал.
- Пайплайн: 274 Python-скрипта, 137 из них на `bpy` → SMD/QC/VTF,
  нативный StudioMDL/игра в этой среде не запускались (см. README).
- Вывод: любой «AI для Blender» сюда встраивается только через
  `bpy`/MCP и **не заменяет** SourceIO/QC-шаги. Сгенерированные меши
  без скелета, bind'ов и весов — это черновик, а не модель.

---

## 3. Вердикты по пунктам присланного списка

### 🤖 ИИ-агенты для GitHub

| Инструмент | Вердикт | Факты |
|---|---|---|
| **OpenMonoAgent.ai** (`StartupHakk/OpenMonoAgent.ai`) | ✅ Подтверждён, но beta | 1961★, C#/.NET 10, llama.cpp внутри Docker, **21 встроенный инструмент**, установка одной командой, `pushed` 2026-12-22. Лицензия: API GitHub отдаёт `NOASSERTION`, бейдж в README — AGPL-3.0 (расхождение). «Unlimited forever» — маркетинговое обещание: локальная инференция бесплатна после установки, но нужны GPU (README: 24 ГБ VRAM для Qwen4-35B-A3B; есть CPU/APU-режимы) и Docker. Имена моделей в README («Qwen4-35B») выглядят как будущие/вымышленные — сверять при установке. |
| **FreeCode-Ultra-Local-AI-Agent** | ⚠️ Найден, но слабый | Реальный репозиторий — `punithkumarab/FreeCode-Ultra-Local-AI-Agent-Unlimited`: **0★, 0 форков**, лицензия в API отсутствует (README заявляет MIT — файла LICENSE не проверено). README говорит Ollama + `qwen2.5-coder:7b` / `llama3:8b` / `codellama:13b`, React+Tauri. **Несоответствие:** clone-URL в README ведёт на другого юзера (`punithkumar0927-ctrl`). «Production-grade» — самопиар; для 274-скриптового проекта не проверен. |
| **OpenClaw** | ✅ Реальный, ❌ «без токенов» — неверно | `openclaw/openclaw`: ~397k★, MIT, локальный Gateway, каналы WhatsApp/Telegram/Slack/Discord и др. Но модель — **bring-your-own**: хостинговые подписки/API (Claude, OpenAI) или локальная модель. Бесплатно только локальная. Безопасность: входящие DM — недоверенные, pairing незнакомых отправителей. Для задачи с моделями Source — почти бесполезен; это чат-ассистент, а не кодовый агент. |

### 🎨 Blender / 3D

| Инструмент | Вердикт | Факты |
|---|---|---|
| **Blender Master** (`Malek1414/blender-master`) | ✅ Подтверждён, но новый и несовместим с тулчейном | 0★. GPL-форк Scenario for Blender, локальный сервер `127.0.0.1:8790`, движок ComfyUI или процедурный, «каждый запрос — 0». **Требует Blender 5.0+**, а здесь зафиксирован **4.5.9**; ZIP собирается через `make build` + `uv`. ComfyUI для реальных генераций нужен отдельно. |
| **blender-open-mcp** (`dhakalnirajan/blender-open-mcp`) | ✅ Лучший кандидат из списка | 127★, MIT, Python ≥3.10. MCP-сервер → TCP 9876 → аддон `addon.py` → `bpy`; по умолчанию **Ollama `llama3.2` на `localhost:11434`**, есть LM Studio / llama.cpp / OpenAI-совместимые. «Без API-ключей» — только для локальных бэкендов. Специфика Source/SMD/QC нет: это generic-управление сценой. |
| **AI PBR Material Studio** | ❌ Не найден | Поиск по GitHub: 0 результатов. Ближайшие реальные аналоги: `GeekatplayStudio/ComfyUI_Blender_toolbox` (PBR-экстрактор на Ubisoft CHORD, **gated-модель**, нужен HF-доступ), `AIGODLIKE/ComfyUI-BlenderAI-node` (ComfyUI внутри Blender). Инструмента с заявленными свойствами (Blender 4.2+, офлайн, без аккаунта) под этим именем нет — не устанавливать по описанию. |
| **Polyzon Maker** (`PolyzonOrg/PolyzonMaker`) | ✅ Подтверждён, но не для Source | 7★, MIT, Tauri, Win/macOS/Linux. Каталог: TRELLIS.2, Hunyuan3D, TripoSG/SR, PartCrafter. **Ориентирован на печать: STL/3MF**, не SMD/MDL. Ограничения лицензий: Hunyuan3D — не EU/UK/KR; Pi3/VGGT — CC BY-NC. |
| **Image to 3D (bahaedev)** | ❌ Описание ложно | Реальный аддон (`bahaehmimdi/blender-image-to-3d`, Blender 4.2+). README: **лимит 5 генераций за 3 дня**, картинка **загружается на `api.bahaedev.com`** — это облако, не локальная генерация. |
| **DanDan4-max/image-to-3d** | ✅ Подтверждён, но AMD-специфичен | 1★, MIT, Python. TRELLIS.2 (AMD Vulkan) + TripoSR → `.glb`, офлайн после настройки. «Game-ready» пресет ~20k треугольников, 1024 px. Нет экспорта в Source. Времена в README даны для RX 9070 XT. |
| **Trellis 2 через ComfyUI** | ✅ Подтверждён | Оригинал `microsoft/TRELLIS` (14 668★, MIT). Обёртки: `visualbruno/ComfyUI-Trellis2` (911★, MIT), `PozzettiAndrea/ComfyUI-TRELLIS2` (581★). Нужны ComfyUI + скачанные веса + GPU/VRAM; «без лимитов» верно только в смысле отсутствия облачных квот. |

### 🎮 Модели для Source

| Источник | Вердикт | Факты |
|---|---|---|
| **Source Engine Blender Collection** | ✅ Существует, ⚠️ лицензия Valve | `hisprofile/blenderstuff`: 45 000+ моделей, 45 000+ материалов, 550+ карт из 8 игр Valve, ~40 ГБ, asset library + портеры. Это **порты из игр Valve** — лицензия EULA Valve, не «бесплатная» для редистрибьюции; нужны свои файлы игр. Подходит для референса/изучения, не как чистый исходник для новых моделей. |
| **Modding-assets.net** | ✅ Лучший из источников | CC BY 4.0, grid-friendly, разделы Source/GoldSource, мгновенная загрузка. Сайт просит учётные данные (регистрация/вход) — перед использованием уточнить условия; аттрибуция обязательна. |
| **Gamer-lab** | ⚠️ Объём есть, лицензии нет | `gamer-lab.com`: тысячи моделей GoldSource/Source (NPC, player, weapons, карты). Форумный архив с донорами — как верно замечено в исходном списке, много чужих работ без разрешения. Только с проверкой происхождения каждой модели. |
| **Valve Developer Community (Prop Download Sites)** | ✅ Хаб, а не источник | Официальная вики: страницы «Material download sites» / «Prop Download Sites» — списки внешних сайтов. Сама VDC модели не хостит; лицензия — у каждого сайта. |
| **Gamebanana** | ✅ Крупный, ⚠️ по штучно | Много Source-моделей/скинов/префабов, но лицензии и происхождение — у каждого файла. Нужна проверка на rips/порты. |

---

## 4. Рекомендации (по приоритету для этого проекта)

1. **Не трогать нативный пайплайн** (Blender 4.5.9 + SourceIO + Crowbar +
   `scripts/`). Ни один из ИИ-инструментов не экспортирует SMD/QC.
2. **Пилот: `blender-open-mcp` + Ollama** (`qwen2.5-coder:7b` или
   `llama3.2`) — только для рутины сцены (позы, рендеры-превью,
   правки `bpy`), с ручной проверкой результата. Это единственное
   решение, которое не требует смены Blender и не трогает QC.
3. **ComfyUI + `visualbruno/ComfyUI-Trellis2`** — для черновых пропов
   (как в `props/cyberpunk-monorail-v01`); после генерации — ручная
   доработка в Blender и экспорт через SourceIO. Требует GPU.
4. **OpenMonoAgent** — попробовать на мелких Python-скриптах, если
   есть Docker и GPU; до установки сверить имена моделей и лицензию
   (AGPL-3.0 по бейджу, но API — `NOASSERTION`).
5. **Ассеты:** Modding-assets.net (CC BY 4.0) — в первую очередь;
   Source Engine Blender Collection и Gamebanana — только референс
   и с проверкой происхождения; Gamer-lab — только с той же проверкой.
6. **Пропустить:** Image to 3D (bahaedev) — облако + лимит 5/3 дня;
   «AI PBR Material Studio» — не найден (брать CHORD-toolbox или
   ComfyUI-ноды); FreeCode-Ultra — 0★, непроверен; OpenClaw — чат,
   не код; Polyzon/DanDan4 — печать/`.glb`, не Source.

## 5. Что не делалось

- Ветки не переключались, не сливались и не пушились; только fetch
  remote-tracking refs + чтение.
- Ни один внешний инструмент не устанавливался и не запускался
  (нет GPU-информации; в этой песочнице Blender/StudioMDL не
  запускались и раньше).
- «Безлимитность»/качество генераций не тестировались на железе —
  все оценки выше опираются на README и метаданные репозиториев.
