# Материалы защиты — презентация и скринкаст

По постановке курса (`notes/00_проектное_описание.md`): **скринкаст ≤10 мин** + README
с разделом «Скринкаст». Видеофайл в репозиторий **не коммитим** — только ссылку на облако.

## Состав

| Путь | Что | Статус |
|---|---|---|
| [`deck/presentation.html`](deck/presentation.html) | Презентация, 16 слайдов, самодостаточный HTML (без CDN), навигация `go(n)`/клавиатура | ✅ готов |
| [`deck/presentation.pdf`](deck/presentation.pdf) | PDF-версия деck (16 страниц) | ✅ готов |
| [`screencast/voiceover.json`](screencast/voiceover.json) | По-слайдовый сценарий озвучки (RU) | ✅ готов |
| `screencast/*.mp4` | Итоговый озвученный скринкаст (≤10 мин) | 🚧 собирается → облако |

## Как открыть/проверить деck

![Слайд 1](deck/preview/slide-01.png)
![Слайд 4](deck/preview/slide-04.png)
![Слайд 10 — живой лог](deck/preview/slide-10.png)
![Слайд 16 — итог](deck/preview/slide-16.png)

```bash
# локально в браузере
xdg-open docs/presentation/deck/presentation.html
# навигация: ←/→, Home/End, либо в консоли go(n)
```

## Сборка скринкаста (навык `narrated-slides-video`)

1. `edge-tts` озвучка по слайдам (`ru-RU-DmitryNeural`, `--rate "+8%"`).
2. Headless-запись деck (Playwright, 1920×1080), смена слайда `page.evaluate("go(n)")`.
3. Сборка MP4 (HQ `-crf 23` + lossless `-crf 0`), QC кадров/звука.
4. Загрузка MP4 в облако (Mail.ru) → ссылка в корневой `README.md`, раздел «Скринкаст».

> Длительность озвучки оценивается как ≈ (число слов)/2.3 с при `+8%` — бюджет ≤600 с.
