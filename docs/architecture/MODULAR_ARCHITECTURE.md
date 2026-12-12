# Modular Architecture & Dependency Rules

See [Handbook Index](../README.md) and [Team Structure](../team/TEAM_STRUCTURE.md).

## 1. Module Boundaries & Allowed Imports **[AGREED]**

```text
frontend/  ──(HTTP JSON only)──►  backend/app/api/
backend/app/api/  ─────────────►  backend/app/services/
backend/app/services/  ────────►  backend/app/ai/
backend/app/services/  ────────►  backend/app/analysis/
backend/app/ai/  ──────────────►  backend/app/schemas/, backend/app/core/
backend/app/analysis/  ────────►  backend/app/schemas/   (NOTHING else!)
```

### Forbidden Dependencies
- `backend/app/analysis/` must **never** import from `app.ai`, `app.api`, `app.services`, or any LLM SDK.
- `frontend/src/components/` and `pages/` must **never** call `fetch()` directly; all HTTP calls go through `frontend/src/services/auditApi.ts`.
- Circular imports between `api/`, `services/`, `ai/`, and `analysis/` are prohibited.

## 2. Public Interfaces Between Modules **[PROPOSED]**

| Boundary | Interface Signature | Provider | Consumer |
|---|---|---|---|
| Frontend ↔ Backend | `POST /api/audit`, `GET /api/audit/{audit_id}`, `GET /api/health` | Arya | Aritri |
| Orchestrator ↔ Static Engine | `run_static_checks(problem: ProblemInput) -> StaticAnalysisResult` | Ankit | Arya |
| Orchestrator ↔ AI Engine | `AIReviewCoordinator.run(problem: ProblemInput) -> AIAnalysisResult` | Arya | Arya |
| AI Coordinator ↔ LLM SDK | `LLMProvider.generate_structured(system_prompt, user_prompt, response_model)` | Arya | Arya |
| Orchestrator ↔ Store | `AuditStore.save(report)` / `AuditStore.get(audit_id)` | Arya | Arya |

## 3. Why Single-Module Independence Matters
- **Ankit** can write and run `pytest backend/tests/analysis` offline with zero API keys, zero network, and zero FastAPI server.
- **Aritri** can build and demo every UI state using `mockData.ts` (`VITE_USE_MOCK_API=true`) before the backend is finished.
- **Arya** can test `AuditOrchestrator` and `API` routes using Ankit's stub contract and a `MockLLMProvider` until real keys and real static checks are merged.
