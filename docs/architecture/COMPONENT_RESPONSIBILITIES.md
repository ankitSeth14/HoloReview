# Component Responsibilities

Detailed breakdown of every planned component across all three modules. Canonical enums and field names live in [Handbook Index](../README.md) and [API Contract](../api/API_CONTRACT.md).

---

## A. Frontend Components — ARITRI (`frontend/src/`)

| Component | Purpose & Responsibilities | Input | Output / Behavior | Dependencies |
|---|---|---|---|---|
| **Dashboard (`DashboardPage`)** | Landing overview, quick-start CTA, recent session audits. | Session audit list | Navigates to New Audit or Results. | `Layout`, `useAudit` |
| **Navigation (`Layout`)** | Responsive app shell, top bar, route links. | Current route, children | Consistent mobile/desktop frame. | Router / state |
| **New Audit Page (`NewAuditPage`)** | Hosts submission form + demo preset loader (`flawed_problem.json`). | User actions | Triggers submission via `useAudit`. | `ProblemInputForm`, `AuditProgress`, `ErrorBanner` |
| **Problem Submission Form (`ProblemInputForm`)** | Controlled form for all 11 fields + dynamic sample rows + client-side validation. | Draft state | Emits validated `AuditRequest` on submit. | `types/audit.ts` |
| **Audit Progress UI (`AuditProgress`)** | Shows loading/progress stages during audit execution. | `isLoading` state | Accessible spinner/stage indicator. | None |
| **Results Dashboard (`AuditResultsPage`)** | Full audit report view: verdict, counts, filters, sections, export. | `AuditResponse` | Renders sub-panels + filter state. | Sub-panels below, `ExportReport` |
| **Finding Card (`FindingCard`)** | Displays single finding with severity color, `source` badge (`AI`/`Static`), `verification_status` chip, evidence, explanation, fix. | `Finding` | Expandable/readable card. | `types/audit.ts` |
| **Difficulty Panel (`DifficultyPanel`)** | Rating range, band, prerequisite tags, confidence bar, rationale. | `DifficultyAssessment \| null` | Shows fallback text if `null` (partial audit). | `types/audit.ts` |
| **Edge Cases Panel (`EdgeCasesPanel`)** | Lists recommended boundary/adversarial cases with copy button. | `EdgeCase[]` | Copies test input to clipboard. | `types/audit.ts` |
| **Technical Validation Display (`ComplexityPanel`)** | Expected Big-O, estimated ops vs TL budget, verdict, deterministic check summary. | `ComplexityAssessment`, static status | Visualizes `ok` / `borderline` / `likely_tle`. | `types/audit.ts` |
| **Report Export (`ExportReport`)** | Downloads report as formatted JSON or Markdown. | `AuditResponse` | Browser file download. | `utils/export.ts` |
| **API Client (`services/auditApi.ts`)** | Exclusive HTTP boundary with `VITE_USE_MOCK_API` switch. | `AuditRequest` / `auditId` | `AuditResponse` / `HealthResponse` / throws `ApiError`. | `mockData.ts`, `types/audit.ts` |
| **Error & Loading (`ErrorBanner`, hooks)** | Maps `ApiError` / `ErrorResponse` to friendly UI banners with retry. | Error object / state | Accessible alert UI. | `types/audit.ts` |

---

## B. AI Intelligence & Backend Components — ARYA (`backend/app/`)

| Component | Purpose & Responsibilities | Input | Output | Dependencies |
|---|---|---|---|---|
| **FastAPI App (`main.py`)** | App factory, CORS middleware, router mounting, exception handlers. | Env `Settings` | ASGI app instance. | `api/`, `core/` |
| **API Routes (`api/routes.py`)** | `GET /api/health`, `POST /api/audit`, `GET /api/audit/{audit_id}`. | HTTP JSON | `HealthResponse` / `AuditResponse` / `ErrorResponse`. | `schemas/`, `services/` |
| **Config & Secrets (`core/config.py`)** | Loads env vars (`LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`, CORS, limits). | `.env` / OS env | Immutable `Settings` object. | `pydantic-settings` |
| **Error Handling & Logging (`core/`)** | Typed exceptions and secret-redacting structured logs with `request_id`. | Exceptions | Safe `ErrorResponse` payload. | stdlib |
| **Audit Orchestrator (`services/orchestrator.py`)** | Runs static + AI engines, isolates exceptions, determines `completed`/`partial`/`failed`. | `AuditRequest` | `AuditResponse` saved in `AuditStore`. | `ai/`, `analysis/`, `aggregator`, `store` |
| **LLM Provider Abstraction (`ai/providers/`)** | `LLMProvider` ABC + adapters (`mock`, `gemini`, `openai`) with timeouts & schema validation. | Prompts + Pydantic model | Validated model instance `T`. | `core/config.py` |
| **Statement Auditor (`ai/specialists/`)** | Flags ambiguity, undefined terms, hidden assumptions, I/O wording gaps. | Statement, I/O, constraints | Specialist `Finding[]` (`ai_suggested`). | `LLMProvider` |
| **Editorial Reviewer (`ai/specialists/`)** | Checks proof gaps, skipped edge cases, complexity claims (skipped if editorial missing). | Statement, editorial, complexity | Specialist `Finding[]` (`ai_suggested`). | `LLMProvider` |
| **Difficulty Calibrator (`ai/specialists/`)** | Estimates rating band, prerequisite tags, confidence, rationale. | Full problem context | `DifficultyAssessment`. | `LLMProvider` |
| **Edge-Case Analyst (`ai/specialists/`)** | Proposes adversarial/boundary inputs and expected failure modes. | Statement, constraints, samples | `EdgeCase[]`. | `LLMProvider` |
| **AI Review Coordinator (`ai/coordinator.py`)** | Runs all 4 specialists with prompt-injection delimiters, tracks per-specialist status. | `ProblemInput` | `AIAnalysisResult`. | Specialists, `LLMProvider` |
| **Result Aggregator & Normaliser (`services/aggregator.py`)** | Normalises IDs/fields, deduplicates overlapping findings (preferring deterministic static proof), sorts by severity, builds summary & recommendations. | `StaticAnalysisResult`, `AIAnalysisResult` | Validated `AuditResponse`. | `schemas/` |

---

## C. Static Analysis & Validation Components — ANKIT (`backend/app/analysis/`)

| Component | Purpose & Responsibilities | Deterministic vs Heuristic | Input → Output |
|---|---|---|---|
| **Public Runner (`runner.py`)** | Exposes `run_static_checks(problem)`. Calls all checkers safely, isolates exceptions. | Coordinator | `ProblemInput` → `StaticAnalysisResult` |
| **Constraint Validator** | Parses bounds, flags inverted ranges (`min > max`), missing bounds, suspicious `N=0`/`N=1` limits. | **Deterministic** (syntax/math) + **Manual** (semantic phrasing) | `constraints`, `statement` → `Finding[]` |
| **Sample Input Validator** | Checks empty inputs, token/line mismatches, basic bound violations inside samples. | **Deterministic** | `samples`, `constraints` → `Finding[]` |
| **Sample Output Review Boundary** | Checks presence/emptiness/formatting only; **does not** execute reference code to verify algorithmic correctness. | **Deterministic** (format only) | `samples`, `output_format` → `Finding[]` |
| **Complexity Analyzer** | Parses Big-O time/space strings, flags invalid syntax or obvious algorithm-complexity mismatches. | **Deterministic** (parse) + **Heuristic** (mismatch) | `expected_*_complexity`, `intended_algorithm` → parsed terms + `Finding[]` |
| **Operation Count Estimator** | Evaluates worst-case ops from parsed bounds against ~`10^8` ops/s budget (`time_limit_seconds`). | **Heuristic** | parsed bounds, Big-O, TL → `ComplexityAssessment` + `Finding[]` |
| **Integer Overflow Detector** | Checks products/sums/powers exceeding signed 32-bit (`2^31-1`) or 64-bit (`2^63-1`), flags risky `int` usage in reference text (no execution). | **Deterministic** (arithmetic bound) + **Manual** (code pattern) | `constraints`, `reference_implementation` → `Finding[]` |
| **Technical Risk Detector** | Flags fast I/O needs, recursion depth / stack limits, floating-point precision, modulo pitfalls. | **Heuristic** / **Manual** | `constraints`, `statement`, `reference_implementation` → `Finding[]` |
| **Static Result Aggregator** | Combines checker outputs, sets `verification_status` accurately, tags `source="static"`. | Deterministic | Checker outputs → `StaticAnalysisResult` |
| **Unit Test Suite (`tests/analysis/`)** | Standalone `pytest` tests verifying valid and flawed problem fixtures offline. | Test suite | Fixtures → Pass/Fail |
