# Ремень v6 — старый ремень удалён из модели, новый построен и вставлен в модель

Старый `part_belt.smd` **заменён** в самой модели:
`compile/v16/modelsrc/humans/male_04/army/field/part_belt.smd`.
Копия исходного файла для сравнения: `kit_male_v6/parts/male_04/army/field/part_belt_original.smd`.

## Новый ремень

* **замкнутое кольцо** по всему обхвату: 192 сегмента, высота 5,0 см, толщина 1,1 см;
* внутренняя поверхность в **3 мм** от мундира; профиль обхвата мундира по 96 секторам,
  сглажен по кругу, локальные выступы (руки, сторона кобуры) ограничены +1,2 см от медианы —
  ремень идёт по талии и не оттопыривается;
* высота как у прежнего ремня: центр 89,4 см, полоса 86,9…91,9 см;
* фурнитура исходного ремня сохранена (пряжка, подсумок, подвес кобуры) и **посажена на новый ремень**
  — каждая деталь сдвинута наружу так, чтобы её внутренняя поверхность легла на внешнюю сторону ремня;
* текстура и веса: UV и веса взяты с ближайших вершин исходной стропы (те же кости `Bip01_Spine…`),
  материал `palette`.

## Файлы и рендеры

* модель: [`compile/v16/modelsrc/humans/male_04/army/field/part_belt.smd`](../../blob/arena/20f43703-groennerlandbackuprepo/compile/v16/modelsrc/humans/male_04/army/field/part_belt.smd)
* копия для подмены: [`kit_male_v6/parts/male_04/army/field/part_belt.smd`](parts/male_04/army/field/part_belt.smd)
* весь комплект, 8 азимутов: [`previews/kit_male_v6/full_body_v6.jpg`](../../blob/arena/20f43703-groennerlandbackuprepo/previews/kit_male_v6/full_body_v6.jpg)
* пояс крупно, до/после: [`previews/kit_male_v6/waist_before_after.jpg`](../../blob/arena/20f43703-groennerlandbackuprepo/previews/kit_male_v6/waist_before_after.jpg)
* скрипт: [`scripts/belt_wrap_v1.py`](../scripts/belt_wrap_v1.py) — `--gap --height --thick --out`
