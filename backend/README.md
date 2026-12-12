# HOLOREVIEW Backend — AI Intelligence & Orchestration (Arya)

This backend implements Arya's assigned module on branch `feat/ai-backend`, strictly following `docs/api/API_CONTRACT.md` and the protected Pydantic schemas in `backend/app/schemas/`.

## Implemented Architecture

- **Core (`backend/app/core/`)**
  - `config.py`: Pydantic-settings environment configuration (`LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`, `LLM_BASE_URL`, `LLM_TIMEOUT_SECONDS`, `LLM_MAX_RESPONSE_BYTES`, `LLM_MAX_RETRIES`, `LLM_TEMPERATURE`, `ALLOWED_ORIGINS`, `MAX_REQUEST_SIZE_BYTES`).
  - `exceptions.py`: Typed exception hierarchy mapped to canonical `ErrorResponse` JSON envelopes (`400`, `404`, `413`, `422`, `500`, `502`).
  - `logging.py`: Structured logging with `request_id` context and automatic secret redaction.
- **LLM Provider Layer (`backend/app/ai/providers/`)**
  - `base.py`: Provider-independent `LLMProvider` ABC with timeout enforcement, response size cap, strict Pydantic validation, and retry-once on malformed JSON.
  - `json_utils.py`: Safe JSON extraction and schema validation.
  - `mock.py`: Deterministic `MockLLMProvider` for offline development and automated tests.
  - `gemini.py`: Live Google Gemini REST adapter using `httpx` and `x-goog-api-key` header auth.
  - `openai.py`: Live OpenAI / OpenAI-compatible Chat Completions adapter using `httpx` and Bearer auth.
  - `factory.py`: `create_llm_provider()` factory resolving configured providers and failing fast when keys are missing.
- **Specialist Reviewers (`backend/app/ai/specialists/`)**
  - `statement_auditor.py`: Clarity, ambiguity, undefined variables, missing assumptions, inconsistent notation, contradictions.
  - `editorial_reviewer.py`: Editorial completeness, proof/reasoning gaps, complexity justification (skipped cleanly when `editorial` is empty).
  - `difficulty_calibrator.py`: Approximate difficulty band, non-official rating range, prerequisite tags, justified rationale.
  - `edge_case_analyst.py`: Relevant boundary, extreme, duplicate, zero, and negative test cases with failure rationale.
  - All specialist prompts wrap sanitized untrusted problem text inside `<problem_data>...</problem_data>` delimiters via `app/ai/prompts.py`.
  - Backend enforces `source="ai"` and `verification_status="ai_suggested"` on every AI finding.
- **Coordinator (`backend/app/ai/coordinator.py`)**
  - Runs applicable specialists concurrently via `asyncio.gather`, isolates individual failures, deduplicates overlapping AI findings/edge cases, and reports `completed` / `partial` / `failed` / `skipped`.
- **Services (`backend/app/services/`)**
  - `store.py`: Thread-safe bounded in-memory `AuditStore`.
  - `aggregator.py`: Merges static + AI findings (preserving deterministic static proof on duplicates), sorts by severity, builds `AuditSummary` and prioritised `recommendations`.
  - `orchestrator.py`: Fault-isolated adapter around Ankit's `run_static_checks(problem)` and Arya's `AIReviewCoordinator.run(problem)`.
- **API (`backend/app/api/routes.py`, `backend/app/main.py`)**
  - `GET /api/health`
  - `POST /api/audit`
  - `GET /api/audit/{audit_id}` (returns `404 ErrorResponse` when missing)
  - Middleware adds `X-Request-ID` and enforces `MAX_REQUEST_SIZE_BYTES` (`413`).

## Local Setup & Execution

```bash
cd backend
cp .env.example .env
# Edit .env to set LLM_PROVIDER=mock (offline) or gemini/openai with LLM_API_KEY
uvicorn app.main:app --reload --port 8000
```

## Running Automated Tests

```bash
cd backend
python3 -m pytest -v
```

> **Note:** Automated tests use deterministic mock/stub providers and do not call external paid LLM APIs.
> Live provider adapters (`gemini`, `openai`) require valid credentials in `.env` and have not been exercised against live APIs in this environment.
