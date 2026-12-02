# build-and-packaging Specification

## Purpose
Этот домен описывает, как проект собирает NES‑ROM novadrift.nes с помощью toolchain cc65/ca65/ld65 и вспомогательных Python‑скриптов, а затем формирует HTML‑плеер для веб‑размещения и офлайн‑запуска.
Целью является формализация требований к скриптам сборки и упаковки, обеспечивающим воспроизводимое получение ROM и связанных артефактов (novadrift.nes, index.html, play.html) из исходников.
Также домен фиксирует правовую информацию о стороннем ПО (JSNES, cc65), используемом в процессе сборки и исполнения.

## ADDED Requirements

### Requirement: Сборка NES‑ROM через build.sh
Скрипт build.sh SHALL выполнять полный цикл генерации ресурсов, компиляции, ассемблирования и линковки для получения NES‑ROM novadrift.nes с использованием cc65/ca65/ld65 и python3.

#### Scenario: Запуск скрипта сборки в корректной среде
- **WHEN** пользователь запускает build.sh в окружении, где установлены cc65, ca65, ld65 и python3 с необходимыми библиотеками
- **THEN** сборка завершается успешно, создаётся файл build/kross-current.nes и он копируется в novadrift.nes в корне репозитория

#### Scenario: Отслеживание ошибок в процессе сборки
- **WHEN** любая команда внутри build.sh (генерация ресурсов, компиляция, ассемблирование или линковка) завершается с ненулевым кодом возврата
- **THEN** скрипт немедленно прерывает выполнение и не производит неполный novadrift.nes

_Evidence: build.sh_

### Requirement: Подготовка HTML‑плеера NES на основе novadrift.nes
Система сборки SHALL использовать tools/make_player.py для генерации HTML‑плеера, который встраивает novadrift.nes и JSNES в итоговые страницы index.html и play.html.

#### Scenario: Генерация плеера после успешной сборки ROM
- **WHEN** build.sh успешно завершает сборку ROM и запускает python3 tools/make_player.py
- **THEN** на основе файла novadrift.nes создаются HTML‑страницы‑плееры с встроенным JSNES для использования в GitHub Pages и офлайн‑режиме

#### Scenario: Корректное встраивание JSNES в HTML
- **WHEN** tools/make_player.py обрабатывает содержимое файла tools/vendor/jsnes.min.js при генерации плеера
- **THEN** скрипт tools/make_player.py читает tools/vendor/jsnes.min.js, модифицирует строку окончания script‑тега и включает полученный JavaScript в HTML‑шаблон PAGE

_Evidence: build.sh, tools/make_player.py, tools/vendor/jsnes.min.js, THIRD_PARTY_NOTICES.md_

### Requirement: Использование конфигурации линковки src/nes.cfg
Процесс сборки SHALL использовать файл конфигурации src/nes.cfg в вызове ld65 для формирования ROM build/kross-current.nes и сопутствующих отладочных файлов.

#### Scenario: Линковка всех объектных модулей в единый ROM
- **WHEN** команда ld65 в build.sh выполняется с флагом -C src/nes.cfg и перечисленными объектными файлами
- **THEN** ld65 формирует файл build/kross-current.nes и сопутствующие файлы build/novadrift.map, build/novadrift.lbl и build/novadrift.dbg на основе конфигурации src/nes.cfg

#### Scenario: Наличие отладочных артефактов после сборки
- **WHEN** сборка ROM через build.sh завершается успешно без ошибок линковки
- **THEN** в каталоге build появляются novadrift.map, novadrift.lbl и novadrift.dbg, пригодные для дальнейших инструментов анализа и тестирования

_Evidence: build.sh, src/nes.cfg_

### Requirement: Учет внешних инструментов и лицензий при сборке
Документация сборки SHALL явно указывать, что cc65 является внешним инструментом, а браузерный плеер использует JSNES под лицензией Apache License 2.0, как описано в THIRD_PARTY_NOTICES.md.

#### Scenario: Требование наличия cc65 в системе разработчика
- **WHEN** разработчик читает комментарий в начале build.sh и раздел о cc65 в THIRD_PARTY_NOTICES.md
- **THEN** сборка novadrift.nes возможна только при установленном внешнем toolchain cc65, который не поставляется вместе с репозиторием

#### Scenario: Информирование о лицензии JSNES
- **WHEN** возникает необходимость проверить лицензионные условия стороннего JavaScript‑эмулятора, используемого HTML‑плеером
- **THEN** пользователь может найти информацию о проекте JSNES, его лицензии Apache 2.0 и размещении файлов в tools/vendor в документе THIRD_PARTY_NOTICES.md

_Evidence: build.sh, THIRD_PARTY_NOTICES.md_
