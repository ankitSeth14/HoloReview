# Data Flow & Proposed API Contracts

See [Handbook Index](../README.md) for canonical enums and [API Contract v1](../api/API_CONTRACT.md) for full JSON request/response examples.

> **Note:** All contracts documented here are **[PROPOSED]** until approved by Arya, Ankit, and Aritri during Phase 0/1.

## 1. Data Transformation Across Boundaries

```text
User Form Input
   │  (Frontend validation)
   ▼
AuditRequest (TypeScript: frontend/src/types/audit.ts)
   │  POST /api/audit (JSON)
   ▼
AuditRequest (Pydantic: backend/app/schemas/problem.py)
   ├──► ProblemInput ──► run_static_checks() ──► StaticAnalysisResult
   └──► ProblemInput ──► AIReviewCoordinator ──► AIAnalysisResult
                               │
                               ▼
                   ResultAggregator (merge, dedupe, sort, validate)
                               │
                               ▼
AuditResponse (Pydantic: backend/app/schemas/audit.py)
   │  HTTP 200 OK (JSON)
   ▼
AuditResponse (TypeScript: frontend/src/types/audit.ts)
   │
   ▼
Results Dashboard + JSON / Markdown Export
```

## 2. Standard `Finding` Fields **[PROPOSED]**

| Field | Type | Description |
|---|---|---|
| `id` | `string` | Report-local identifier (e.g., `fnd_001`) |
| `category` | enum | See [Handbook Index](../README.md) |
| `severity` | enum | `critical \| high \| medium \| low \| info` |
| `title` | `string` | Short actionable headline |
| `evidence` | `string` | Exact excerpt, bound, or calculation |
| `explanation` | `string` | Technical impact on problem quality |
| `recommendation` | `string` | Concrete fix for the problem setter |
| `source` | enum | `static \| ai` |
| `confidence` | `number` | `0.0` to `1.0` |
| `verification_status` | enum | `verified_deterministic \| heuristic_warning \| requires_manual_verification \| ai_suggested` |

## 3. Keeping TypeScript & Python Schemas in Sync **[AGREED]**
1. `docs/api/API_CONTRACT.md` is the human-readable source of truth.
2. `backend/app/schemas/` (Python Pydantic v2) is the runtime-enforced backend contract.
3. `frontend/src/types/audit.ts` (TypeScript) mirrors `backend/app/schemas/` **1:1** (identical field names, `snake_case`, identical enum string literals).
4. Any contract change requires:
   - Updating `API_CONTRACT.md`, `backend/app/schemas/`, and `frontend/src/types/audit.ts` in the same coordinated PR.
   - Notifying all three developers before merging.
