# HOLOREVIEW — System Architecture

## 1. Purpose and Scope

**HOLOREVIEW** is an AI-powered Competitive Programming Problem Design, Difficulty Calibration, and Editorial Auditor. It helps problem setters, contest reviewers, and organisers audit draft problems **before publication** by combining:

1. **Deterministic static analysis** — verifiable checks on constraints, operation counts, integer overflow risks, sample formatting, and technical risks.
2. **Structured AI-assisted review** — specialist LLM review passes for statement clarity, editorial soundness, difficulty calibration, and edge-case discovery.

HOLOREVIEW is designed for **pre-publication quality assurance** only. It does not execute untrusted user code and is not designed to assist cheating in live contests.

## 2. Architectural Style: Modular Monolith

For a three-developer hackathon project with a tight execution window, HOLOREVIEW uses a **modular monolith** architecture rather than microservices:

- **Single deployable backend** (FastAPI + Python 3.11+) containing clearly separated internal packages for API routing, orchestration, AI specialist passes, static analysis, and shared schemas.
- **Single frontend SPA** (React + TypeScript + Vite) communicating with the backend exclusively via the documented REST API (`/api/*`).
- **In-memory audit store** (behind a clean repository interface) for MVP speed, replaceable with SQLite/PostgreSQL later without altering API routes or orchestrator logic.
- **No unnecessary infrastructure**: no Kubernetes, no message brokers, no distributed agent frameworks, no sandboxed code execution in the MVP.

### Why a Modular Monolith?
| Benefit | Rationale |
|---|---|
| Zero network overhead between modules | Arya's orchestrator calls Ankit's `run_static_checks(problem)` directly in-process. |
| Independent parallel development | Strict directory ownership + shared Pydantic/TS contracts eliminate merge conflicts. |
| Trivial local setup | Two commands start the whole stack (`uvicorn` and `npm run dev`). |
| Future extensibility | Each internal module has an explicit interface and can be extracted later if scale demands it. |

## 3. High-Level System Architecture

```mermaid
flowchart TD
    USER["Problem Setter / Reviewer"]
    FE["React Frontend (Aritri)\nDashboard, Form, Results, Export"]
    API["FastAPI Application & Routing (Arya)\nPOST /api/audit | GET /api/audit/{id} | GET /api/health"]
    VAL["Request Validation\nPydantic Schemas (Shared Contract)"]
    ORCH["Audit Orchestrator (Arya)\nCoordinates parallel/sequential analysis"]
    AI["AI Analysis Engine (Arya)\nStatement Auditor, Editorial Reviewer,\nDifficulty Calibrator, Edge-Case Analyst"]
    STATIC["Static Analysis Engine (Ankit)\nrun_static_checks(problem)\nComplexity, Ops, Overflow, Constraints, Samples, Risks"]
    AGG["Result Aggregator & Finding Validator (Arya)\nDeduplication, normalisation, schema enforcement"]
    STORE["Audit Report Store\nIn-Memory (MVP) / Repository Interface"]
    EXP["Report Export (Aritri)\nJSON / Markdown"]

    USER --> FE
    FE -->|"HTTPS JSON (REST API)"| API
    API --> VAL
    VAL --> ORCH
    ORCH --> AI
    ORCH --> STATIC
    AI --> AGG
    STATIC --> AGG
    AGG --> STORE
    STORE --> API
    API -->|"AuditResponse JSON"| FE
    FE --> EXP
```

### Architecture Layers

1. **Presentation Layer (`frontend/`)** — Owner: **Aritri**
   - Captures structured problem inputs, triggers audits, displays progress/results, and exports reports.
   - Communicates exclusively through `frontend/src/services/auditApi.ts`.
   - Supports a mock-mode toggle (`VITE_USE_MOCK_API=true`) so UI work proceeds independently of backend availability.

2. **API & Validation Layer (`backend/app/api/`, `backend/app/schemas/`)** — Owner: **Arya** (schemas shared & versioned)
   - Exposes REST endpoints, enforces request size and schema validation via Pydantic v2, translates internal exceptions into consistent `ErrorResponse` JSON payloads.

3. **Orchestration Layer (`backend/app/services/`)** — Owner: **Arya**
   - `AuditOrchestrator` receives a validated `AuditRequest`, invokes both the AI Analysis Engine and Ankit's Static Analysis Engine (`run_static_checks(problem)`), tolerates partial failures (e.g., LLM outage still returns deterministic findings), aggregates and deduplicates findings, validates the final `AuditResponse`, and persists it to the `AuditStore`.

4. **AI Analysis Engine (`backend/app/ai/`)** — Owner: **Arya**
   - Single `AIReviewCoordinator` driving four specialist review passes over a provider-agnostic `LLMProvider` interface configured via environment variables (`LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`).
   - All AI findings are tagged `source: "ai"` with explicit `confidence` and `verification_status: "ai_suggested"` (never claimed as mathematically verified without independent validation).

5. **Static Analysis Engine (`backend/app/analysis/`)** — Owner: **Ankit**
   - Exposes one stable public entry point: `run_static_checks(problem: ProblemInput) -> StaticAnalysisResult`.
   - Zero dependency on FastAPI or any LLM provider; 100% independently testable via `pytest`.
   - Distinguishes between `verified_deterministic`, `heuristic_warning`, and `requires_manual_verification`.

6. **Shared Core & Utilities (`backend/app/core/`, `backend/app/utils/`)** — Owner: **Arya**
   - Environment-based configuration (`Settings`), structured logging (redacting secrets), exception types, and safe helper utilities.

## 4. Key Architectural Decisions

1. **No Untrusted Code Execution**: Optional `reference_implementation` code is analysed statically (pattern/heuristic inspection) and optionally reviewed by the LLM as untrusted text. It is **never** executed inside the backend process.
2. **Graceful Degradation**: If the AI provider fails, times out, or has no API key configured, the audit still completes with `status: "partial"` and full static analysis findings plus a clear warning in `verification_metadata`.
3. **Contract-First Integration**: `backend/app/schemas/` and `docs/api/API_CONTRACT.md` are frozen first (Phase 1). Frontend TypeScript types (`frontend/src/types/audit.ts`) mirror them 1:1.
4. **Source Attribution**: Every finding explicitly records `source` (`"ai"` vs `"static"`), `confidence` (`0.0–1.0`), and `verification_status` so reviewers always know what is deterministic fact versus AI judgment.
5. **Single Orchestrator, Specialist Passes**: Instead of autonomous multi-agent loops, HOLOREVIEW uses one deterministic orchestrator calling bounded specialist passes with structured Pydantic output validation.

## 5. Failure Modes and Resilience

| Failure Mode | System Behaviour |
|---|---|
| Invalid problem payload | Rejected at API layer with HTTP `422` and structured `ErrorResponse`. |
| LLM API key missing / provider unreachable | Orchestrator catches `AIProviderError`, returns `status: "partial"` with static findings intact. |
| LLM returns malformed JSON | Coordinator retries once with strict schema reminder; if still invalid, records specialist failure in `verification_metadata`. |
| Static analyzer unexpected error | Orchestrator isolates exception, logs error ID, marks static engine failed in `verification_metadata`, and continues with AI results. |
| Unknown `audit_id` on `GET /api/audit/{id}` | Returns HTTP `404` with structured `ErrorResponse`. |
| Large payload / prompt abuse | Enforced body size limit and max string lengths in Pydantic schemas. |
