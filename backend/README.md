# HOLOREVIEW — Integrated CP Problem Design, Difficulty Calibration and Editorial Auditor

## Problem Statement

Build an advanced quality-assurance and evaluation platform for competitive programming problem setters, reviewers, and organisers.

The proposed system analyses a problem throughout its pre-publication review process, examining its statement, intended algorithm, constraints, sample cases, reference solution, editorial, and test-generation information.

Unlike basic grammar or formatting checkers, the platform evaluates the technical consistency and overall quality of a problem. It identifies ambiguity, missing definitions, inconsistent notation, incomplete explanations, insufficient edge-case coverage, and discrepancies between the intended solution and the supplied constraints.

Additionally, it estimates the problem's expected difficulty by analysing the algorithms and concepts involved, reasoning complexity, implementation requirements, and structural similarities with known problem types.

The system connects these independent checks into a unified review process, identifying conflicts between the proposed difficulty, intended solution, constraints, examples, and editorial. Its ultimate objective is to help problem setters publish technically sound, appropriately calibrated, and thoroughly reviewed competitive programming problems.

### Expected Capabilities
- **Difficulty estimation:** Estimate a difficulty range by evaluating required concepts, algorithmic reasoning, and implementation complexity.
- **Difficulty justification:** Explain the factors contributing to the estimated difficulty rather than producing an unsupported rating.
- **Statement consistency analysis:** Detect ambiguous wording, undefined variables, missing conditions, and inconsistent notation.
- **Sample validation:** Check whether sample inputs, outputs, and explanations agree with the problem statement and intended solution.
- **Constraint and complexity verification:** Evaluate whether the stated constraints support the intended algorithmic complexity.
- **Editorial verification:** Identify missing proof steps, unjustified assumptions, and incomplete or inconsistent complexity analysis.
- **Edge-case identification:** Flag missing boundary conditions and cases that may expose weaknesses in the intended approach.
- **Test coverage auditing:** Examine supplied test-generation information and identify insufficient or weak test coverage.
- **Unintended solution-path detection:** Identify possible alternative interpretations or unintended approaches arising from weaknesses in the problem design.
- **Unified review reporting:** Generate an actionable report containing identified issues, their severity, supporting evidence, and recommended corrections.

---

## Team & Module Ownership

| Team Member | Ownership | What Was Built |
| --- | --- | --- |
| **Arya** | AI Intelligence & Backend Orchestration | FastAPI application, shared Pydantic schemas, LLM provider layer (Mock, Gemini, OpenAI), concurrent AI specialist reviewers, finding aggregator, and unified audit API. |
| **Ankit** | Deterministic Static Analysis & Tests | Isolated rule engine (`run_static_checks`) for constraint parsing, operation-count/complexity feasibility, 32-bit integer overflow risk, sample validation, and unit tests. |
| **Aritri** | Frontend & User Experience | Responsive React + TypeScript + Vite + Tailwind CSS SPA (Dashboard, structured New Audit form with seeded flawed example, unified Results report with static/AI attribution, and JSON/Markdown/Print export), deployed on Vercel. |

---

## Backend Architecture (`backend/`)

This backend implements the AI intelligence and orchestration layer, strictly following `docs/api/API_CONTRACT.md` and the protected Pydantic schemas in `backend/app/schemas/`.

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

---

## Local Setup & Execution

### Backend
```bash
cd backend
cp .env.example .env
# Edit .env to set LLM_PROVIDER=mock (offline) or gemini/openai with LLM_API_KEY
uvicorn app.main:app --reload --port 8000