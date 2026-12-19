# female_01 — гражданская служба (6 подразделений) — превью моделей

Рендеры исходников SMD, собранные скриптом `scripts/render_smd_preview.py`
(Blender 5.0 / Cycles, CPU, без GPU и без OpenGL-стека).

Открывать: `prev_f01/index.html` — галерея со всеми ракурсами.

## Состав

- `army` · default: front, threequarter · full: front, threequarter
- `fg` · default: front, threequarter · full: front, threequarter
- `gestapo` · default: front, threequarter · full: front, threequarter
- `komitet` · default: front, threequarter · full: front, threequarter
- `orpo` · default: front, threequarter · full: front, threequarter
- `party` · default: front, threequarter · full: front, threequarter

## Важно

- Текстур в архиве исходников нет, поэтому материалы показаны условной палитрой
  (сукно / кожа / металл / стекло / золото / красная повязка) — видно геометрию,
  посадку и разбивку по материалам, но не реальные цвета текстур.
- Комплект «по умолчанию» — нулевой индекс каждого `$bodygroup` (как в игре по умолчанию),
  «полный комплект» — первый непустой вариант каждого `$bodygroup`.
- Поза — bind-поза SMD (T-поза), анимации в превью не применяются.
