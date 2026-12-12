# Diagram — Application End-to-End Workflow

See [End-to-End Workflow](../workflow/END_TO_END_WORKFLOW.md).

```mermaid
sequenceDiagram
    actor User
    participant FE as React UI (Aritri)
    participant API as auditApi.ts (Aritri)
    participant BE as FastAPI (Arya)
    participant Orch as AuditOrchestrator (Arya)
    participant AI as AI Engine (Arya)
    participant ST as Static Engine (Ankit)

    User->>FE: Open app & fill 11 problem fields
    FE->>FE: Client-side validation
    FE->>API: submitAudit(AuditRequest)
    API->>BE: POST /api/audit
    BE->>BE: Pydantic validates payload
    alt Invalid payload
        BE-->>API: 422 ErrorResponse
        API-->>FE: Show ErrorBanner
    else Valid payload
        BE->>Orch: run_audit(request)
        par Run analysis pipelines
            Orch->>AI: run(problem)
            AI-->>Orch: AIAnalysisResult (or isolated failure)
        and
            Orch->>ST: run_static_checks(problem)
            ST-->>Orch: StaticAnalysisResult (or isolated failure)
        end
        Orch->>Orch: Aggregate, deduplicate, validate AuditResponse
        Orch-->>BE: AuditResponse (completed | partial | failed)
        BE-->>API: 200 OK JSON
        API-->>FE: Render Results & Export
    end
```
