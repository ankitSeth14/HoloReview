# End-to-End Audit Lifecycle Workflow

See [Handbook Index](../README.md) and [Application Workflow Diagram](../diagrams/APPLICATION_WORKFLOW.md).

## 1. The 16-Step Audit Lifecycle

| # | Stage | Responsible Module (Owner) | Input | Output | Dependencies |
|---|---|---|---|---|---|
| 1 | User opens HOLOREVIEW | `DashboardPage` (Aritri) | Browser visit | Landing UI + recent session list | None |
| 2 | User creates a new problem audit | `NewAuditPage` (Aritri) | Click "New Audit" | Empty or preset-loaded form | Dashboard |
| 3 | User enters problem statement & technical info | `ProblemInputForm` (Aritri) | 9 required + 2 optional fields | Local draft state | Form state |
| 4 | Frontend validates the input | `ProblemInputForm` (Aritri) | Draft fields | Inline errors or valid `AuditRequest` | `types/audit.ts` |
| 5 | Frontend submits request to backend | `auditApi.submitAudit()` (Aritri) | `AuditRequest` | HTTP `POST /api/audit` + `AuditProgress` UI | Backend URL / mock toggle |
| 6 | Backend validates & normalises request | FastAPI + Pydantic (Arya) | Raw HTTP JSON | Validated `AuditRequest` or `422 ErrorResponse` | Shared `schemas/problem.py` |
| 7 | Audit orchestrator starts review | `AuditOrchestrator` (Arya) | `AuditRequest` | Execution context + `audit_id` + timer | Both engines |
| 8 | AI specialist reviewers analyse areas | `AIReviewCoordinator` (Arya) | `ProblemInput` | `AIAnalysisResult` (4 passes) | `LLMProvider` |
| 9 | Static analysis executes deterministic checks | `run_static_checks()` (Ankit) | `ProblemInput` | `StaticAnalysisResult` | None (offline) |
| 10 | Both pipelines return structured findings | Both engines | Analysis results | Typed `Finding[]`, `EdgeCase[]`, assessments | Shared `schemas/` |
| 11 | Result aggregator combines findings | `ResultAggregator` (Arya) | Both engine results | Unified candidate finding list | Step 10 |
| 12 | Finding validator checks consistency & deduplicates | `ResultAggregator` (Arya) | Candidate findings | Deduplicated, severity-sorted `Finding[]` | Shared `schemas/findings.py` |
| 13 | Difficulty & quality recommendations prepared | `ResultAggregator` (Arya) | Findings + `DifficultyAssessment` | `AuditSummary` + `recommendations[]` | Step 12 |
| 14 | Unified audit report generated & stored | `AuditOrchestrator` + `AuditStore` (Arya) | Validated `AuditResponse` | HTTP `200 OK` JSON (stored by `audit_id`) | Pydantic validation |
| 15 | Frontend displays results | `AuditResultsPage` + panels (Aritri) | `AuditResponse` | Rendered findings, difficulty, complexity, metadata | `FindingCard`, panels |
| 16 | User reviews findings & exports report | `ExportReport` (Aritri) | `AuditResponse` | Downloaded JSON or Markdown file | `utils/export.ts` |

## 2. Failure Scenarios & Required System Behavior **[AGREED]**

| Failure Scenario | Expected Behavior | Resulting Status |
|---|---|---|
| **Incomplete problem submission** | Caught client-side and authoritatively rejected by Pydantic with HTTP `422 ErrorResponse`. | No audit created |
| **AI provider unavailable / missing key** | Orchestrator catches `AIProviderError`, logs warning, returns static analysis findings + warning in `verification_metadata`. | `200 OK`, `status: "partial"` |
| **Invalid AI response (bad JSON/schema)** | Coordinator retries once with schema reminder; if still invalid, marks that specialist `"failed"` and preserves other results. | `partial` (or `completed` with warning) |
| **Static analysis unexpected failure** | Orchestrator catches exception, records `static_engine_status: "failed"`, continues with AI findings. | `200 OK`, `status: "partial"` |
| **Both engines fail** | No usable analysis exists. Return clear failure payload (`status: "failed"` or HTTP `500`/`502` `ErrorResponse`). | `failed` |
| **Backend timeout** | Frontend `auditApi.ts` surfaces friendly `ApiError` in `ErrorBanner` with Retry button. | UI error state |
| **Report generation / validation failure** | Final Pydantic check catches schema mismatch, logs `request_id`, returns `500 INTERNAL_ERROR` (never sends corrupt JSON). | `500` |

**Non-Negotiable Rule:** HOLOREVIEW must **never** present a partial or failed analysis as `status: "completed"`.
