# Ремень вытянут из тела (v4) — без вырезаний и без новых деталей

Сделано ровно то, что просили: **тот же самый ремень**, ничего не удалено и ничего не добавлено.

* вершин 6 069, треугольников 2 023 — **ровно как в исходном `part_belt.smd`**;
* UV, материалы, веса, привязка костей — исходные (пересчитаны только координаты вершин);
* пряжка, подсумок, подвес кобуры — на месте, форма ремня сохранена;
* каждая угловая секция ремня сдвинута **только наружу** (внутрь запрещено): внутренняя поверхность
  ставится на мундир с зазором 1,5 мм. Сдвиг: медиана 0,0 см, максимум 0,44 см — то есть там, где ремень
  сидел нормально, он не тронут, а где впивался — вытянут до 4,4 мм.

## Файлы

* [`parts/male_04/army/field/part_belt.smd`](parts/male_04/army/field/part_belt.smd) — подмена в
  `compile/v16/modelsrc/humans/male_04/army/field/`
* отчёт: [`report.json`](report.json)
* рендеры до/после (8 азимутов): [`previews/kit_male_v4/before.jpg`](../../blob/arena/20f43703-groennerlandbackuprepo/previews/kit_male_v4/before.jpg) →
  [`previews/kit_male_v4/v4.jpg`](../../blob/arena/20f43703-groennerlandbackuprepo/previews/kit_male_v4/v4.jpg)
* скрипт: [`scripts/belt_stretch_v1.py`](../scripts/belt_stretch_v1.py) — `--src … --out … [--render …]`
