# Team Structure & Ownership Matrix

Strict ownership prevents merge conflicts and enables all three developers to work in parallel on the same GitHub repository.

## 1. Master Ownership Matrix

| Attribute | **Arya** | **Ankit** | **Aritri** |
|---|---|---|---|
| **Role** | AI Intelligence & Backend Lead | Static Analysis & Validation Lead | Frontend & UX Lead |
| **Branch** | `feat/ai-backend` | `feat/static-analysis` | `feat/frontend-dashboard` |
| **Primary Responsibilities** | FastAPI app, routes, orchestrator, AI provider abstraction, 4 AI specialists, coordinator, aggregator, store, error handling, env config. | Complexity analyzer, operation estimator, overflow detector, constraint & sample validators, risk detector, static aggregator, standalone pytest suite. | Dashboard, navigation, problem form, validation, progress UI, results page, finding cards, difficulty/complexity/edge-case panels, export, mock mode. |
| **Secondary Responsibilities** | Integration lead connecting Ankit's module + API contract steward. | Demo dataset (`examples/flawed_problem.json`) verification & edge-case QA. | Visual polish, responsive layout, demo flow rehearsal. |
| **Owned Directories** | `backend/app/api/`, `core/`, `ai/`, `services/`, `utils/`, `main.py`, `backend/tests/api/`, `tests/ai/` | `backend/app/analysis/`, `backend/tests/analysis/` | `frontend/` |
| **Avoid Modifying** | `backend/app/analysis/`, `frontend/` | `backend/app/ai/`, `api/`, `services/`, `core/`, `frontend/` | `backend/` |
| **Dependencies** | Ankit's `run_static_checks()` contract (stubbed initially) + LLM API key (optional via mock). | Shared `backend/app/schemas/` only (zero dependency on Arya or Aritri). | Shared `API_CONTRACT.md` / `types/audit.ts` only (mock mode initially). |
| **Integration Role** | Merges Ankit's module into `AuditOrchestrator`; verifies CORS + live responses for Aritri. | Delivers tested `run_static_checks(problem)` returning `StaticAnalysisResult`. | Switches `VITE_USE_MOCK_API=false` and validates live responses + export. |

## 2. Shared / Protected Files (Coordinate Before Editing)
- `backend/app/schemas/` — Maintained jointly (Arya stewards; PR ping required to all 3 developers).
- `docs/api/API_CONTRACT.md` — Must match `schemas/` and `frontend/src/types/audit.ts`.
- `examples/flawed_problem.json` — Shared demo & test fixture.
- `backend/requirements.txt` — Add dependencies via PR with team awareness.
- `.env.example`, `.gitignore` — Shared config templates.

## 3. How Arya & Ankit Work on the Backend Without Collisions
- **Zero shared implementation files:** Ankit works exclusively inside `backend/app/analysis/` and `backend/tests/analysis/`. Arya works inside `backend/app/{api,core,ai,services,utils}/` and `backend/app/main.py`.
- **Single integration point:** Arya imports only `run_static_checks` from `app.analysis`.

## 4. How Aritri Works Independently Before the Backend Is Ready
- Set `VITE_USE_MOCK_API=true` in `frontend/.env`.
- `frontend/src/services/auditApi.ts` returns typed fixtures from `mockData.ts` matching `API_CONTRACT.md`.
- When Arya's backend is running, switch `VITE_USE_MOCK_API=false` and set `VITE_API_BASE_URL=http://localhost:8000`.
