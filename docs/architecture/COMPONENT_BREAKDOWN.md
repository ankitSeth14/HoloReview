# HOLOREVIEW — Component Breakdown & Ownership

This document defines every module, its single owner, responsibilities, public interfaces, and dependencies. Ownership boundaries are **strict** so all three developers can work in parallel without merge conflicts.

## 1. Ownership Summary

| Module | Owner | Primary Directories | Branch |
|---|---|---|---|
| **Module A — AI Intelligence, Backend & Integration** | **Arya** | `backend/app/api/`, `backend/app/core/`, `backend/app/ai/`, `backend/app/services/`, `backend/app/utils/`, `backend/app/main.py`, `backend/tests/api/`, `backend/tests/ai/` | `feat/ai-backend` |
| **Module B — Static Analysis & Technical Validation** | **Ankit** | `backend/app/analysis/`, `backend/tests/analysis/` | `feat/static-analysis` |
| **Module C — Frontend & User Experience** | **Aritri** | `frontend/` | `feat/frontend-dashboard` |
| **Shared Contracts (Protected)** | **All (PR review required)** | `backend/app/schemas/`, `docs/api/API_CONTRACT.md`, `examples/` | Change via PR to `main` |

---

## 2. Module A — Backend, AI Intelligence & Integration (Arya)

| Component | Path | Responsibility | Depends On |
|---|---|---|---|
| FastAPI App Entry | `backend/app/main.py` | App factory, CORS, middleware, router mounting, health check wiring. | `api/`, `core/` |
| Config & Settings | `backend/app/core/config.py` | Load env vars (`LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`, CORS origins, limits). | stdlib / `pydantic-settings` |
| Errors & Logging | `backend/app/core/errors.py`, `backend/app/core/logging.py` | Typed exceptions (`AIProviderError`, `AuditNotFoundError`), secret-redacting logger. | stdlib |
| API Router | `backend/app/api/routes.py` | `POST /api/audit`, `GET /api/audit/{audit_id}`, `GET /api/health`. | `schemas/`, `services/` |
| Audit Orchestrator | `backend/app/services/orchestrator.py` | Runs AI engine + `run_static_checks(problem)`, handles partial failures, invokes aggregator. | `ai/`, `analysis/`, `schemas/`, `services/aggregator.py`, `services/store.py` |
| Result Aggregator | `backend/app/services/aggregator.py` | Normalises findings, deduplicates overlapping issues, computes summary & recommendations, validates final `AuditResponse`. | `schemas/` |
| Audit Store | `backend/app/services/store.py` | In-memory dictionary store behind `AuditStore` interface (`save`, `get`). | `schemas/` |
| LLM Provider Abstraction | `backend/app/ai/providers/` | `LLMProvider` ABC + configurable concrete adapters (e.g., Gemini, OpenAI, Mock). | `core/config.py` |
| Statement Auditor | `backend/app/ai/specialists/statement_auditor.py` | Checks ambiguity, missing definitions, I/O mismatches, hidden assumptions. | `ai/providers/`, `schemas/` |
| Editorial Reviewer | `backend/app/ai/specialists/editorial_reviewer.py` | Reviews proof sketch, correctness gaps, missing complexity justification (when editorial provided). | `ai/providers/`, `schemas/` |
| Difficulty Calibrator | `backend/app/ai/specialists/difficulty_calibrator.py` | Estimates CP rating band (e.g., Codeforces-style), prerequisite tags, confidence. | `ai/providers/`, `schemas/` |
| Edge-Case Analyst | `backend/app/ai/specialists/edge_case_analyst.py` | Proposes boundary/adversarial test cases with rationale and expected failure mode. | `ai/providers/`, `schemas/` |
| AI Review Coordinator | `backend/app/ai/coordinator.py` | Invokes all 4 specialists, enforces prompt-injection boundaries, validates structured output, tracks incomplete passes. | `ai/specialists/`, `ai/providers/`, `schemas/` |
| Shared Utilities | `backend/app/utils/` | Text truncation, safe hashing, timing helpers. | stdlib |

### Stable Interfaces (Module A)
- `LLMProvider.generate_structured(system_prompt: str, user_prompt: str, response_model: type[T]) -> T`
- `AIReviewCoordinator.run(problem: ProblemInput) -> AIAnalysisResult`
- `AuditOrchestrator.run_audit(request: AuditRequest) -> AuditResponse`

---

## 3. Module B — Static Analysis & Technical Validation (Ankit)

| Component | Path | Responsibility | Depends On |
|---|---|---|---|
| Public Entry Point | `backend/app/analysis/runner.py` | Exposes **`run_static_checks(problem: ProblemInput) -> StaticAnalysisResult`**. Isolates individual checker errors. | All checkers below, `schemas/` |
| Complexity Analyzer | `backend/app/analysis/complexity_analyzer.py` | Parses expected time/space complexity (Big-O), identifies dominant terms and mismatched algorithm patterns. | `schemas/` |
| Operation Count Estimator | `backend/app/analysis/operation_estimator.py` | Parses constraint upper bounds (e.g., `N <= 2e5`), estimates rough operations against standard 1–2s TL budgets (~10^8 ops/s). | `schemas/`, `constraint_validator.py` |
| Integer Overflow Detector | `backend/app/analysis/overflow_detector.py` | Flags products/sums/powers exceeding signed 32-bit (`2^31 - 1`) or 64-bit (`2^63 - 1`) limits, plus risky reference code patterns (no execution). | `schemas/` |
| Constraint Validator | `backend/app/analysis/constraint_validator.py` | Validates constraint syntax, inverted bounds, missing bounds, negative/zero edge cases, and consistency with samples. | `schemas/` |
| Sample Format Validator | `backend/app/analysis/sample_validator.py` | Validates sample input/output presence, emptiness, line/token counts, trailing whitespace anomalies, and basic value bounds. | `schemas/` |
| Technical Risk Detector | `backend/app/analysis/risk_detector.py` | Flags I/O volume bottlenecks (fast I/O needed), recursion depth / stack overflow risks, floating-point precision risks, modulo mistakes. | `schemas/` |
| Result Aggregator | `backend/app/analysis/aggregator.py` | Combines checker outputs into `StaticAnalysisResult` with `verified_deterministic`, `heuristic_warning`, and `requires_manual_verification` statuses. | `schemas/` |
| Automated Test Suite | `backend/tests/analysis/` | Unit & regression tests runnable with `pytest backend/tests/analysis` **with zero AI keys or FastAPI server**. | `analysis/`, `schemas/`, `examples/` |

### Verification Status Classification (Module B)
1. **`verified_deterministic`**: Directly proven by arithmetic or exact parsing (e.g., sample is empty, constraint `min > max`, `N * M > 2^31 - 1`).
2. **`heuristic_warning`**: Rule-based engineering risk estimate (e.g., `O(N^2)` at `N = 10^5` likely TLE, large input suggests fast I/O).
3. **`requires_manual_verification`**: Pattern detected but depends on problem semantics (e.g., ambiguous constraint wording, possible floating-point comparison issue).

### Stable Interface (Module B)
- `run_static_checks(problem: ProblemInput) -> StaticAnalysisResult`
  - Input: `ProblemInput` Pydantic model from `backend/app/schemas/problem.py`.
  - Output: `StaticAnalysisResult` Pydantic model from `backend/app/schemas/analysis.py`.
  - Rule: **Must never import from `app.ai`, `app.api`, or `app.services`.**

---

## 4. Module C — Frontend & User Experience (Aritri)

| Component | Path | Responsibility | Depends On |
|---|---|---|---|
| Dashboard Page | `frontend/src/pages/DashboardPage.tsx` | Overview of HOLOREVIEW, recent audits (local session state), quick-start button. | `components/`, `hooks/` |
| New Audit Page | `frontend/src/pages/NewAuditPage.tsx` | Hosts the structured `ProblemInputForm`, example problem loader, and submission flow. | `components/`, `services/` |
| Audit Results Page | `frontend/src/pages/AuditResultsPage.tsx` | Renders summary, difficulty, complexity assessment, findings, edge cases, metadata, export controls. | `components/`, `hooks/` |
| Problem Input Form | `frontend/src/components/ProblemInputForm.tsx` | Controlled form covering all 11 problem fields + client-side validation + dynamic sample rows. | `types/` |
| Audit Progress UI | `frontend/src/components/AuditProgress.tsx` | Loading/progress stages during audit execution. | — |
| Finding Card | `frontend/src/components/FindingCard.tsx` | Severity-coded card displaying title, category, source badge (`AI` vs `Static`), verification badge, evidence, explanation, recommendation, confidence. | `types/` |
| Difficulty Assessment | `frontend/src/components/DifficultyPanel.tsx` | Estimated rating band, rationale, tags, confidence indicator. | `types/` |
| Edge Cases Panel | `frontend/src/components/EdgeCasesPanel.tsx` | Recommended boundary/adversarial test cases with copy button. | `types/` |
| Technical Validation Report | `frontend/src/components/ComplexityPanel.tsx` | Operation count estimate, time/space complexity assessment, deterministic check summary. | `types/` |
| Export Controls | `frontend/src/components/ExportReport.tsx` | Client-side export to JSON and Markdown. | `utils/export.ts`, `types/` |
| Layout & Error States | `frontend/src/components/Layout.tsx`, `ErrorBanner.tsx` | Responsive shell, navigation, error & empty states. | — |
| API Service Layer | `frontend/src/services/auditApi.ts` | Single HTTP client calling `POST /api/audit`, `GET /api/audit/{id}`, `GET /api/health`. Supports mock mode. | `types/`, `services/mockData.ts` |
| Mock Data | `frontend/src/services/mockData.ts` | Realistic `AuditResponse` fixtures matching `API_CONTRACT.md` for independent UI development. | `types/` |
| Custom Hooks | `frontend/src/hooks/useAudit.ts` | Manages submission, loading, error, and result state. | `services/`, `types/` |
| Shared TS Types | `frontend/src/types/audit.ts` | 1:1 TypeScript mirror of `backend/app/schemas/`. | None |
| Utilities | `frontend/src/utils/export.ts` | Markdown/JSON formatter and download helper. | `types/` |

### Rule (Module C)
- UI components must **never** call `fetch()` directly; all network calls go through `frontend/src/services/auditApi.ts`.

---

## 5. Dependency Direction Rules

```
frontend/  --(HTTP JSON)-->  backend/app/api/
backend/app/api/  -------->  backend/app/services/
backend/app/services/  --->  backend/app/ai/
backend/app/services/  --->  backend/app/analysis/
backend/app/ai/  --------->  backend/app/schemas/, backend/app/core/
backend/app/analysis/  --->  backend/app/schemas/   (NO dependency on ai/ or api/ or services/)
```

Circular dependencies between `ai/`, `analysis/`, `services/`, and `api/` are strictly forbidden.
