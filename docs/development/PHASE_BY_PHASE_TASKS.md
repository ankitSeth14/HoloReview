# Phase-by-Phase Tasks

See [Implementation Roadmap](IMPLEMENTATION_ROADMAP.md) for the timeline and dependency graph.

---

### Phase 0 — Architecture Agreement
- **Objective:** Align all 3 developers before coding starts.
- **Arya:** Review API contract, AI specialist boundaries, and env config plan.
- **Ankit:** Confirm `run_static_checks(problem)` I/O and deterministic vs heuristic classification.
- **Aritri:** Confirm UI pages, `types/audit.ts`, and mock-mode contract.
- **Dependencies:** This handbook.
- **Deliverables / Exit:** Verbal/PR sign-off on all `[PROPOSED]` contracts.
- **Blockers / Handoff:** Do not start Phase 2 until field names in `Finding` and `AuditResponse` are frozen.

---

### Phase 1 — Repository and Shared Contract Setup
- **Objective:** Prepare local environments, branches, and frozen shared contracts.
- **Arya:** Create `feat/ai-backend`, verify backend venv & `uvicorn` launch with `LLM_PROVIDER=mock`.
- **Ankit:** Create `feat/static-analysis`, verify `pytest backend/tests/analysis` executes cleanly.
- **Aritri:** Create `feat/frontend-dashboard`, initialize Vite/React/TS in `frontend/`, verify `npm run dev` in mock mode.
- **Dependencies:** Phase 0 approval.
- **Deliverables / Exit:** All 3 run locally with zero blockers and pushed feature branches.

---

### Phase 2 — Independent Parallel Development
- **Objective:** Complete core module functionality independently.
- **Arya (`feat/ai-backend`):**
  - Implement `MockLLMProvider` + 1 live provider adapter (`gemini` or `openai`).
  - Implement Statement Auditor, Editorial Reviewer, Difficulty Calibrator, Edge-Case Analyst, and `AIReviewCoordinator`.
  - Implement `ResultAggregator`, `AuditStore`, `AuditOrchestrator`, error handlers, and FastAPI routes.
- **Ankit (`feat/static-analysis`):**
  - Implement `constraint_validator`, `sample_validator`, `complexity_analyzer`, `operation_estimator`, `overflow_detector`, `risk_detector`, and static `aggregator`.
  - Wire `run_static_checks(problem)` with per-checker exception isolation.
  - Write unit tests for valid and flawed problems (`examples/flawed_problem.json`).
- **Aritri (`feat/frontend-dashboard`):**
  - Build `Layout`, `DashboardPage`, `NewAuditPage` (`ProblemInputForm` + demo preset loader), `AuditProgress`, `AuditResultsPage`, `FindingCard`, `DifficultyPanel`, `EdgeCasesPanel`, `ComplexityPanel`, `ExportReport`, and `ErrorBanner`.
  - Verify full flow against `mockData.ts`.
- **Dependencies:** Phase 1 frozen contracts.
- **Potential Blockers:** Schema drift or missing LLM API key (mitigate with `LLM_PROVIDER=mock`).
- **Handoff Requirements:** Each module passes its own standalone checks before Phase 3 PR.

---

### Phase 3 — Module Integration
- **Objective:** Merge all modules cleanly into `main`.
- **Ankit:** Open PR `feat/static-analysis` → `main` first.
- **Arya:** Pull `main`, wire real `run_static_checks` into `AuditOrchestrator`, verify live `POST /api/audit`, open PR `feat/ai-backend` → `main`.
- **Aritri:** Switch `VITE_USE_MOCK_API=false`, point to `http://localhost:8000`, verify CORS & live rendering, open PR `feat/frontend-dashboard` → `main`.
- **Dependencies:** Phase 2 PRs ready.
- **Exit Criteria:** Submitting a problem in the UI hits FastAPI, runs both engines, and displays real results.

---

### Phase 4 — Complete Audit Pipeline
- **Objective:** Refine end-to-end report quality.
- **Arya:** Tune AI prompts and deduplication between static and AI findings.
- **Ankit:** Calibrate warning thresholds and eliminate obvious false positives.
- **Aritri:** Ensure `status: "partial"` warning banner, source badges (`Static`/`AI`), verification chips, and JSON/Markdown export look crisp.
- **Dependencies:** Phase 3 complete.
- **Exit Criteria:** `examples/flawed_problem.json` produces an accurate, non-duplicated report with clear recommendations.

---

### Phase 5 — Testing and Hardening
- **Objective:** Verify resilience and edge cases.
- **Arya:** Test missing/bad LLM key (`status: "partial"`), malformed AI output retry, `422`, and `404`.
- **Ankit:** Test empty editorial, missing reference code, huge numbers, and valid baseline problems.
- **Aritri:** Test loading, error banner, empty results, mobile layout, and downloaded exports.
- **Dependencies:** Phase 4 complete.
- **Exit Criteria:** Zero crashes on failure scenarios; `pytest` and `npm run build` pass.

---

### Phase 6 — Product Polish and Hackathon Demonstration
- **Objective:** Demo-ready product and pitch.
- **All 3:** Final README check, confirm clean demo script (`Load Flawed Example` → `Run Audit` → inspect Deterministic vs AI findings → `Export Markdown/JSON`), rehearse 2–3 minute presentation.
- **Exit Criteria:** Smooth live demo with mock fallback ready in case venue Wi-Fi drops.
