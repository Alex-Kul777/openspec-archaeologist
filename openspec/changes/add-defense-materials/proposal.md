# Add defense materials (deck + screencast script)

## Why

По постановке курса (см. `notes/00_проектное_описание.md`) нужен **скринкаст ≤10 мин**
(демонстрация работы системы в разных сценариях) + README с обязательным разделом
«Скринкаст». Видеофайл в репозиторий грузить нельзя — только ссылка на облако.
Нужны: презентационный деck и по-слайдовый сценарий озвучки.

## What Changes

- **Deck** — `docs/presentation/deck/presentation.html` (самодостаточный HTML, кастомная
  навигация, 16:9, автоплей по `go(n)`), + PDF-версия.
- **Сценарий озвучки** — `docs/presentation/screencast/voiceover.json` (по слайду:
  `title` + `script` на русском).
- **Скринкаст** — озвученный MP4 (RU, edge-tts) собирается навыком `narrated-slides-video`;
  финальный файл загружается в **облако**, ссылка — в README (в репо не коммитим).
- README: заполнить раздел «Скринкаст» ссылкой.

## Impact

- Каталог: `docs/presentation/{deck,screencast}/`.
- Спецификация: новый домен `defense-materials`.
- README.md — раздел «Скринкаст».

## Out of scope

- Хостинг на GitHub Pages; автоматизация записи в CI.
