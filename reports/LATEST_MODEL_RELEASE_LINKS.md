# Последний опубликованный проект по моделям — ссылки для компиляции

Проверено 2026-12-23 на текущей ветке `arena/076a604c-groennerlandbackuprepo`.
Компиляция — на стороне пользователя: нативный StudioMDL/игра в проекте
не запускались, все архивы ниже — **полные исходники (SMD/QC/VTF/VMT),
не скомпилированные аддоны**.

## Что является «последним»

| | |
|---|---|
| Проект | Civil Service — женские комплекты **FIX05 / V13** (headwear refit) |
| Ветка | `characters/civil-service-women-full-fix05` |
| Коммит (tip) | [`1f408a9e91ad4581c010505e80a63a0cc1e77998`](https://github.com/DrStrasse/GroennerlandBackUpRepo/commit/1f408a9e91ad4581c010505e80a63a0cc1e77998) — 2026-12-21 10:41 UTC |
| Ветка целиком | https://github.com/DrStrasse/GroennerlandBackUpRepo/tree/characters/civil-service-women-full-fix05 |
| Состав | 10 персонажей × 6 ведомств (FG/ORPO/Gestapo/Komitet/Army/Party) = 60 QC; 50 непартийных семейств с реальными рангами 00–16; 360 мешей уборов, 108 подогнанных копий причёсок |
| Предпросмотр | https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/1f408a9e91ad4581c010505e80a63a0cc1e77998/projects/civil_service/female_fix05_full_sources/headwear_source_delivery_v13/preview/WOMEN_ALL_DEPARTMENTS_HEADWEAR_AND_RANKS_PREVIEW.html |

Все три архива ниже — Git LFS. Ссылки закреплены за коммитом `1f408a9e…`,
хеши сверены дважды: указатель LFS в репозитории == `DELIVERY_RECEIPT.json`
в ветке. Если скачали — проверьте перед распаковкой:

```bash
sha256sum <архив>   # должно совпадать с таблицей ниже
```

## Скачать (первичное — V13)

### 1. Женские V13 (основной архив, 60 моделей)

- Ссылка: https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/1f408a9e91ad4581c010505e80a63a0cc1e77998/projects/civil_service/female_fix05_full_sources/headwear_source_delivery_v13/CIVIL_SERVICE_WOMEN_10_CHARACTERS_6_DEPARTMENTS_FIX05_HEADWEAR_REFIT_V13_FULL_SOURCES.zip
- Файл: `CIVIL_SERVICE_WOMEN_10_CHARACTERS_6_DEPARTMENTS_FIX05_HEADWEAR_REFIT_V13_FULL_SOURCES.zip`
- Размер: **1 237 104 814 байт** (~1,18 ГБ)
- SHA-256: `e6e484b79bbcd6d0dfe3e09484966499986b841246ddc3f3bc7760ba384f84ee`
- Документация внутри ветки: https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/1f408a9e91ad4581c010505e80a63a0cc1e77998/projects/civil_service/female_fix05_full_sources/headwear_source_delivery_v13/README.md

### 2. Мужские исходники (отдельно, неизменённые, 15 моделей)

Мужские данные **не смешаны** с женским архивом и побайтно не редактировались
(890 файлов с SHA-проверкой).

- Ссылка: https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/1f408a9e91ad4581c010505e80a63a0cc1e77998/projects/civil_service/men_original_sources_readonly_v13/CIVIL_SERVICE_MEN_3_CHARACTERS_5_DEPARTMENTS_FULL_SOURCES_UNCHANGED_HOLSTER_AUDIT.zip
- Файл: `CIVIL_SERVICE_MEN_3_CHARACTERS_5_DEPARTMENTS_FULL_SOURCES_UNCHANGED_HOLSTER_AUDIT.zip`
- Размер: **215 941 472 байта** (~206 МБ)
- SHA-256: `0ad3c14cd9fdf16710aca7f5c4fa551c167d77bc30929e71bcc32fdb8839bd13`
- Состав: male_04/07/09 × FG/Gestapo/Komitet/ORPO/Party. **Мужского Army нет** — его не добавляли.

### 3. Полный кандидат FIX05 (66 моделей, 1,08 ГБ)

Ранняя/широкая поставка FIX05 (всё, кроме V13-переделки уборов, включая
`verify_sources.py` и каталоги). Если нужен именно V13 — берите №1,
№3 пригоден как база/контроль.

- Ссылка: https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/1f408a9e91ad4581c010505e80a63a0cc1e77998/projects/civil_service/female_fix05_full_sources/CIVIL_SERVICE_WOMEN_ALL_6_DEPARTMENTS_FIX05_SOURCES_CANDIDATE.zip
- Размер: **1 076 165 425 байт** (~1,00 ГБ)
- SHA-256: `8cd6441766ccc2f94898c0e02c3ac2c08a7d39a7d0cbdda09d47d9b637fb8bcb`

## Альтернативный способ скачивания (надёжнее, если браузер ругается на LFS)

```bash
git clone --branch characters/civil-service-women-full-fix05 --single-branch \
  https://github.com/DrStrasse/GroennerlandBackUpRepo.git
cd GroennerlandBackUpRepo
git lfs pull --include="projects/civil_service/female_fix05_full_sources/**,projects/civil_service/men_original_sources_readonly_v13/**"
```

## Перед компиляцией FIX05/V13 — важно

- **Компилятор нужен с лимитом ≥48 материальных слотов**: все 66 моделей
  превышают старый 32-слотовый предел (`PACKAGE_PREFLIGHT.json`,
  `max_material_slots: 48`). С 32-слотовой сборкой нативный этап не пройдёт.
- Открытый дефект: **погоны при подъёме рук** — `rank_motion: FAILED`,
  исправление в поставку не включено. Статика и превью — не доказательство
  анимации.
- `verify_sources.py` (в архиве №3 / в ветке) проверяет целостность по
  `FILES_SHA256.json` офлайн. `compile_all.py` (в `headwear_source_delivery_v13/catalogs_and_manifest/`)
  только печатает 60 команд компиляции — компилятор он не запускает.
- StudioMDL/GMod/flex не запускались. Соблюдайте пары Hair×headwear из
  матриц FIX05 — произвольные сочетания не принимались.

## Предыдущие полные пакеты (если нужны офицеры и эмблемы)

### V35 — офицеры Groennerland (main, 16 QC)

- Ссылка: https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/499b6fa3c10a20347d34faee721d10d9bf73bdcb/compile/v35/sources_v35.zip
- Размер: **241 584 392 байта**; SHA-256: `5d7b734b1455c61c418574f70f6b91cac7e05540854406d92e18b3f521348528`
- Инструкция: https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/499b6fa3c10a20347d34faee721d10d9bf73bdcb/compile/v35/README.md
- Перед компиляцией обязательно: `python install_materials.py --game "ПУТЬ/garrysmod"` + `--verify-only`.
  Нужен современный GMod StudioMDL с лимитом 64 материалов.

### Эмблемы отделов v1 — 4 отдельных аддона (на main)

| Отдел | Ссылка | Размер | SHA-256 |
|---|---|---|---|
| FG | https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/499b6fa3c10a20347d34faee721d10d9bf73bdcb/compile/emblems/v1/gr_emblem_fg_sources_v1.zip | 4 046 206 | `5635a7c789afc6310aa1762b10b5462f70189109384898e0762f60bbf464fff0` |
| ORPO | https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/499b6fa3c10a20347d34faee721d10d9bf73bdcb/compile/emblems/v1/gr_emblem_orpo_sources_v1.zip | 3 245 782 | `f12b0c9c3555b49c2ee38cbc2a9399a24236258d5f7b5f6070f620de71e2272e` |
| Gestapo | https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/499b6fa3c10a20347d34faee721d10d9bf73bdcb/compile/emblems/v1/gr_emblem_gestapo_sources_v1.zip | 2 909 827 | `614a4a582c85978117ec546fbbcd4331c2bce64f451d23a43ad689cc6b381859` |
| Komitet | https://github.com/DrStrasse/GroennerlandBackUpRepo/blob/499b6fa3c10a20347d34faee721d10d9bf73bdcb/compile/emblems/v1/gr_emblem_komitet_sources_v1.zip | 2 869 932 | `72cae5b56a0cd53fe039f4dab109dbe9a74508c7f9876c8d902808e43219e860` |

GitHub Releases в репозитории **нет** — все поставки только через ветки/коммиты выше.
