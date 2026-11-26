# llm-and-prompting Specification

## Purpose
Provide a small abstraction over a GigaChat/OpenAI-like client to (a) build and send chat messages with an optional system prompt and in-memory history, (b) host prompt builders used by training flows, and (c) expose a token-usage accounting interface to attribute tokens to logical sources.

## ADDED Requirements

### Requirement: Include system prompt in outgoing messages
When a system_prompt is configured, LLMManager.chat() SHALL include a system-role message with that content as the first element of the messages list sent to the client.

#### Scenario: System prompt present
- **WHEN** LLMManager is constructed with a non-empty system_prompt and chat() is called
- **THEN** the first message in the outgoing completion request SHALL be a system-role message whose content equals the configured system_prompt

#### Scenario: No system prompt
- **WHEN** LLMManager is constructed without a system_prompt and chat() is called
- **THEN** no system-role message SHALL be prepended to the outgoing messages

_Evidence: src/sdd_trainer/core/llm_manager.py:LLMManager.chat (builds messages list with system_prompt and history), tests/unit/test_llm_manager.py (asserts last['messages'] starts with system message)_

### Requirement: Persist conversation turns in-memory
LLMManager SHALL append the user message and the assistant reply to its in-memory history after performing a chat completion.

#### Scenario: Append after successful chat
- **WHEN** chat() successfully returns a reply string
- **THEN** the manager.history SHALL contain the user message followed by the assistant reply after chat() returns

#### Scenario: Multiple turns
- **WHEN** chat() is called more than once
- **THEN** repeated chat() calls SHALL accumulate alternating user and assistant entries in history

_Evidence: src/sdd_trainer/core/llm_manager.py:LLMManager.chat (appends user and assistant to self.history), tests/unit/test_llm_manager.py (asserts manager.history grows with user and assistant turns)_

### Requirement: Lazy creation of OpenAI client using config
LLMManager SHALL lazily instantiate the underlying OpenAI client using values from GigaChatConfig when no client is injected at construction.

#### Scenario: Client lazy initialization
- **WHEN** LLMManager was constructed with client=None and manager.client is accessed
- **THEN** accessing manager.client SHALL instantiate an OpenAI client with parameters from the provided GigaChatConfig (api_key, base_url, timeout, max_retries) if no client was injected

#### Scenario: Injected client preserved
- **WHEN** LLMManager was constructed with a non-None client argument
- **THEN** if a client object was injected at construction it SHALL be returned by manager.client without creating a new OpenAI instance

_Evidence: src/sdd_trainer/core/llm_manager.py:LLMManager.client property (creates OpenAI(api_key, base_url, timeout, max_retries) when _client is None), src/sdd_trainer/__main__.py (constructs LLMManager(config=config, system_prompt=SYSTEM_PROMPT))_

### Requirement: Expose prompt-building constants and messages
The prompts module SHALL expose constants and builders that produce OpenAI-style message dicts for use by LLMManager.llm_call.

#### Scenario: Constants available
- **WHEN** the prompts module is imported by other parts of the application
- **THEN** the module SHALL expose ASSESSMENT_DOMAIN, CALIBRATION_QUESTION and ASSESSMENT_SYSTEM_PROMPT for use by callers

#### Scenario: Builders produce message dicts
- **WHEN** the prompt builders are invoked by training nodes or the console flow
- **THEN** prompt builders (as documented) SHALL return OpenAI-style message dicts suitable for consumption by LLMManager.llm_call

_Evidence: src/sdd_trainer/core/prompts.py (defines ASSESSMENT_DOMAIN, CALIBRATION_QUESTION, ASSESSMENT_SYSTEM_PROMPT and documents that builders return OpenAI-style message dicts consumed by LLMManager.llm_call)_

### Requirement: TokenCounter API surface
TokenCounter SHALL provide the public API methods add_usage(source, prompt_tokens, completion_tokens), total_tokens(), and report() for recording and querying token consumption.

#### Scenario: Instantiation and API presence
- **WHEN** TokenCounter is imported and used by other modules
- **THEN** callers SHALL be able to instantiate TokenCounter and call add_usage, total_tokens and report methods

#### Scenario: Recording usage (interface)
- **WHEN** code records token usage via TokenCounter.add_usage
- **THEN** add_usage SHALL accept (source, prompt_tokens, completion_tokens) parameters as declared

_Evidence: src/sdd_trainer/token_counter.py (TokenCounter class with methods add_usage, total_tokens, report present in source)_
