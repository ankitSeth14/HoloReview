# HOLOREVIEW — Integration Guide

Step-by-step instructions for connecting **Arya's backend**, **Ankit's static analysis**, and **Aritri's frontend**.

## 1. Environment Variables

Copy `.env.example` to `.env` (never commit `.env`):
```bash
cp .env.example .env
```

Backend reads:
- `LLM_PROVIDER` (`mock` | `gemini` | `openai`)
- `LLM_API_KEY` (empty allowed when `LLM_PROVIDER=mock`)
- `LLM_MODEL` (provider-specific model name)
- `LLM_TIMEOUT_SECONDS` (default `30`)
- `ALLOWED_ORIGINS` (default `http://localhost:5173`)

Frontend reads (`frontend/.env`):
- `VITE_API_BASE_URL` (default `http://localhost:8000`)
- `VITE_USE_MOCK_API` (`true` during independent dev, `false` for integration)

## 2. Connecting Ankit → Arya (In-Process Python)

Arya's `AuditOrchestrator` calls one single function:

```python
from app.analysis.runner import run_static_checks
from app.schemas.problem import ProblemInput
from app.schemas.analysis import StaticAnalysisResult

static_result: StaticAnalysisResult = run_static_checks(problem)
```

- Ankit verifies his module standalone with:
  ```bash
  cd backend
  pytest tests/analysis
  ```
- No API key or running server is required for Ankit's tests.

## 3. Connecting Aritri → Arya (HTTP JSON)

1. Start FastAPI backend:
   ```bash
   cd backend
   uvicorn app.main:app --reload --port 8000
   ```
2. Verify health check:
   ```bash
   curl http://localhost:8000/api/health
   ```
3. Configure frontend for live API:
   ```bash
   # frontend/.env
   VITE_API_BASE_URL=http://localhost:8000
   VITE_USE_MOCK_API=false
   ```
4. Start frontend:
   ```bash
   cd frontend
   npm run dev
   ```
5. Load `examples/flawed_problem.json` and click **Run Audit**.

## 4. Integration Smoke Test Checklist

- [ ] `GET /api/health` returns `200 OK`
- [ ] `POST /api/audit` with `examples/flawed_problem.json` returns `200 OK` with `status: "completed"` (or `"partial"` if `LLM_PROVIDER=mock` / key missing)
- [ ] Findings clearly display both `source: "static"` and `source: "ai"` badges
- [ ] `GET /api/audit/{audit_id}` returns the exact same report
- [ ] Invalid `audit_id` returns `404` `ErrorResponse`
- [ ] Export downloads valid JSON and Markdown
