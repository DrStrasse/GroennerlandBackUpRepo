# Карта наработок

| Папка | Что внутри | Как использовать |
|---|---|---|
| source_current/modelsrc/<model>/common | текущие общие меши/анимации конкретного оставшегося персонажа | рабочая модельная база |
| source_current/modelsrc/<model>/{fg,orpo,gestapo,komitet,army,party} | отдельные QC, одежда, реальные ранги, базовые/внешне-волосные уборы | брать вместе с common и материальными зависимостями |
| source_current/addon/materials | текущие VMT/VTF, общие и модельные ресурсы | Git LFS для бинарных файлов; не вырезать общие по догадке |
| source_current/texture_sources и textures | имеющиеся редактируемые PNG-мастера и исходные текстурные входы | не все старые VTF имели PNG-мастера; можно декодировать helper-скриптом |
| workbench/code | все сохранённые рабочие Python-скрипты | исторические, частично sanitised; не запускать слепо |
| workbench/reports/current_v12 | записи удаления/публикации актуального набора | вместе с CURRENT_STATE, не вместо manifest |
| workbench/reports/historical | QA/fit/pose/build/upload-данные старых стадий | статусы действуют только для своей версии |
| workbench/notes | все сохранённые Markdown/TXT заметки | полная хронология; старые команды/числа могут быть устаревшими |
| workbench/logs | отдельные текущие и исторические журналы | приватная конфигурация/подписанные query redacted |
| workbench/history/reviews | прежние JPG/PDF, включая отвергнутые варианты | НЕ текущий состав, не приёмка |
| workbench/history/checkpoints/archives | сохранённые небольшие контрольные архивы | приватные строки внутри при необходимости sanitised; оригинальный/публичный SHA в inventory |
| workbench/history/checkpoints/unpacked | те же исторические редактируемые входы по папкам | могут содержать Wraith — не возвращать в активный пак |
| workbench/uniform_fix02,uniform_v04_modular,approval_v06 | нужные generic helpers из соседних папок | справочные зависимости, не изменение мужчин/других паков |

История сохранена отдельно сознательно: пользователь попросил все наработки, но одновременно исключил Wraith из активного пака. Эти требования не противоречат друг другу. source_current содержит только оставшихся10 персонажей, история не участвует в текущем compile_all.

Скрипты лежат плоско в code для сохранения имён и перекрёстных импортов. Тематический индекс — code/README.md. Полный машинный список с SHA, происхождением и redaction-флагами — EXPORT_INVENTORY.jsonl. Итоговые части/коммиты — PUBLICATION_CHUNKS.md. Отчёт sanitisation — SANITIZATION_REPORT.json.
