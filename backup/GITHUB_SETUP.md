# GitHub: резервная копия создана и проверена

Репозиторий: https://github.com/DrStrasse/GroennerlandBackUpRepo
SSH: `git@github.com:DrStrasse/GroennerlandBackUpRepo.git`

Исходная история main сохранена. Базовый коммит ассетов: `9598c2bc99a0179c70d894db56ad771ba4fcd2be`; после него добавлены проверочные записи. Использовать актуальную ветку main.

## Восстановление
1. Установить Git и Git LFS. Для использованного LFS3.8.1 официальный релиз: https://github.com/git-lfs/git-lfs/releases/tag/v3.8.1 .
2. Войти в GitHub своим обычным безопасным способом. Не использовать опубликованный в переписке PAT — его отозвать.
3. Выполнить:
```sh
git lfs install
git clone git@github.com:DrStrasse/GroennerlandBackUpRepo.git
cd GroennerlandBackUpRepo
git lfs pull
git lfs fsck
python scripts/check_backup_manifest_git.py .
```
4. Открыть `GROENNERLAND_MEMORY.md` и нужную `.blend`-сцену. Последние человеческие офисный/парадный — design/v06; парадный киборг — design/v05; полевой человек — design/v04.

Не использовать один только Download ZIP с сайта как гарантию получения настоящих LFS-ассетов: надёжный способ — clone + git lfs pull.

## Что сохранено и проверено
Исходники/архивы, рабочие модели и текстуры, рендеры и HTML-галереи, записи, скрипты, SourceIO/Blender Source Tools с лицензиями. Инвентарь SHA256 — `BACKUP_MANIFEST.json` в корне репозитория. Проверки: `BACKUP_VERIFICATION.json` и `backup/RESTORE_SAMPLE_VERIFICATION.json`.

Все706 уникальных LFS-объектов подтверждены доступными; реально скачаны и сверены4 контрольных Blender-файла, включая CWTC150МБ. Локальные Git fsck / Git LFS fsck прошли.

## Что исключено
Установленная программа Blender, кэши, приватные ключи, токены, история переписки и внутренние .git сторонних инструментов. Версия Blender4.5.9 и официальный источник восстановления записаны в tools/SETUP_NOTES.md и единой памяти. Источники самих инструментов сохранены.

Приватный Deploy key не входит в репозиторий и существует только временно в текущей среде. Публичный ключ в github-backup.pub безопасен для хранения. Удалять Deploy key следует после завершения нужных последующих обновлений; автоматической постоянной синхронизации здесь нет.
