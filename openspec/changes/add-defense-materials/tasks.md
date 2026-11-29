# Tasks — add-defense-materials

## 1. Deck (презентация)
- [x] `docs/presentation/deck/presentation.html` — самодостаточный деck (CSS+JS inline, без CDN)
- [x] 16:9, кастомная навигация `go(n)` + клавиатура; автоподгонка масштаба под 1920×1080
- [x] ~16 слайдов: проблема → продукт → архитектура → критерии → демо-лог → результат → наследование → бюджет/итог
- [x] PDF-версия (`presentation.pdf`) — 16 страниц (print-режим, headless)

## 2. Сценарий озвучки
- [x] `docs/presentation/screencast/voiceover.json` — `title` + `script` (RU) на каждый слайд
- [x] Углублены реплики 5–8 (MCP клиент+сервер, память ST/DB, native tool-calling, A2A) — ~430 c ≤ 600
- [x] Проверка бюджета ≤10 мин (сумма реплик) — 989 слов ≈ 430 c

## 3. Скринкаст (сборка)
- [x] **Живая запись экрана** реального запуска (терминал, ~3.6 мин) — `notebooks/record_live_terminal.py` + `live_terminal.html` (Playwright) — рекомендация преподавателя №2
- [x] Сборка MP4: intro-карта + живой прогон + outro-карта + RU-озвучка (edge-tts) — `notebooks/assemble_screencast.py`, `out/live/screencast.mp4` (~4.3 мин)
- [ ] edge-tts озвучка (`ru-RU-DmitryNeural`, +8%) — навык `narrated-slides-video`
- [ ] headless-запись деck (Playwright 1920×1080), сборка MP4 (HQ + lossless)
- [ ] QC (непустые кадры, звук) и загрузка в облако
- [ ] README → раздел «Скринкаст» со ссылкой (в репо файл не коммитим)
