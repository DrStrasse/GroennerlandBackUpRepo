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

## Состояние
- [ ] диагностика со всех углов
- [ ] подгонка: шлем / колени / локти / волосы под шлемом
- [ ] публикация SMD и рендеров
