# Набор для сборки v2: реактор ДМ-4 v8.2 + пропы съезда v8

**Что это.** Готовые к нативной компиляции исходники двух паков, скрипт
предполётной проверки и запускалка StudioMDL. Скрипты пишут логи и отчёт с
хешами, чтобы было видно, что именно компилировалось.

**Чего здесь нет и почему.** Самого компилятора. `studiomdl.exe` — закрытая
утилита Valve из Source SDK; в песочнице, где собирались паки, её нет, Garry's Mod
тоже нет, а Wine из `toolchain/` не запускает ни Crowbar, ни studiomdl (это
зафиксировано в `toolchain/README.md`). Поэтому в отчётах паков честно стоит
`compiled: false`, `game_executed: false`: геометрия и материалы проверены
разбором SMD/VMT/VTF и рендерами, но **не** компилятором и **не** в игре.

## Что скачать

| Пак | Модели | Ссылка |
|---|---|---|
| `gr_darkmatter_reactor_v8_2.zip` | 5 (зал, ядро, обход, рабочее место оператора, терминал доступа) | https://github.com/DrStrasse/GroennerlandBackUpRepo/raw/arena/7fc2cdb4-groennerlandbackuprepo/sources/darkmatter_reactor_2026-12-19/packs/gr_darkmatter_reactor_v8_2.zip |
| `gr_congress_props_v8.zip` | 58 (флаги, баннеры, символика, микрофоны, алфавит) | https://github.com/DrStrasse/GroennerlandBackUpRepo/raw/arena/7fc2cdb4-groennerlandbackuprepo/sources/props_2026-12-19/packs/gr_congress_props_v8.zip |

Распакуйте в две разные папки, например `D:\gr\reactor` и `D:\gr\props`.
Внутри каждой: `modelsrc\gr\props\<модель>\*.qc` и `materials\models\gr\...`.

## Порядок сборки

1. **Материалы в игру.** StudioMDL ищет текстуры в `materials\` папки игры.
   Без этого шага модели либо не соберутся, либо соберутся с `Material not found`:

   ```bat
   python install_materials.py --game "C:\Program Files (x86)\Steam\steamapps\common\GarrysMod\garrysmod" --pack-root "D:\gr\reactor" --pack-root "D:\gr\props"
   python install_materials.py --game "...\garrysmod" --pack-root "D:\gr\reactor" --pack-root "D:\gr\props" --verify-only
   ```

   Скрипт только копирует и сверяет sha256, ничего не удаляет. Второй запуск с
   `--verify-only` должен напечатать `отсутствовало 0, отличалось 0`.

2. **Предполётная проверка** (её же вызывает запускалка):

   ```bat
   python preflight.py --pack "D:\gr\reactor"
   python preflight.py --pack "D:\gr\props"
   ```

   Проверяется: разбор каждого QC (`$modelname`, `$cdmaterials`, `$body`,
   `$collisionmodel`), наличие всех SMD, материал у каждого треугольника,
   VMT на каждый материал, существование VTF по `$basetexture`/`$bumpmap`,
   читаемость заголовка VTF, лимит 64 материала на модель и уникальность
   `$modelname`. Оба пака проходят с `блокирующих: 0` (отчёты
   `PREFLIGHT_reactor.json`, `PREFLIGHT_props.json`).

3. **План без компиляции:**

   ```bat
   python compile_all.py --dry-run --pack-root "D:\gr\reactor" --pack-root "D:\gr\props"
   ```

   Должно быть `"selected": 62`, `"problems": []`.

4. **Сама сборка:**

   ```bat
   python compile_all.py --studiomdl "C:\GModSDK\bin\studiomdl.exe" --game "...\garrysmod" --pack-root "D:\gr\reactor" --pack-root "D:\gr\props"
   ```

   На каждый QC запускается `studiomdl -nop4 -game <игра> <qc>`. Успех
   засчитывается только если: код возврата 0, в логе нет `ERROR`/`FATAL`/
   `EXCEPTION_ACCESS_VIOLATION`, и появились свежие `.mdl`, `.vvd`, `.dx90.vtx`
   (и `.phy`, если в QC есть `$collisionmodel`). Логи — в `compile_logs\`,
   отчёт по каждому прогону — `compile_logs\runs.json`.

## Что скрипт проверить не может

* **Вид в игре.** Компилятор не проверяет, красиво ли; это делает только глаз.
* **Физику.** `.phy` создаётся, но столкновения и `$mass` проверяются в игре.
* **Материалы, которых нет в игре.** Проверка идёт по папке игры; если вы
  ставили материалы в другую игру или аддон, `install_materials.py` об этом не знает.
* **Лимит материалов движка.** В старом GMod MOD-режиме было 32 материала на
  модель, в современном — 64. В этих паках максимум 9 на модель, запас есть.

## Что ещё лежит в паке пропов и не используется моделями

Предполётная проверка нашла 4 материала, которые поставляются вместе с паком,
но ни одна модель на них не ссылается: `gr_cloth_black`, `gr_cloth_red`,
`gr_emblem_square`, `gr_leather`. Это остаток библиотеки тканей и кожи; на
компиляцию они не влияют, но если нужен минимальный аддон, их можно не ставить.
Полный список материалов — в `PREFLIGHT_props.json`.

## Честная строка в отчёте

После прогона пришлите `compile_logs\runs.json` — по нему видно, какие модели
собрались, с какими хешами входов и компилятора. До этого момента в отчётах
паков остаётся `compiled: false`, `game_executed: false`, и я не буду писать,
что сборка прошла.
