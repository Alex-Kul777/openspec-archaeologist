# Tasks — add-defense-materials

## 1. Deck (презентация)
- [x] `docs/presentation/deck/presentation.html` — самодостаточный деck (CSS+JS inline, без CDN)
- [x] 16:9, кастомная навигация `go(n)` + клавиатура; автоподгонка масштаба под 1920×1080
- [x] ~16 слайдов: проблема → продукт → архитектура → критерии → демо-лог → результат → наследование → бюджет/итог
- [x] PDF-версия (`presentation.pdf`) — 16 страниц (print-режим, headless)

## 2. Сценарий озвучки
- [x] `docs/presentation/screencast/voiceover.json` — `title` + `script` (RU) на каждый слайд
- [ ] Проверка бюджета ≤10 мин (сумма реплик)

## 3. Скринкаст (сборка)
- [ ] edge-tts озвучка (`ru-RU-DmitryNeural`, +8%) — навык `narrated-slides-video`
- [ ] headless-запись деck (Playwright 1920×1080), сборка MP4 (HQ + lossless)
- [ ] QC (непустые кадры, звук) и загрузка в облако
- [ ] README → раздел «Скринкаст» со ссылкой (в репо файл не коммитим)
