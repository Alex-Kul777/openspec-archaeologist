# Eval — оценка качества реконструкции (ADR-012)

Ground truth = репозиторий с уже существующими `openspec/specs/*` (у нас — `sdd-trainer`).
Прячем `openspec/`, реконструируем из кода, сравниваем.

```bash
# 1) прогнать реконструкцию по sdd-trainer (код без спек) → report.json
openspec-archaeologist /path/to/sdd-trainer --out ./out/sdd-trainer --report report.sdd-trainer.json
# 2) посчитать метрики
python -m openspec_archaeologist.eval.harness \
    --ground-truth /path/to/sdd-trainer --report report.sdd-trainer.json
```

Метрики: `precision` / `recall` / `f1` (эмбеддинг-матчинг требований), `structural`
(наличие SHALL, сценарии), плюс `fidelity`/`coverage` из отчёта Validator'а.
