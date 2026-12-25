# Щитки убраны (решение пользователя 2026-12-23)

«Убери налокотники и наколенники» — выполнено. Никаких строп, чашек и «подвижек» больше нет.

## Мужчины (`compile/v16`)

* удалён `humans/male_04/army/field/part_knee.smd`;
* в `model.qc` строка `studio "part_knee.smd"` закомментирована, bodygroup `knee` теперь `{ blank }`;
* отчёт: [`report_male_v16.json`](report_male_v16.json).

## Женщины

* в `civil_service_female_*_army.qc` ссылок на `part_knee`/`part_elbow` **не было** — в собранные модели
  щитки никогда не попадали; достаточно удалить сами файлы;
* список файлов под удаление: [`female_remove_list.txt`](female_remove_list.txt);
* одной командой на дереве женских моделей:
  `python3 scripts/remove_pads_v1.py --tree <modelsrc> --apply` — удалит SMD и вычистит строки из QC.

## Рендеры «после удаления» (шлем/кепка, жилет, ремни, сапоги — щитков нет)

[`previews/kit_no_pads_v1/`](../previews/kit_no_pads_v1): `kit_male_04.jpg` + 10 женских листов,
по 8 азимутов, сверху и снизу-вверх.

## Скрипт

[`scripts/remove_pads_v1.py`](../scripts/remove_pads_v1.py) — `--dry-run` показывает, что будет удалено;
`--apply` удаляет `part_knee*.smd` / `part_elbow*.smd` и комментирует соответствующие строки в `.qc`.
