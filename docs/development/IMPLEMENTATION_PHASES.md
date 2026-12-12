# HOLOREVIEW — Implementation Phases & 2-Hour Hackathon Schedule

## Phase Overview

| Phase | Name | Time Box | Primary Goal |
|---|---|---|---|
| **Phase 0** | Architecture & Repo Foundation | Done (this task) | Docs, repo skeleton, ownership boundaries. |
| **Phase 1** | Shared Contracts & Scaffolding | 0:00 – 0:15 | Confirm `schemas/`, `API_CONTRACT.md`, `types/audit.ts`, env setup. |
| **Phase 2** | Independent Module Development | 0:15 – 1:05 | Parallel build of Static Analysis, AI Backend, and Frontend (mock mode). |
| **Phase 3** | Backend & Frontend Integration | 1:05 – 1:25 | Wire `run_static_checks` into orchestrator; switch frontend off mock mode. |
| **Phase 4** | Full Audit Pipeline | 1:25 – 1:40 | Run `examples/flawed_problem.json` end-to-end; refine prompts & UI polish. |
| **Phase 5** | Testing, Validation & Hardening | 1:40 – 1:52 | Verify partial-failure fallback, error states, tests, and edge cases. |
| **Phase 6** | Demo Prep & Final Delivery | 1:52 – 2:00 | Clean README, rehearse live demo & export flow. |

---

## Detailed Phase Breakdown

### Phase 1 — Shared Contracts & Module Scaffolding (0:00 – 0:15)
- **Arya:** Create Python venv, install `backend/requirements.txt`, confirm `POST /api/audit` stub returns mock `AuditResponse`.
- **Ankit:** Verify `pytest backend/tests/analysis` runs cleanly against `run_static_checks(problem)` stub.
- **Aritri:** Initialize Vite + React + TS in `frontend/`, copy `src/types/audit.ts`, verify `npm run dev`.
- **Completion Criteria:** All 3 developers run their local environment without blockers.

### Phase 2 — Independent Module Development (0:15 – 1:05)
- **Arya (`feat/ai-backend`):**
  - Implement `LLMProvider` (configurable Gemini/OpenAI/mock via `.env`).
  - Implement 4 specialist passes + `AIReviewCoordinator`.
  - Implement `AuditOrchestrator`, `ResultAggregator`, `AuditStore`, and FastAPI routes.
- **Ankit (`feat/static-analysis`):**
  - Implement `constraint_validator`, `sample_validator`, `complexity_analyzer`, `operation_estimator`, `overflow_detector`, `risk_detector`, and static `aggregator`.
  - Write unit tests covering `examples/flawed_problem.json` and valid baseline problems.
- **Aritri (`feat/frontend-dashboard`):**
  - Build `DashboardPage`, `NewAuditPage` (`ProblemInputForm`), `AuditProgress`, `AuditResultsPage`, `FindingCard`, `DifficultyPanel`, `EdgeCasesPanel`, `ComplexityPanel`, `ExportReport`.
  - Test against `services/mockData.ts` (`VITE_USE_MOCK_API=true`).
- **Risks:** Schema drift — mitigate by checking `API_CONTRACT.md` before changing any field name.

### Phase 3 — Backend & Frontend Integration (1:05 – 1:25)
- **Ankit:** Merge `feat/static-analysis` into `main` first.
- **Arya:** Pull `main`, wire real `run_static_checks` into `AuditOrchestrator`, confirm live `POST /api/audit` with `examples/flawed_problem.json`.
- **Aritri:** Set `VITE_USE_MOCK_API=false`, confirm CORS and live API calls against `http://localhost:8000`.
- **Completion Criteria:** Submitting a problem in the browser returns a real combined static + AI report.

### Phase 4 — Full Audit Pipeline (1:25 – 1:40)
- Tune AI prompts and deduplication logic in `ResultAggregator`.
- Polish finding severity badges, `source` (`AI` vs `Static`), and `verification_status` chips.
- Verify JSON and Markdown report export.

### Phase 5 — Testing, Validation & Hardening (1:40 – 1:52)
- Test LLM outage fallback (`status: "partial"` still shows static findings).
- Test invalid input (`422`), unknown `audit_id` (`404`), and empty editorial case.
- Run `pytest` across backend and `npm run build` for frontend.

### Phase 6 — Demo Prep & Final Delivery (1:52 – 2:00)
- Prepare `examples/flawed_problem.json` quick-load demo button.
- Verify clean clone setup instructions in `README.md`.
- Record/rehearse 2–3 minute pitch demonstrating deterministic proof + AI review + export.
