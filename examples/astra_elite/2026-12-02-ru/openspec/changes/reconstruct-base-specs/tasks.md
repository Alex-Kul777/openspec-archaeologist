# Tasks

## core-gameplay
- [ ] Уточнить и при необходимости скорректировать текст README.md так, чтобы он точно соответствовал фактической логике core-gameplay, реализованной внутри novadrift.nes. _(evidence: README.md)_
- [ ] Проанализировать содержимое src/crt0.s и задокументировать, как происходит начальная инициализация NES‑программы и передача управления в основной игровой цикл core-gameplay. _(evidence: src/crt0.s)_
- [ ] Изучить src/banks.s и описать схему переключения банков PRG, которая используется для размещения и вызова разных частей игровой логики core-gameplay внутри ROM. _(evidence: src/banks.s)_
- [ ] Провести технический разбор novadrift.nes (например, через дизассемблер или отладчик) и связать увиденные процедуры и данные с описанными в README.md игровыми системами, не выходя за рамки подтверждаемого кода. _(evidence: novadrift.nes)_
- [ ] Добавить в документацию раздел, кратко описывающий структуру core-gameplay (основной цикл, состояние игры, подсистемы), основываясь на реальном анализе ROM и существующих описаниях в README.md. _(evidence: README.md, novadrift.nes)_

## graphics-and-effects
- [ ] Реализовать вызовы fx_reset, fx_starfield, fx_missiles, fx_draw, fx_burst и fx_chr из основного цикла в src/main.c, чтобы спрайтовые эффекты и звёздное поле корректно обновлялись каждый кадр. _(evidence: src/effects.c, src/main.c)_
- [ ] Дополнить реализацию src/effects.c логикой самонаводящихся ракет, используя структуры объектов OB(i), функции obj_center() и макрос SPRITE() для отрисовки, сохранив состояние в секции FXSTATE. _(evidence: src/effects.c)_
- [ ] Интегрировать _fx_starfield_impl с массивами oc_x, oc_y и oc_r из FXSTATE, обеспечив запись центров окружностей и радиусов из мира, чтобы окклюзия звёзд отражала реальные позиции станции и корабля. _(evidence: src/stars.s, src/effects.c)_
- [ ] Настроить рутин _fb_begin, _fb_submit и _fb_reset в src/gfx3d.s для переключения между двумя кадровыми буферами в PRG-RAM и обновления CHR-RAM, чтобы проволочный 3D-движок выводил стабильное изображение без мерцания. _(evidence: src/gfx3d.s)_
- [ ] Дополнить тесты в tools/kross-test-rom.js проверками корректной работы проволочного 3D-движка (например, вращающегося титульного экрана), опираясь на экспортируемые символы _draw_line и _objs из src/gfx3d.s. _(evidence: tools/kross-test-rom.js, src/gfx3d.s)_
- [ ] Оптимизировать алгоритм нормализации радиусов в _fx_starfield_impl, чтобы сократить количество сдвигов для больших окружностей, не вводя 32-битные умножения и сохранив ограничения на частоту вызова раз в кадр. _(evidence: src/stars.s, src/effects.c)_

## audio-system
- [ ] Реализовать в src/music.s полный цикл обработки ноты в music_tick, включая вычисление периода и запись в регистры APU для каналов pulse 2 и triangle на основе значений mus_tempo, mus_duty и данных трека. _(evidence: src/music.s)_
- [ ] Завершить наполнение SONGS в tools/gen_music.py, добавив полное описание партии lead2 и bass2 для третьей боевой темы так, чтобы треки корректно конвертировались в build/music.inc. _(evidence: tools/gen_music.py)_
- [ ] Настроить пайплайн сборки так, чтобы tools/gen_music.py автоматически запускался при сборке проекта и генерировал build/music.inc, который затем подключается в сегмент RODATA драйвера музыки из src/music.s. _(evidence: tools/gen_music.py, src/music.s)_
- [ ] Дополнить интеграционный тест tools/kross-test-rom.js проверками корректного переключения между песнями через _mus_req и реакцией на значение $FF, фиксируя отсутствие зависания или некорректного состояния mus_on. _(evidence: tools/kross-test-rom.js)_
- [ ] Усилить обработку ошибок в функции startAudio из tools/make_player.py, сохраняя русскоязычное сообщение о недоступности звука и добавив логирование для диагностики проблем с AudioContext в различных браузерах. _(evidence: tools/make_player.py)_
- [ ] Расширить kross-test-player.js так, чтобы он эмулировал поток аудио и проверял, что ScriptProcessor правильно создаётся, подключается и выдаёт конечные числовые значения аудиосэмплов в обоих каналах. _(evidence: tools/kross-test-player.js, tools/make_player.py)_

## web-player
- [ ] Доработать шаблон PAGE в tools/make_player.py так, чтобы он явно включал ссылку href="novadrift.nes" download="novadrift.nes" в генерируемые index.html и play.html. _(evidence: tools/make_player.py)_
- [ ] Реализовать выполнение всех <script> блоков из play.html в vm-контексте внутри tools/kross-test-player.js для полного интеграционного теста веб-плеера. _(evidence: tools/kross-test-player.js)_
- [ ] Расширить эмуляцию окружения браузера в tools/kross-test-player.js, добавив поддержку дополнительных DOM-событий и свойств document.hidden, чтобы приближать поведение к реальному браузеру. _(evidence: tools/kross-test-player.js)_
- [ ] Обеспечить корректное вычисление и использование хеша __ROM_ID__ в tools/make_player.py, например для идентификации сохранений в localStorage в клиентском JavaScript-коде. _(evidence: tools/make_player.py)_
- [ ] Согласовать использование jsnes.NES между tools/kross-test-rom.js и веб-плеером, проверив, что параметры эмуляции звука и загрузки ROM совпадают с ожиданиями HTML-обёртки. _(evidence: tools/kross-test-rom.js)_
- [ ] Проверить совместимость версии tools/vendor/jsnes.min.js с генератором веб-плеера и тестами, обновив минифицированный файл при необходимости без нарушения API. _(evidence: tools/vendor/jsnes.min.js)_

## asset-pipeline
- [ ] Реализовать полную логику преобразования словаря FONT в бинарные tiles и запись файлов build/chr.bin и src/gfx.h, убедившись, что build.sh корректно вызывает tools/gen_chr.py на этапе сборки. _(evidence: tools/gen_chr.py, build.sh)_
- [ ] Дописать генерацию всех таблиц в build/tables.inc (adr_hi, adr_lo_t, adr_lo_b, sqlo, sqhi, rp_lo, rp_hi, dp_hi, bitmask, shlN, shhN, shaN, _sintab, MODELS) и связать их с использованием в процедурах ratio, _proj_ratio, project__xneg и _obj_wire_cofactor в src/gfx3d.s. _(evidence: tools/gen_tables.py, src/gfx3d.s)_
- [ ] Расширить описание MODELS дополнительными 3D-моделями и реализовать код экспорта их вершин, рёбер и нормалей в формат байтовых таблиц, совместимый с потребностями wireframe-движка. _(evidence: tools/gen_tables.py)_
- [ ] Настроить последовательность сборки в build.sh так, чтобы после генерации ресурсов и компоновки ROM скрипт tools/make_player.py создавал веб-плеер, способный загружать novadrift.nes и работать как часть asset-пайплайна. _(evidence: build.sh, tools/make_player.py)_
- [ ] Реализовать дополнительные проверки в tools/kross-test-rom.js, которые обращаются к конкретным процедурам ROM через Game.call() и проверяют корректность использования сгенерированных таблиц и CHR-данных в исполняемом коде. _(evidence: tools/kross-test-rom.js)_
- [ ] Доработать тестовый скрипт tools/kross-test-player.js для прогонки различных сценариев ввода (gamepads, таймеры) и подтверждения, что веб-плеер корректно взаимодействует с novadrift.nes и локальным хранилищем в эмулируемом окружении Node.js. _(evidence: tools/kross-test-player.js, play.html, index.html)_

## build-and-packaging
- [ ] Реализовать и поддерживать скрипт build.sh, который создаёт каталог build, вызывает генераторы ресурсов, компилирует C‑файлы с cc65, ассемблирует .s‑файлы с ca65, линкует их с ld65 по конфигурации src/nes.cfg и копирует build/kross-current.nes в novadrift.nes. _(evidence: build.sh)_
- [ ] Реализовать скрипт tools/make_player.py, читающий novadrift.nes и tools/vendor/jsnes.min.js, кодирующий ROM в base64 и формирующий HTML‑шаблон PAGE для index.html и play.html, а также интегрировать его вызов в конце build.sh. _(evidence: tools/make_player.py, build.sh)_
- [ ] Оформить документ THIRD_PARTY_NOTICES.md с описанием использования JSNES, указанием репозитория, авторских прав и лицензии Apache 2.0, а также путей к файлам tools/vendor/jsnes.min.js и tools/vendor/LICENSE. _(evidence: THIRD_PARTY_NOTICES.md, tools/vendor/jsnes.min.js)_
- [ ] Настроить конфигурационный файл линковки src/nes.cfg и убедиться, что команда ld65 в build.sh корректно собирает все объектные модули (build/crt0.o, build/main.o, build/gfx3d.o, build/music.o, build/render.o, build/effects.o, build/banks.o, build/stars.o, nes.lib) в единый ROM build/kross-current.nes с генерацией novadrift.map, novadrift.lbl и novadrift.dbg. _(evidence: build.sh, src/nes.cfg)_
- [ ] Создать и настроить файлы .gitignore и .nojekyll таким образом, чтобы артефакты сборки (например, build/, novadrift.nes, сгенерированные HTML‑файлы) корректно игнорировались или публиковались в GitHub Pages согласно требованиям проекта. _(evidence: .gitignore, .nojekyll)_
