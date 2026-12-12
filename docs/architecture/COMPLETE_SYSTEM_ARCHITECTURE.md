# Complete System Architecture

See [Handbook Index & Shared Definitions](../README.md) and [System Architecture Diagram](../diagrams/SYSTEM_ARCHITECTURE.md).

## 1. Architectural Style **[AGREED]**
HOLOREVIEW is structured as a **modular monolith**:
- **One React + TypeScript SPA** (`frontend/`) owned by **Aritri**.
- **One FastAPI backend service** (`backend/`) containing clearly separated internal modules owned by **Arya** (API, AI, orchestration, aggregation) and **Ankit** (standalone static analysis engine).
- **One shared API contract** (`docs/api/API_CONTRACT.md`, `backend/app/schemas/`, `frontend/src/types/audit.ts`) treated as a protected agreement.

This avoids microservice overhead while keeping every developer completely independent during the hackathon.

## 2. Layered Architecture

| Layer | Directory | Owner | Responsibility |
|---|---|---|---|
| **Presentation** | `frontend/src/pages/`, `components/` | Aritri | Problem entry, progress UI, results dashboard, export. |
| **Frontend API Client** | `frontend/src/services/` | Aritri | Single HTTP boundary + mock-mode toggle (`VITE_USE_MOCK_API`). |
| **API & Validation** | `backend/app/api/`, `backend/app/schemas/` | Arya (schemas shared) | REST routes, Pydantic validation, CORS, error envelopes. |
| **Orchestration** | `backend/app/services/orchestrator.py` | Arya | Coordinates static + AI pipelines with fault isolation. |
| **AI Analysis Engine** | `backend/app/ai/` | Arya | Single coordinator driving 4 structured LLM specialist passes. |
| **Static Analysis Engine** | `backend/app/analysis/` | Ankit | Deterministic & heuristic checks via `run_static_checks(problem)`. |
| **Aggregation & Store** | `backend/app/services/` | Arya | Deduplication, normalisation, summary, in-memory `AuditStore`. |
| **Config & Core** | `backend/app/core/`, `utils/` | Arya | Env vars (`Settings`), secret-redacting logging, error types. |

## 3. Runtime Topology (Local Dev & Hackathon Demo)
- Frontend dev server: `http://localhost:5173` (Vite).
- Backend API server: `http://localhost:8000` (Uvicorn/FastAPI).
- External dependency: Configured LLM provider API (optional; falls back cleanly to `mock` or `partial` static-only output).
- Storage: In-memory dictionary wrapped behind an `AuditStore` interface (`save`, `get`). **[FUTURE]** Swap to SQLite/PostgreSQL without touching routes or orchestrator.

## 4. Resilience & Failure Isolation **[AGREED]**
- **No silent partial success:** If either the AI engine or the static engine fails or is skipped, `status` is explicitly `"partial"` (or `"failed"` if neither produces usable output), with details recorded in `verification_metadata.warnings`.
- **Checker isolation:** An exception inside one static checker never aborts the other checkers or the AI pass.
- **Specialist isolation:** A timeout or malformed response from one AI specialist never discards results from the other three specialists or the static engine.
- **Uniform errors:** All HTTP `4xx`/`5xx` responses conform to the proposed `ErrorResponse` envelope (`error_code`, `message`, `details`, `request_id`).

For security threats and safeguards, see [Security and Reliability](SECURITY_AND_RELIABILITY.md).
