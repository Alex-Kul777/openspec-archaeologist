# asset-pipeline Specification

## Purpose
Домен asset-pipeline описывает офлайн-конвейер подготовки ресурсов для NES ROM, включающий генерацию CHR-графики, математических таблиц и структур данных для 3D-моделей и игрока. Эти Python- и JS-скрипты работают на этапе сборки, создавая бинарные и текстовые артефакты, которые затем подключаются к C/assembly-коду и проверяются через интеграционные тесты на базе jsnes. Целью домена является обеспечение воспроизводимой и согласованной генерации ресурсов, необходимых для корректной работы графики и игрового кода в novadrift.nes и связанных плеерах.

## ADDED Requirements

### Requirement: Генерация CHR-графики и заголовка src/gfx.h
Скрипт tools/gen_chr.py SHALL генерировать бинарный файл build/chr.bin и заголовок src/gfx.h на основе словаря FONT при вызове из сборочного скрипта build.sh.

#### Scenario: Запуск сборочного скрипта build.sh
- **WHEN** build.sh выполняет шаг python3 tools/gen_chr.py.
- **THEN** при успешной генерации результатом SHALL быть наличие файлов build/chr.bin и src/gfx.h в соответствии с данными шрифта из FONT в tools/gen_chr.py.

#### Scenario: Определение шрифтовых глифов в FONT
- **WHEN** tools/gen_chr.py интерпретирует текстовые шаблоны глифов (например для символов 'A', 'B', '0', '1').
- **THEN** при обработке словаря FONT скрипт SHALL преобразовывать строковые описания символов в бинарное содержимое tiles для записи в build/chr.bin.

_Evidence: tools/gen_chr.py, build.sh_

### Requirement: Генерация таблиц адресов и математических функций для графического движка
Скрипт tools/gen_tables.py SHALL генерировать файл build/tables.inc с сегментами ALTAB и RODATA, содержащими таблицы адресов тайлов, математические таблицы и данные для функций ratio и _proj_ratio в src/gfx3d.s.

#### Scenario: Формирование сегмента ALTAB
- **WHEN** tools/gen_tables.py добавляет в out сегмент .segment "ALTAB" и вызывает emit() для adr_hi, adr_lo_t и adr_lo_b.
- **THEN** таблицы adr_hi, adr_lo_t и adr_lo_b SHALL содержать 192 выровненных по странице адреса тайлов и дополнительные нулевые значения для использования NMI-загрузчиком без пересечения страниц.

#### Scenario: Использование таблиц sqlo/sqhi и _sintab в коде src/gfx3d.s
- **WHEN** src/gfx3d.s обращается к переменным sqlo, sqhi, _sintab и другим таблицам, объявленным в build/tables.inc.
- **THEN** функции ratio и _proj_ratio SHALL опираться на значения, сгенерированные в build/tables.inc, чтобы корректно выполнять расчёт отношений и проекций координат.

_Evidence: tools/gen_tables.py, src/gfx3d.s_

### Requirement: Описание и использование 3D-моделей через MODELS
Система описания MODELS в tools/gen_tables.py SHALL задавать параметры 3D-моделей так, чтобы соответствующие таблицы и коэффиценты могли использоваться процедурами wireframe-рендера в src/gfx3d.s.

#### Scenario: Определение модели "raider"
- **WHEN** tools.gen_tables.py обходит словарь MODELS и записывает данные о shift, verts и edges в out.
- **THEN** описанные в MODELS["raider"] вершины и рёбра SHALL быть конвертированы в байтовые структуры в build/tables.inc для последующего использования в процедурах _obj_wire_cofactor и других частях wireframe-рендера.

#### Scenario: Расчёт коэффицентов ко-факторов в _obj_wire_cofactor
- **WHEN** src/gfx3d.s выполняет код _obj_wire_cofactor и вызывает mulacc с индексами из cof_a/cof_b/cof_c и данными mmag/msgn.
- **THEN** таблицы cof_a, cof_b, cof_c, mmag и msgn SHALL быть согласованы с данными MODELS, чтобы mulacc и _obj_wire_cofactor корректно вычисляли весовые суммы для линий модели.

_Evidence: tools/gen_tables.py, src/gfx3d.s_

### Requirement: Сборка ROM novadrift.nes и подготовка окружения для тестов
Сборочный скрипт build.sh SHALL формировать ROM novadrift.nes из исходников и подготовленных ресурсов, обеспечивая возможность его загрузки и тестирования через класс Game в tools/kross-test-rom.js.

#### Scenario: Создание ROM через cc65/ca65/ld65
- **WHEN** build.sh вызывает ld65 и затем cp build/kross-current.nes novadrift.nes.
- **THEN** после выполнения команд cc65, ca65 и ld65 в build.sh результирующий файл build/kross-current.nes SHALL быть скопирован в novadrift.nes для последующей загрузки тестами.

#### Scenario: Инициализация класса Game в tools/kross-test-rom.js
- **WHEN** tools/kross-test-rom.js читает файлы novadrift.nes, build/novadrift.dbg и build/novadrift.lbl и наполняет объект symbols, который применяется в методах address() и call().
- **THEN** при создании объекта Game ROM novadrift.nes SHALL загружаться в jsnes.NES, а символы из build/novadrift.dbg и build/novadrift.lbl SHALL использоваться для разрешения адресов процедур.

_Evidence: build.sh, tools/make_player.py, tools/kross-test-rom.js_

### Requirement: Детерминированное тестирование веб-плеера ROM через эмуляцию браузера
Скрипт tools/kross-test-player.js SHALL эмулировать браузерное окружение и проверять согласованность HTML-страниц и ссылок на novadrift.nes при запуске веб-плеера в Node.js.

#### Scenario: Проверка согласованности play.html и index.html
- **WHEN** tools/kross-test-player.js читает файлы play.html и index.html и выполняет assert.equal и assert.match над строкой html.
- **THEN** скрипт SHALL проверять, что содержимое index.html идентично play.html, и что HTML содержит ссылку href="novadrift.nes" download="novadrift.nes".

#### Scenario: Эмуляция DOM и аудио в среде Node.js
- **WHEN** tools/kross-test-player.js наполняет объект env полями document, jsnes, Uint8ClampedArray, AudioContext, navigator, performance и localStorage и использует их как контекст исполнения для кода веб-плеера.
- **THEN** созданные объекты document, узлы canvas и AudioContext SHALL предоставлять минимально необходимый интерфейс (getContext, addEventListener, createScriptProcessor и т.п.) для корректного выполнения встроенных <script> блоков из play.html в vm.

_Evidence: tools/kross-test-player.js, play.html, index.html_
