# Groennerland · ЖД-исходники V07

Основа — утверждённый дизайн V06. Полный самостоятельный пакет: **44 QC, 406 SMD, 39 пар VMT/VTF + PNG**, коллизии, три LOD, сцена и сборщик.

- **[Скачать полный архив](gr_railway_smd_qc_textures_v07.zip)** — 34 430 549 байт. В GitHub нажать **Download raw file**, чтобы скачать настоящий LFS-архив, а не указатель.
- [Исходники по папкам](gr_railway_sources_v07/)
- [Инструкция](gr_railway_sources_v07/README_RU.md) · [Подробная сборка](gr_railway_sources_v07/BUILD_GUIDE_RU.md)
- [QC/SMD моделей](gr_railway_sources_v07/modelsrc/) · [VMT/VTF](gr_railway_sources_v07/materials/) · [PNG](gr_railway_sources_v07/texture_sources/)
- [Проверка исходников](gr_railway_sources_v07/metadata/SOURCE_VALIDATION.json) · [Проверка коллизий](gr_railway_sources_v07/metadata/COLLISION_SOURCE_QA.json)
- [SHA-256](SHA256SUMS.txt)

SHA-256 архива: `cc09e8f446845154a0fb53d502ce499ca63865fe7210da5832e78e633d65600b`.

**Исходники проверены; StudioMDL и игра не запускались. MDL/VVD/VTX/PHY отсутствуют.** Сборка на Windows: распаковать ZIP → `validate_sources.cmd` → `compile_all.cmd`. Указан пользовательский путь StudioMDL `D:\STEAM\steamapps\common\GarrysMod\bin\studiomdl.exe`.

Локомотив прямой и статичный левый R600-fit — отдельные модели. Вагон, пустая платформа, контейнер, балка, опоры и инфраструктура не слиты. Стрелки — взаимоисключающие статичные состояния, без игровой логики.

Сцена восстановлена из сохранённых скриптов V02–V06 без персонажей примерки; побитовое совпадение с ранее опубликованным blend не проверялось.

Для получения всех распакованных LFS-файлов через Git выполнить `git lfs pull`. Обычный Download ZIP всего репозитория не является гарантией получения реальных LFS-файлов; предпочтителен отдельный полный архив выше или clone + LFS.

Публикация изолирована в ЖД-ветке. `main`, V05/V06 и релизы персонажей не изменяются.
