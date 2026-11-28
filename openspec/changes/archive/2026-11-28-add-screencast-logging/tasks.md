# Tasks — add-screencast-logging

- [x] `trace.py`: `new_run_id`/`set_run_id`/`run_id`, `git_sha` (best-effort)
- [x] `trace.py`: `set_color`/`paint`/`kind_of` (ANSI, только для sink)
- [x] `trace.py`: `set_jsonl`/`close_jsonl`/`_write_jsonl` (JSONL, plain)
- [x] `cli.py`: флаги `--log-file`, `--no-color`; авто-цвет по TTY/`NO_COLOR`
- [x] `cli.py`: `run-id` + `git-sha` в заголовке и в `report.json`
- [x] Тесты `tests/test_log_export.py` (run-id, git-sha, ANSI, JSONL) — зелёные
- [x] `pytest` полностью зелёный
- [x] `openspec validate --all` = valid
- [x] Sync в `openspec/specs/cli-observability` + archive change
