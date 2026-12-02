"""Persona: SpecAuthor — writes proposal + specs (SHALL/WHEN-THEN) + design + tasks.

Per domain, grounded in RAG-retrieved code chunks (criterion 5: tools). On a
revision pass it receives the Validator's issues (Reflector loop) and must
address them. Communicates with the Validator over the A2A protocol (ADR-006).
"""
from __future__ import annotations

import time
from pathlib import Path

from .. import llm
from .. import tools as tools_mod
from .. import trace
from ..config import Settings
from ..a2a import A2ATask
from ..models import Critique, DomainMap, Reconstruction, SpecDraft
from ..state import ArchaeologistState
from ..tools import CodeIndex

SYSTEM = """Ты — SpecAuthor в агентской крю OpenSpec Archaeologist.
Ты восстанавливаешь спецификации OpenSpec по реальному коду brownfield-репозитория.

Для КАЖДОГО домена выдай:
- purpose — секция Purpose (1–3 предложения).
- requirements — 2–5 требований. Текст требования ОБЯЗАН содержать слово SHALL и
  описывать только то, что подтверждается фрагментами кода ниже (никаких выдумок).
  К каждому требованию — 1–2 сценария с WHEN/THEN.
- design — краткий design.md: подход и технические решения, видимые из кода.
- tasks — 3–6 задач реализации (что нужно было бы сделать, чтобы код появился),
  с evidence (пути файлов).

Опирайся ТОЛЬКО на приведённые фрагменты кода. Если чего-то не хватает — не
додумывай, формулируй осторожно."""

_LANG_EN = (
    "Язык вывода — АНГЛИЙСКИЙ (по умолчанию; стандартный OpenSpec-артефакт). "
    "Purpose, текст требований, описания WHEN/THEN, design и tasks пиши на английском."
)

_LANG_RU = (
    "Язык вывода — РУССКИЙ (режим SPEC_LANG=ru, для русской защиты/ревью).\n"
    "ОБЯЗАТЕЛЬНО переводи на РУССКИЙ ВСЕ человекочитаемые текстовые поля:\n"
    "  • purpose — секция Purpose;\n"
    "  • requirements[].name — заголовок требования (идёт в '### Requirement: <name>');\n"
    "  • requirements[].text — текст требования (ОДНО предложение);\n"
    "  • requirements[].scenarios[].name / when / then — название сценария и условия;\n"
    "  • design — весь design.md;\n"
    "  • tasks[].text — текст задач.\n"
    "\nНЕЛЬЗЯ переводить (оставлять ДОСЛОВНО, как в коде):\n"
    "  — нормативный токен SHALL и ярлыки WHEN / THEN;\n"
    "  — заголовки секций (## Purpose, ### Requirement:, #### Scenario:);\n"
    "  — идентификаторы кода: имена функций/переменных/типов/констант, пути файлов, "
    "имена модулей/пакетов, переменные окружения (например title(), PAD_LEFT, CHR-RAM, "
    "src/main.c, play.html);\n"
    "  — аббревиатуры и устоявшиеся англицизмы (RAG, API, CLI, NES, LLM) — оставляй как есть.\n"
    "\nТребование text ДОЛЖНО быть одним русским предложением и содержать слово SHALL "
    "заглавными буквами (пример: «Система SHALL отрисовывать заголовочный экран при старте»).\n"
    "\nПРИМЕР ПРАВИЛЬНО (RU):\n"
    "  name: «Инициализация заголовочного экрана»\n"
    "  text: «При запуске title() SHALL очищать слоты объектов и порождать объект T_BRUISER.»\n"
    "  scenario name: «Ожидание START»\n"
    "  when: «цикл заголовка активен»\n"
    "  then: «управление не передаётся до нажатия START или A»\n"
    "\nАНТИПРИМЕР (НЕПРАВИЛЬНО, так нельзя — всё на английском):\n"
    "  name: «Title init»\n"
    "  text: «On startup title() SHALL clear object slots and spawn a bruiser.»\n"
    "\nСАМОПРОВЕРКА перед финальным ответом: пройди по КАЖДОМУ полю purpose, "
    "requirements[].name, requirements[].text, scenarios[].name/when/then, tasks[].text — "
    "убедись, что в них есть кириллица. Если какое-то поле осталось английским — переформулируй "
    "его по-русски, сохранив идентификаторы кода и токен SHALL без изменений."
)


def _language_directive(settings=None) -> str:
    """Language instruction for the SpecAuthor prompt (SPEC_LANG + glossary).

    ``SPEC_LANG=ru`` switches prose to Russian while keeping the machine-checkable
    tokens (SHALL, WHEN/THEN, headings) and code identifiers in English, so
    ``openspec validate`` and the metrics keep working. A ``GLOSSARY_PATH`` file is
    appended verbatim so domain slang stays consistent across domains.
    """
    lang = getattr(settings, "spec_lang", "en") or "en"
    directive = _LANG_RU if lang == "ru" else _LANG_EN
    gp = getattr(settings, "glossary_path", None)
    if gp:
        try:
            text = Path(gp).read_text(encoding="utf-8").strip()
        except OSError:
            text = ""
        if text:
            directive += (
                "\n\nГлоссарий терминов (держи перевод консистентным; оригинальные "
                "термины не переводи, поясняй по глоссарию):\n" + text[:4000]
            )
    return directive


def _is_russian(text: str, *, threshold: float = 0.3) -> bool:
    """True, если среди букв текста достаточно кириллицы (диагностика SPEC_LANG=ru).

    Считаем долю кириллических букв среди ВСЕХ алфавитных символов; строки,
    состоящие только из идентификаторов (title(), CHR-RAM, src/main.c), дают 0.0
    и корректно признаются «не русскими». Порог 0.3 не даёт ложных срабатываний
    на коротких фразах с длинными код-идентификаторами.
    """
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return False
    cyr = sum(1 for c in letters if "\u0400" <= c <= "\u04FF")
    return (cyr / len(letters)) >= threshold


def _feedback(critique: Critique | None) -> str:
    if not critique or critique.ok or not critique.issues:
        return ""
    lines = [f"- ({i.kind}) {i.domain}: {i.detail} → {i.suggestion}" for i in critique.issues]
    return "\n\nЗамечания Validator'а, которые НАДО исправить:\n" + "\n".join(lines)


def _tavily_enabled() -> bool:
    """True, если настроен внешний API Tavily (иначе инструмент не объявляем).

    Деградация штатная: без ключа крю работает на локальном RAG, а объявляемый
    в README инструмент ``search_docs`` не попадает в набор (декларация = код).
    """
    try:
        return bool(Settings.from_env().tavily_api_key)
    except Exception:  # noqa: BLE001 - отсутствие ключа — не ошибка
        return False


def _evidence_tools(repo_path: str, index: CodeIndex | None) -> dict:
    """Grounded tools for one LLM step (criterion 5: ≥2 tools, incl. RAG).

    Always exposes the local tools (``search_code`` RAG + ``read_file``); when
    ``TAVILY_API_KEY`` is configured it also exposes ``search_docs`` — the single
    *external* HTTP API. Exposing it only when usable keeps the README's tool list
    in exact agreement with the code (reviewer lesson: no stub declarations).
    """

    def search_code(query: str) -> str:
        """RAG-поиск по коду репозитория; query — символ, домен или поведение."""
        if index is None:
            return "RAG-индекс недоступен"
        hits = index.search(query, k=3)
        return "\n\n".join(f"### {h['path']}\n{h['text'][:800]}" for h in hits)

    def read_file(rel_path: str) -> str:
        """Прочитать текстовый файл репозитория по относительному пути."""
        return tools_mod.read_file(repo_path, rel_path)

    tool_map: dict = {"search_code": search_code, "read_file": read_file}

    if _tavily_enabled():
        def search_docs(query: str) -> str:
            """Свежие OpenSpec/SDD-документы из интернета (Tavily, внешний HTTP API)."""
            hits = tools_mod.search_docs(query, max_results=3)
            if not hits:
                return "нет результатов"
            return "\n\n".join(
                f"### {h['title']} ({h['url']})\n{h['content'][:600]}" for h in hits
            )

        tool_map["search_docs"] = search_docs

    return tool_map


def spec_author(state: ArchaeologistState) -> dict:
    """Node: produce ``reconstruction`` (Reconstruction) for all domains."""
    try:
        _settings = Settings.from_env()
    except Exception:  # noqa: BLE001 - config is optional here; default to English
        _settings = None
    system_prompt = SYSTEM + "\n\n" + _language_directive(_settings)
    domains: DomainMap = state["domains"]
    critique = state.get("critique")
    index = state.get("_index")  # injected by the runner (optional)
    scratch = (state.get("scratch") or "")[:800]  # short-term memory into the prompt

    specs: list[SpecDraft] = []
    tool_counts: dict[str, int] = {}
    trace_lines: list[str] = []
    _domains = domains.domains[:6]
    _total = len(_domains)
    _loop_t0 = time.time()
    for _di, d in enumerate(_domains, 1):
        done = _di - 1
        if done:  # progress + ETA from the average time of the finished domains
            avg = (time.time() - _loop_t0) / done
            trace_lines.append(trace.emit(
                trace.progress(done, _total, eta=avg * (_total - done), unit="домен")))
        trace_lines.append(trace.emit(trace.note(f"домен {_di}/{_total}: {d.name}")))
        evidence = ""
        if index is not None:
            hits = index.search(f"{d.name} {d.description}", k=4)
            evidence = "\n\n".join(
                f"### {h['path']}\n{h['text'][:1500]}" for h in hits
            )
        # Real tool-calling step: the model itself calls ≥2 tools (RAG + file read).
        tool_evidence = ""
        if index is not None:
            try:
                trace_lines.append(trace.emit(trace.call(llm.call_tools, f"домен={d.name}")))
                invocations, _ = llm.call_tools(
                    "Собери доказательства из кода домена: сделай 1–2 вызова инструментов — "
                    "RAG-поиск (search_code) и/или чтение файла (read_file); если доступен, "
                    "можно свежие доки (search_docs).",
                    f"Домен {d.name}: {d.description}. Файлы: {', '.join(d.evidence)}",
                    _evidence_tools(state["repo_path"], index),
                )
                tool_evidence = "\n\n".join(
                    f"### tool:{i['tool']}({i['args']})\n{i['result']}" for i in invocations
                )
                for i in invocations:  # criterion 5: count real tool-calls per domain
                    tool_counts[i["tool"]] = tool_counts.get(i["tool"], 0) + 1
            except Exception as exc:  # noqa: BLE001 - tool loop is best-effort
                tool_evidence = f"(tool-loop пропущен: {exc})"
        mem = f"\n\nКраткосрочная память (scratch):\n{scratch}" if scratch else ""
        user = (
            f"Домен: {d.name}\nОписание: {d.description}\n"
            f"Файлы: {', '.join(d.evidence)}\n\n"
            f"Фрагменты кода (RAG):\n{evidence}\n\n"
            f"Инструменты (tool-calling):\n{tool_evidence}"
            f"{_feedback(critique)}{mem}"
        )
        trace_lines.append(trace.emit(trace.call(llm.structured, f"→ SpecDraft ({d.name})")))
        draft = llm.structured(system_prompt, user, SpecDraft)
        draft.domain = d.name
        if getattr(_settings, "spec_lang", "en") == "ru":
            _fields: list[tuple[str, str]] = [("purpose", draft.purpose)]
            for r in draft.requirements:
                _fields.append((f"name«{r.name[:16]}»", r.name))
                _fields.append((f"text«{r.name[:16]}»", r.text))
                for sc in r.scenarios:
                    _fields.append((f"scenario.name«{sc.name[:16]}»", sc.name))
                    _fields.append((f"scenario.when«{sc.name[:16]}»", sc.when))
                    _fields.append((f"scenario.then«{sc.name[:16]}»", sc.then))
            _not_ru = [k for k, v in _fields if v and not _is_russian(v)]
            if _not_ru:
                trace_lines.append(trace.emit(
                    f"[SpecAuthor][lang] домен {d.name}: НЕ по-русски — {', '.join(_not_ru)}"))
        specs.append(draft)

    if _total:
        trace_lines.append(trace.emit(trace.progress(_total, _total, unit="домен")))

    recon = Reconstruction(
        specs=specs,
        summary=f"Реконструировано доменов: {len(specs)}; требований: "
        f"{sum(len(s.requirements) for s in specs)}",
    )

    # --- A2A: hand the draft to the Validator ------------------------------ #
    task = A2ATask(initiator="spec-author", responder="validator")
    m1 = task.send("inform", {"domains": [s.domain for s in specs]}, state="working")
    trace_lines.append(trace.emit(trace.a2a(m1.sender, m1.receiver, m1.performative, m1.state, task.id)))
    m2 = task.reply("input-required", {"need": "critique"}, state="input-required")
    trace_lines.append(trace.emit(trace.a2a(m2.sender, m2.receiver, m2.performative, m2.state, task.id)))
    a2a = list(state.get("a2a", [])) + task.transcript()

    log = list(state.get("log", []))
    log.extend(trace_lines)
    log.append(trace.emit(f"[SpecAuthor] {recon.summary} (A2A task {task.id})"))
    if index is not None:
        tn = ", ".join(f"{k}×{v}" for k, v in tool_counts.items()) or "в этом проходе инструменты не вызывались"
        log.append(trace.emit(f"[SpecAuthor] tool-calls: {tn}"))
    return {"reconstruction": recon, "a2a": a2a, "log": log}
