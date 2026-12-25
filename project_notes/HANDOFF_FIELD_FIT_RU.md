# Передача: посадка боевого комплекта на женщинах

Ветка: `arena/5f4ffc4c-groennerlandbackuprepo`. Отвечать пользователю по-русски, коротко, без лишних вопросов, беречь токены, всё сразу публиковать на GitHub.

## Решения пользователя
- Уборы: **V13**, refit v1 отвергнут (пробития, см. `previews/split_parts_2026-12-23/`). У Hawke `_hair` брать V12.
- Шлем на женщинах сидит плохо; проверить и отдельно подогнать шлем, наколенники, налокотники. У мужчин (эталон male_04) уже настроено — мужчин не менять.
- Смотреть со всех углов, включая сверху и снизу.

## Источники
- Наборы: ветка `arena/076a604c-groennerlandbackuprepo`, `field_sets_v1/modelsrc.zip.00-02` (cat + unzip).
- Тела женщин: ветка `characters/civil-service-women-full-fix05`, `projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/modelsrc`.
- Патч V13: ветка `arena/7fc2cdb4-groennerlandbackuprepo`, `.../v13_headwear_fit/packs/gr_female_fix05_v13_headwear.zip`.
- Мужчины: `main`, `compile/v16/modelsrc/humans/...` (male_07/09 тело fg/parade содержит фуражку, вырезать).
- Текстуры в LFS, из песочницы недоступны. Blender нет: рендер свой, `scripts/render_split_parts.py`.

## Состояние: v2 готова и опубликована
- Модели: `field_fit_v2/field_fit_v2_female.zip`, инструкция `field_fit_v2/README.md`, цифры `field_fit_v2/fit_report.json`.
- Рендеры: `previews/field_fit_v2/README.md`.
- Скрипты: `scripts/fit_field_female.py` (`--fit`, `--render`), `scripts/render_split_parts.py`.

## Как воспроизвести
Рабочий каталог (пример /tmp/w): `z/field` = распакованный field_sets_v1; `fix05/` = sparse checkout source_current (common/head.smd, common/fix05_bare_scalp.smd у hawke; fg: upper_long, native_f_pants_in_boots, native_f_hands_gloves, belt, project_f_rank_00, native_*_hair, fix05_hair_hat*); `v13out/` = вывод apply_headwear_patch.py; `men/male_0X/{body,head}.smd`.
venv: pip install numpy numba pillow scipy. Картинки читать по абсолютному пути и под новым именем (кэш).

## v3 (готово 2026-12-23)
- Щитки: актуальная версия `pads_v4/` (`scripts/fit_pads_v4.py`), ждёт оценки; v3 отклонена.
- Уборы всех 6 отделов: `headwear_v14/` (`apply_v14.py` поверх modelsrc с V13). Скрипты `fit_hats_v14.py` (`--fit`, `--merge`, `--retuck`, `--render`), `export_hats_v14.py --pack headwear_v14`.

## Дальше (если попросит пользователь)
1. Вписать `field_hair.smd` и полевые группы в QC всех 50 женских моделей.
2. StudioMDL и игра у пользователя.
3. Мелкие проколы полевого шлема: female_01/03/zoey, затылок female_07.
4. Мужские налокотники (только с согласия пользователя).
