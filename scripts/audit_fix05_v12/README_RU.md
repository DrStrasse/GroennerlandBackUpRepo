# Аудит передачи `agent_handoff_v12` (женский FIX05, V12)

Три скрипта без внешних зависимостей (Python 3.11, только stdlib). Читают объекты
git напрямую, поэтому **не требуют распаковки 6.7 GB и не требуют Git LFS**:
бинарники проверяются по oid/размеру из указателей LFS.

Разбор и выводы: `reports/CIVIL_SERVICE_WOMEN_FIX05_V12_ANALYSIS_RU.md`.

## Порядок запуска

```bash
C=bad9a5a04288d0dfbcd9d588d618bc201cd6758b

python3 scripts/audit_fix05_v12/audit_manifest.py --commit $C
python3 scripts/audit_fix05_v12/audit_qc.py --commit $C --json-out /tmp/qc.json
python3 scripts/audit_fix05_v12/audit_smd.py --commit $C --qc-json /tmp/qc.json --json-out /tmp/smd.json
```

| Скрипт | Что проверяет | Время |
|---|---|---|
| `audit_manifest.py` | все 4 604 записи `FILES_SHA256.json`: текст — sha256+размер байт-в-байт, бинарники — oid/размер LFS; плюс отсутствующие/лишние файлы | ~45 с |
| `audit_qc.py` | порядок и состав бодигрупп в QC против `MODELS.json`, число состояний, blank/SMD на местах, разрешение всех `$model`/`studio`/`$collisionjoints`/`$sequence`/`flexfile`, семьи рангов; пишет `qc.json` | ~1 с |
| `audit_smd.py` | по всем уникальным SMD: треугольники, вершины, материалы, число костей, сумма весов (допуск 2 %), оценка сварки по (позиция, нормаль, UV), bbox; агрегаты по QC и оценка `.vvd` | ~2.5 мин |

Коды возврата: `0` — без расхождений, `1` — есть расхождения (печатаются списком).

## Опции

`--repo PATH` — путь к клону (по умолчанию текущий каталог).
`--commit SHA` — обязательный; коммит, где лежит передача.
`--prefix PATH` — каталог с `source_current/` внутри передачи
(по умолчанию `projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/`).

Нужен частичный клон, в котором есть объекты этой ветки:

```bash
git clone --filter=blob:none --no-checkout --single-branch \
    --branch characters/civil-service-women-full-fix05 \
    https://github.com/DrStrasse/GroennerlandBackUpRepo.git work
cd work && git checkout characters/civil-service-women-full-fix05
```

Внимание: `audit_smd.py` вычитывает ~6 GB объектов из локального репозитория —
это чтение с диска, а не сеть.
