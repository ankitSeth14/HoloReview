# Definition of Done (DoD)

HOLOREVIEW is considered complete for the hackathon MVP only when **all** items below are checked.

## 1. Per-Module Done Criteria

### Module A — Arya (AI & Backend)
- [ ] `GET /api/health`, `POST /api/audit`, and `GET /api/audit/{audit_id}` match `API_CONTRACT.md`.
- [ ] Configurable `LLMProvider` loads credentials strictly from environment variables (no hardcoded keys).
- [ ] All 4 specialist passes run under `AIReviewCoordinator` with prompt-injection delimiters.
- [ ] `ResultAggregator` deduplicates overlapping findings and keeps deterministic static findings primary.
- [ ] Failure of AI provider returns `status: "partial"` with static findings intact (never disguised as `"completed"`).
- [ ] `pytest backend/tests/api backend/tests/ai` passes.

### Module B — Ankit (Static Analysis)
- [ ] `run_static_checks(problem)` returns a valid `StaticAnalysisResult` matching shared schemas.
- [ ] Zero imports from `app.ai`, `app.api`, or `app.services`; zero untrusted code execution.
- [ ] Every finding uses accurate `verification_status` (`verified_deterministic`, `heuristic_warning`, or `requires_manual_verification`).
- [ ] Detects the seeded issues in `examples/flawed_problem.json`.
- [ ] `pytest backend/tests/analysis` passes offline.

### Module C — Aritri (Frontend & UX)
- [ ] All 11 problem input fields (with dynamic samples and client validation) work cleanly.
- [ ] All API calls go through `frontend/src/services/auditApi.ts`.
- [ ] Results view displays summary, severity-coded `FindingCard`s, `source` & `verification_status` badges, difficulty, complexity, edge cases, and `partial` warnings.
- [ ] JSON and Markdown report export downloads valid files.
- [ ] `npm run build` passes with zero errors; responsive on desktop and mobile.

## 2. Final Integrated MVP Done Criteria
- [ ] All three feature branches merged cleanly into `main` via PRs from each developer's own GitHub account.
- [ ] Full E2E audit on `examples/flawed_problem.json` succeeds from the browser.
- [ ] Offline/mock fallback works cleanly for hackathon demo resilience.
- [ ] No secrets (`.env`, API keys) committed anywhere in the repository.
