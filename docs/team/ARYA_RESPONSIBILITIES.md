# Arya — AI Intelligence & Backend Responsibilities

**Branch:** `feat/ai-backend` | **Owned Paths:** `backend/app/{main.py,api,core,ai,services,utils}/`, `backend/tests/{api,ai}/`

## 1. Exact First Task (Once Team Approves Handbook)
Implement `MockLLMProvider` + one real configurable provider adapter under `backend/app/ai/providers/`, inheriting from `LLMProvider`.

## 2. Core Implementation Deliverables
1. **Configuration & Core**: Load env vars safely (`LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`, `ALLOWED_ORIGINS`), structured logging without secrets, typed exception handlers.
2. **LLM Provider Abstraction**: `MockLLMProvider` + at least one live provider adapter (e.g., Gemini or OpenAI) with timeout and Pydantic structured-output validation.
3. **4 AI Specialist Passes**:
   - `statement_auditor.py`
   - `editorial_reviewer.py` (skip cleanly when `editorial` is empty)
   - `difficulty_calibrator.py`
   - `edge_case_analyst.py`
4. **AI Review Coordinator**: Runs all 4 specialists with `<problem_data>` prompt-injection delimiters, retries malformed output once, records `specialist_statuses`, tags findings `source="ai"`, `verification_status="ai_suggested"`.
5. **Result Aggregator & Finding Normaliser**: Merges static + AI findings, deduplicates (preserving deterministic static proof), sorts by severity, builds `AuditSummary` and `recommendations`.
6. **Audit Store & Orchestrator**: In-memory `AuditStore` (`save`, `get`), `AuditOrchestrator` isolating static/AI failures and setting `completed` / `partial` / `failed` honestly.
7. **FastAPI Endpoints**: `GET /api/health`, `POST /api/audit`, `GET /api/audit/{audit_id}` (returning `404 ErrorResponse` when missing).

## 3. Do Not Modify
- `backend/app/analysis/` (Ankit's domain)
- `frontend/` (Aritri's domain)

## 4. Acceptance Criteria
- `pytest backend/tests/api backend/tests/ai` passes.
- `POST /api/audit` works with `LLM_PROVIDER=mock` AND with a live key.
- Missing/failing AI provider still returns `200 OK` with `status: "partial"` and static findings intact.
- Unknown `audit_id` returns `404` `ErrorResponse`.
