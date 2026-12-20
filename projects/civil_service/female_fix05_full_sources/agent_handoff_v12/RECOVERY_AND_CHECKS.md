# Получение частей, проверки и безопасное восстановление

## Брать исходники по папкам
Эта папка находится в `projects/civil_service/female_fix05_full_sources/agent_handoff_v12` ветки `characters/civil-service-women-full-fix05` репозитория `https://github.com/DrStrasse/GroennerlandBackUpRepo`. Используйте sparse checkout/partial clone, а не старые runtime-кэши. Бинарные VTF/PNG/PDF/архивы хранятся через Git LFS; SMD/QC/VTA и код — обычные Git-файлы, кроме действительно слишком больших файлов.

Пример (замените WORK на свою папку):
```bash
GIT_LFS_SKIP_SMUDGE=1 git clone --filter=blob:none --no-checkout --single-branch --branch characters/civil-service-women-full-fix05 https://github.com/DrStrasse/GroennerlandBackUpRepo.git WORK
cd WORK
git sparse-checkout init --cone
git sparse-checkout set projects/civil_service/female_fix05_full_sources/agent_handoff_v12
git checkout characters/civil-service-women-full-fix05
git lfs pull --include="projects/civil_service/female_fix05_full_sources/agent_handoff_v12/source_current/**" --exclude="projects/civil_service/female_fix05_full_sources/agent_handoff_v12/workbench/history/**"
```
Для одной головы/ведомства выбирайте `source_current/modelsrc/<model>/common` + нужную папку ведомства; зависимости материалов смотрите в QC `$cdmaterials` и VMT, не удаляйте общие ресурсы по названию. Для гарантированно полного набора удобнее весь source_current или проверенный ZIP V12.

## Автономные проверки
Из source_current:
```bash
python verify_sources.py
python compile_all.py
python tools/short_hair_v10/rebuild_texture_masters.py --verify-only
```
Первая команда проверяет4604 записи/размеры/хеши. Вторая только печатает60 команд, не запускает StudioMDL. Третья проверяет сохранившиеся PNG→VTF мастера Hawke (NumPy/Pillow). Для actual compile нужны ваши легальные StudioMDL/game paths и явный --run; успешная компиляция ещё не игровая приёмка.

## Эталоны и откат
Сначала сделать отдельную копию source_current или новую Git-ветку. Зафиксировать SHA и перечень изменений; перед записью разрывать hardlink. После правок повторно проверить все локальные ссылки/состояния и защищённые активы. Не перезаписывать старые опубликованные ZIP/PDF и не менять историю force push.

Авторитетный полный ZIP и SHA находятся в LINKS.md/CURRENT_STATE.md. Старые restore_local_wraith_v11/restore_current_for_short_base/install_dual_headwear и похожие скрипты относятся к другим базовым версиям. Они могут восстановить Wraith/не тот состав/повторно сжать геометрию. Читать как историю, не запускать на текущем паке.

## Секреты и среда
В выгрузке нет ключей, токенов, .env или auth-каталогов. Исторические auth-path ссылки заменены __SET_* / __REDACTED_*. Если действительно нужна новая публикация/восстановление из закрытого ресурса, используйте собственную разрешённую конфигурацию. Не копируйте секреты в коммиты/логи. Скрипты workbench сохраняют исходные /var/tmp и соседние пути; это не сертифицированная переносимая one-click сборка. Поддерживающие generic Python-модули сохранены рядом, но пути/версии всё равно проверять вручную.
