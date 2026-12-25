# Разбор третьей входящей загрузки (`incoming_batch3_v1/`)

Сводный индекс результатов анализа 42 файлов из `main` (коммиты `7996fbb..f677701`):

* [`ANALYSIS_RU.md`](ANALYSIS_RU.md) — подробный разбор 3 групп загрузки (6Б5/М88/КГБ, Star Wars, USS Commander/Grunt), дефекты геометрии/QC/VRD и сводная таблица полноты QC.
* [`NATGUARD_AUDIT_RU.md`](NATGUARD_AUDIT_RU.md) — сверка недостающих файлов NatGuard: 10 из 37 уже загружены в `7996fbb`, осталось 27.
* [`ANALYSIS.json`](ANALYSIS.json) — машиночитаемые метрики всех 42 файлов (пути, коммиты, размеры, SHA-256, трисы, кости, вырожденные грани, материалы).
* [`REFS.json`](REFS.json) — полный разбор всех `$model`, `$bodygroup`, `$animation`, `$collisionmodel`, `$collisionjoints` и VRD-хелперов.
* [`MANIFEST.json`](MANIFEST.json) — манифест 42 исходных файлов в корне репозитория (без дублирования 101 МБ).
* [`INCOMPLETE_MISSING.txt`](INCOMPLETE_MISSING.txt) — единый текстовый список недостающих ссылок для QC 3-й загрузки и обновлённый список NatGuard (27 оставшихся).

## Превью без текстур

* [`previews/incoming_batch3/batch3_groenner_6b5_m88.jpg`](../previews/incoming_batch3/batch3_groenner_6b5_m88.jpg)
* [`previews/incoming_batch3/batch3_star_wars.jpg`](../previews/incoming_batch3/batch3_star_wars.jpg)
* [`previews/incoming_batch3/batch3_uss_commander.jpg`](../previews/incoming_batch3/batch3_uss_commander.jpg)
* [`previews/incoming_batch3/batch3_natguard_found10.jpg`](../previews/incoming_batch3/batch3_natguard_found10.jpg)
