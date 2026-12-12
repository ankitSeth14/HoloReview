# Testing & Quality Assurance Strategy

All tests described here are **planned**—no product functionality is implemented or verified yet.

## 1. Test Matrix

| Test Layer | Owner | Tooling | What Is Verified |
|---|---|---|---|
| **Static Analysis Unit Tests** | Ankit | `pytest backend/tests/analysis` | Constraint parsing, inverted bounds, `N=1` flaw, sample checks, Big-O op estimates, 32/64-bit overflow, risk warnings, offline contract check. |
| **AI Response Schema Tests** | Arya | `pytest backend/tests/ai` | `MockLLMProvider`, structured Pydantic validation, malformed-JSON single retry, empty-editorial skip, `verification_status="ai_suggested"`. |
| **API Contract Tests** | Arya | `pytest backend/tests/api` (`httpx` / `TestClient`) | `GET /api/health`, `POST /api/audit` valid (`200`), invalid (`422`), `GET /api/audit/{id}` (`200`/`404`), `ErrorResponse` shape. |
| **Frontend Component / Build Tests** | Aritri | `npm run build` (TS check) + optional Vitest | Form validation, mock-mode flow, `FindingCard` badges, `partial` status banner, JSON/Markdown export generation. |
| **Integration Tests** | Arya + Ankit | `pytest` | `AuditOrchestrator` combining real `run_static_checks()` + `MockLLMProvider`, deduplication preference for static proof, fault isolation. |
| **End-to-End Tests** | All 3 | Browser + live backend | Submit `examples/flawed_problem.json` from UI → inspect results → re-fetch by `audit_id` → export report. |
| **Demo Scenario Validation** | All 3 | Manual checklist | Verify live mode AND offline/mock fallback behave cleanly on venue network failure. |

## 2. Passing Criteria Per Module
- **Static Analysis (Ankit):** Passes `pytest backend/tests/analysis` with zero network/API keys; catches `N=1`, `O(N^2)` TLE risk, and 32-bit overflow on `examples/flawed_problem.json`; zero false-positive crashes on a clean valid problem.
- **AI & Backend (Arya):** Passes `pytest backend/tests/api backend/tests/ai`; gracefully degrades to `status: "partial"` when LLM fails; never exposes keys or stack traces.
- **Frontend (Aritri):** `npm run build` exits 0; works in both mock and live modes; renders `critical`/`high`/`medium`/`low`/`info` severities and `static`/`ai` badges clearly; exports valid JSON and Markdown.
