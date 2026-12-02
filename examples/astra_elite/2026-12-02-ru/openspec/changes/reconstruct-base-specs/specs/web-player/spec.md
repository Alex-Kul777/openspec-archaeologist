# web-player Specification

## Purpose
Назначение подсистемы web-player — предоставить HTML/JS-обёртку вокруг NES ROM, позволяя запускать игру в браузере с использованием эмулятора JSNES.
Эта подсистема генерирует страницы index.html и play.html и обеспечивает их равенство, а также подготовку окружения для интеграционных тестов с jsnes.
Она не изменяет сам ROM, а только организует его запуск и взаимодействие с пользователем в веб-среде.

## ADDED Requirements

### Requirement: Идентичность страниц index.html и play.html
Подсистема web-player SHALL генерировать полностью идентичные HTML-страницы index.html и play.html для онлайн- и офлайн-плеера.

#### Scenario: Запуск теста kross-test-player
- **WHEN** скрипт tools/kross-test-player.js прочитывает файлы play.html и index.html из корня проекта
- **THEN** проверка assert.equal обнаруживает совпадение содержимого index.html и play.html без различий

_Evidence: tools/make_player.py, tools/kross-test-player.js_

### Requirement: Наличие ссылки для скачивания ROM novadrift.nes
HTML-плеер SHALL содержать ссылку на файл novadrift.nes с атрибутом download="novadrift.nes" для возможности скачивания ROM пользователем.

#### Scenario: Проверка HTML на наличие ссылки
- **WHEN** tools/kross-test-player.js анализирует строку html, считанную из play.html
- **THEN** утверждение assert.match на регулярное выражение /href="novadrift\.nes" download="novadrift\.nes"/ проходит без ошибок

_Evidence: tools/kross-test-player.js_

### Requirement: Создание минимального DOM для узла screen
Тестовая оболочка браузера SHALL обеспечивать наличие узла screen с методом getContext, позволяющим перехватывать вызовы putImageData для подсчёта отрисованных кадров.

#### Scenario: Инициализация узла screen в тестовой среде
- **WHEN** скрипт tools/kross-test-player.js создаёт псевдо-DOM и обращается к узлу с id 'screen'
- **THEN** вызов node('screen').getContext() возвращает объект с методами createImageData и putImageData, где putImageData увеличивает счётчик draws для контроля числа кадров

_Evidence: tools/kross-test-player.js_

### Requirement: Минимальная эмуляция окружения браузера
Среда tools/kross-test-player.js SHALL предоставлять минимальный набор объектов браузера (document, navigator.getGamepads, performance.now, localStorage, AudioContext), достаточный для запуска HTML-плеера в детерминированном режиме.

#### Scenario: Работа с localStorage в тесте
- **WHEN** загруженный в vm код HTML-страницы обращается к объекту localStorage в env
- **THEN** вызовы localStorage.setItem и localStorage.getItem, сделанные скриптами из play.html, записывают и читают данные из Map data без ошибок

#### Scenario: Обращение к геймпадам
- **WHEN** игровой код внутри плеера запрашивает список доступных gamepad-устройств через navigator.getGamepads
- **THEN** вызов navigator.getGamepads() возвращает массив pads, определённый в тестовой среде, что позволяет детерминированно задавать состояние контроллеров

_Evidence: tools/kross-test-player.js_

### Requirement: Встраивание JSNES и ROM в шаблон страницы
Генератор tools/make_player.py SHALL подставлять содержимое jsnes и ROM в шаблон PAGE и сохранять результат в файлы index.html и play.html с корректно вычисленным идентификатором __ROM_ID__.

#### Scenario: Генерация HTML-плеера
- **WHEN** скрипт tools/make_player.py вызывается для сборки веб-плеера и записывает результирующие страницы в корень проекта
- **THEN** функция генерации заменяет плейсхолдеры __JSNES__, __ROM__ и __ROM_ID__ в PAGE на минифицированный jsnes-код, строковое представление ROM и хеш идентификатора, после чего записывает итоговый HTML в index.html и play.html

_Evidence: tools/make_player.py_
