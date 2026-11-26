# Tasks

## http-trainer
- [x] Add a top-level script app.py that delegates process startup to sdd_trainer.app.main() and runs the server when executed as a script. _(evidence: app.py)_
- [x] Implement the FastAPI application that mounts the MCP Streamable HTTP sub-app at /mcp, documents the mounting mechanics and wires the REST endpoints semantics to mirror MCP session tools. _(evidence: src/sdd_trainer/app.py)_
- [x] Implement main() to perform configuration checks (GigaChatConfig.is_configured()), initialize MemoryManager and LLMManager, and prepare uvicorn for serving. _(evidence: src/sdd_trainer/app.py)_
- [x] Add unit tests that exercise the FastAPI app via Starlette TestClient to verify the MCP mount lifecycle and payload parity with session tools. _(evidence: tests/unit/test_http_app.py)_
- [x] Add package metadata and versioning for the sdd_trainer package. _(evidence: src/sdd_trainer/__init__.py)_

## mcp-trainer
- [x] Implement the FastMCP-based server wrapper (create_server) that integrates the trainer core and expose SERVER_NAME and create_server from the package. _(evidence: src/sdd_trainer/mcp/server.py, src/sdd_trainer/mcp/__init__.py)_
- [x] Add the stdio CLI entrypoint (python -m sdd_trainer.mcp) to construct GigaChatConfig, MemoryManager and LLMManager, create the server and run it on the 'stdio' transport, ensuring memory is closed on exit. _(evidence: src/sdd_trainer/mcp/__main__.py)_
- [x] Mount the FastMCP.streamable_http_app() at /mcp on the FastAPI application and add a unit test that verifies the mount exists and that the Streamable HTTP initialize handshake is exercised during the TestClient lifespan. _(evidence: src/sdd_trainer/app.py, tests/unit/test_http_app.py)_
- [ ] Add tests (or extend existing tests) that assert the stdio server does not emit diagnostics to stdout: run the stdio server in a captured environment and assert stdout remains reserved for the protocol while diagnostics appear on stderr or via logging. _(evidence: src/sdd_trainer/mcp/server.py, src/sdd_trainer/mcp/__main__.py, tests/unit/test_mcp_server.py)_
- [ ] Ensure resume-gate semantics are imported and used: wire find_pending_question, has_pending_session and student_thread_id into the session-tool handlers so that session continuation and thread id composition follow the console implementation (add tests that exercise pending-session detection and thread id usage). _(evidence: src/sdd_trainer/mcp/server.py, src/sdd_trainer/__main__.py)_

## llm-and-prompting
- [ ] Implement TokenCounter internals: maintain per-source counters, compute total_tokens(), and return a per-source report in report(). _(evidence: src/sdd_trainer/token_counter.py)_
- [ ] Implement LLMManager._complete to perform the request with the primary model and retry once with config.fallback_model on OpenAIError, ensuring OpenAIError is propagated if both attempts fail (docstring references this retry behavior). _(evidence: src/sdd_trainer/core/llm_manager.py)_
- [ ] Implement LLMManager.llm_call to support structured tool-calling: convert a Pydantic schema into a JSON-schema tool, force a tool_choice in the request, and validate tool-call arguments back into the schema, raising StructuredOutputError on mismatch (as described in the module docstring). _(evidence: src/sdd_trainer/core/llm_manager.py, src/sdd_trainer/core/prompts.py)_
- [ ] Add unit tests that assert lazy client creation uses GigaChatConfig fields (api_key, base_url, timeout, max_retries) when client isn't injected and that an injected client is used unchanged (exercise the client property). _(evidence: src/sdd_trainer/core/llm_manager.py, tests/unit/test_llm_manager.py)_
- [ ] Extract or add prompt-builder functions (if missing) to produce message dicts used by training nodes and add unit tests verifying the produced messages contain expected system and user text (use existing constants in prompts.py). _(evidence: src/sdd_trainer/core/prompts.py, tests/unit/test_prompts.py)_

## lessons-and-quiz
- [ ] Implement lesson skeleton loader that reads prompts/lessons/<domain>.md and validates ADR-009 required '## <section>' headers; raise ValueError listing missing sections when the contract is violated (seen in load_lesson_skeleton and missing_skeleton_sections). _(evidence: src/sdd_trainer/lessons/__init__.py, prompts/lessons/openspec-basics.md)_
- [ ] Provide quiz_path(domain, data_dir=None) helper returning data_dir/quizzes/<domain>.json and defaulting data_dir to trainer_config.data_dir (tests assert parent.parent == trainer_config.data_dir). _(evidence: src/sdd_trainer/lessons/__init__.py, tests/unit/test_lessons.py)_
- [ ] Author the quiz JSON data/quizzes/openspec-basics.json such that load_quiz('openspec-basics') yields a Quiz with domain 'openspec-basics', at least 3 questions, and per-question weights matching [1.0,1.0,1.0,1.5,1.0] as asserted by tests. _(evidence: data/quizzes/openspec-basics.json, src/sdd_trainer/models.py, tests/unit/test_lessons.py)_
- [ ] Implement deterministic scoring functions: tokenize(text) using the regex [a-zа-яё0-9]+ (lowercased), answer_f1(answer,reference) with the described edge-case handling and Counter-based multiset overlap, and a score_quiz function that aggregates weighted per-question F1s and compares against Quiz.pass_threshold to produce a QuizResult (domain, score, passed, feedback). _(evidence: src/sdd_trainer/core/quiz.py, tests/unit/test_quiz.py)_
- [ ] Define Pydantic models Quiz, QuizQuestion, QuizResult and LessonPlan where Quiz.pass_threshold is constrained to 0.0..1.0 (default 0.6), QuizQuestion.weight > 0, and Quiz.questions has min_length=1 to ensure authored quizzes validate on load. _(evidence: src/sdd_trainer/models.py, src/sdd_trainer/core/quiz.py, tests/unit/test_quiz.py)_

## memory-and-student-history
- [ ] Implement TrainingStateStore.load() and save() to read/write the JSON file at trainer_config.training_state_path and to raise ValueError on invalid JSON (behaviour referenced in the load() docstring and relied on by tests). _(evidence: src/sdd_trainer/core/memory.py, tests/unit/test_memory.py)_
- [ ] Implement TrainingStateStore.record_quiz_result(domain, score, passed) exactly as exercised by tests: set latest score, increment/reset streak, increment completed_lessons only on pass, persist the updated state and return the domain entry. _(evidence: src/sdd_trainer/core/memory.py, tests/unit/test_memory.py)_
- [ ] Implement MemoryManager.get_checkpointer() to lazily create/open a LangGraph SqliteSaver at the configured checkpoint_path and to return the same saver instance until close() is called; ensure the sqlite file is created on first access. _(evidence: src/sdd_trainer/core/memory.py, tests/unit/test_memory.py)_
- [ ] Implement MemoryManager.close() as an idempotent close operation that disposes the underlying SqliteSaver so subsequent get_checkpointer() returns a new instance; ensure close() can be called multiple times without error. _(evidence: src/sdd_trainer/core/memory.py, tests/unit/test_memory.py)_
- [ ] Define and maintain Pydantic models DomainProgress, UserProfile and Assessment to describe persisted domain progress and structured assessment outputs; keep model fields aligned with stored JSON keys (score, streak, completed_lessons, domain). _(evidence: src/sdd_trainer/models.py)_

## console-trainer
- [x] Add program entry point with argparse flags (--assess, --session, --student, --repo-path) and a main() dispatcher. _(evidence: src/sdd_trainer/__main__.py)_
- [x] Implement interactive REPL loop that reads input(), forwards it to LLMManager.chat, prints replies, handles exit commands and EOF/KeyboardInterrupt. _(evidence: src/sdd_trainer/__main__.py)_
- [x] Implement structured assessment/demo flow that prints Assessment fields and serializes the model to JSON using assessment.model_dump_json. _(evidence: src/sdd_trainer/__main__.py)_
- [x] Introduce console transport package with documentation string describing LangGraph terminal runner (lesson -> quiz -> socratic) and persistence intent (checkpointer + training-state). _(evidence: src/sdd_trainer/console/__init__.py)_
- [x] Wire core components in the entry point: import LLMManager, build_graph, MemoryManager and prompt builders so the console acts as a thin glue layer to these subsystems. _(evidence: src/sdd_trainer/__main__.py)_
