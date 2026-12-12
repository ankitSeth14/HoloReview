# HOLOREVIEW — Data Flow and Sequence Diagrams

This document illustrates all major workflows, data flows, and collaboration flows in HOLOREVIEW using Mermaid diagrams.

---

## 1. Overall Application Architecture

Shows the complete layered architecture from user interaction through orchestration, dual analysis engines, aggregation, and export.

```mermaid
flowchart TB
    U["User (Setter / Reviewer)"]
    FE["React SPA\n(Aritri)"]
    API["FastAPI Endpoints\n(Arya)"]
    VAL["Pydantic Request Validation\n(Shared Schema)"]
    ORCH["Audit Orchestrator\n(Arya)"]
    AI["AI Analysis Engine\n4 Specialist Passes (Arya)"]
    ST["Static Analysis Engine\nrun_static_checks() (Ankit)"]
    AGG["Result Aggregator & Validator\n(Arya)"]
    STORE["Audit Store\n(In-Memory MVP)"]

    U -->|"Enter problem details"| FE
    FE -->|"POST /api/audit"| API
    API --> VAL
    VAL -->|"Valid ProblemInput"| ORCH
    ORCH -->|"Async / Sync call"| AI
    ORCH -->|"Direct function call"| ST
    AI -->|"AIAnalysisResult"| AGG
    ST -->|"StaticAnalysisResult"| AGG
    AGG -->|"Validated AuditResponse"| STORE
    STORE --> API
    API -->|"HTTP 200 JSON"| FE
    FE -->|"Render & Export"| U
```

**Explanation:** The frontend sends a single structured JSON payload to FastAPI. Pydantic validates the request before it ever reaches the orchestrator. The orchestrator dispatches the validated `ProblemInput` to both the AI Analysis Engine and the Static Analysis Engine independently, merges their outputs in the Result Aggregator, validates the final response against `AuditResponse`, stores it, and returns it to the frontend.

---

## 2. User Audit Submission Workflow

```mermaid
sequenceDiagram
    actor User
    participant UI as NewAuditPage / Form
    participant Hook as useAudit Hook
    participant API as auditApi.ts
    participant BE as FastAPI /api/audit
    participant Orch as AuditOrchestrator

    User->>UI: Fill problem fields & click "Run Audit"
    UI->>UI: Client-side validation (required fields)
    UI->>Hook: submitAudit(payload)
    Hook->>UI: Set loading state (AuditProgress)
    Hook->>API: postAudit(payload)
    API->>BE: POST /api/audit (JSON)
    BE->>BE: Pydantic validates AuditRequest
    alt Validation fails
        BE-->>API: 422 ErrorResponse
        API-->>Hook: Throw ApiError
        Hook-->>UI: Display ErrorBanner
    else Validation succeeds
        BE->>Orch: run_audit(request)
        Orch-->>BE: AuditResponse (completed or partial)
        BE-->>API: 200 AuditResponse JSON
        API-->>Hook: Parsed AuditResponse
        Hook-->>UI: Navigate to AuditResultsPage
    end
```

**Explanation:** Validation happens twice—first client-side for immediate UX feedback, and authoritatively on the backend via Pydantic. In MVP mode, `POST /api/audit` runs synchronously and returns the completed (or partial) `AuditResponse` along with an `audit_id` that can be re-fetched via `GET /api/audit/{audit_id}`.

---

## 3. AI Analysis Workflow (Single Orchestrator, Specialist Passes)

```mermaid
sequenceDiagram
    participant Orch as AuditOrchestrator
    participant Coord as AIReviewCoordinator
    participant S1 as Statement Auditor
    participant S2 as Editorial Reviewer
    participant S3 as Difficulty Calibrator
    participant S4 as Edge-Case Analyst
    participant LLM as LLMProvider Adapter

    Orch->>Coord: run(problem)
    par Independent specialist passes
        Coord->>S1: audit_statement(problem)
        S1->>LLM: generate_structured(prompt, StatementOutput)
        LLM-->>S1: Validated findings
    and
        Coord->>S2: review_editorial(problem)
        Note right of S2: Skipped gracefully if editorial is empty
        S2->>LLM: generate_structured(prompt, EditorialOutput)
        LLM-->>S2: Validated findings
    and
        Coord->>S3: calibrate_difficulty(problem)
        S3->>LLM: generate_structured(prompt, DifficultyOutput)
        LLM-->>S3: DifficultyAssessment
    and
        Coord->>S4: analyze_edge_cases(problem)
        S4->>LLM: generate_structured(prompt, EdgeCaseOutput)
        LLM-->>S4: EdgeCase list
    end
    Coord->>Coord: Tag source="ai", verification_status="ai_suggested"
    Coord-->>Orch: AIAnalysisResult (with per-specialist status)
```

**Explanation:** A single `AIReviewCoordinator` runs four bounded specialist review passes. Each specialist receives only the fields it needs and wraps untrusted user text inside clear delimiters to mitigate prompt injection. Every LLM response is validated against a strict Pydantic schema; if one specialist fails, the remaining specialists still return their results and the failure is recorded in `verification_metadata`.

---

## 4. Static Analysis Workflow

```mermaid
flowchart LR
    IN["ProblemInput"]
    RUN["run_static_checks(problem)\n(runner.py)"]
    C1["Complexity Analyzer"]
    C2["Operation Estimator"]
    C3["Overflow Detector"]
    C4["Constraint Validator"]
    C5["Sample Validator"]
    C6["Risk Detector"]
    SAGG["Static Result Aggregator\n(aggregator.py)"]
    OUT["StaticAnalysisResult\n(findings + complexity_assessment)"]

    IN --> RUN
    RUN --> C1
    RUN --> C2
    RUN --> C3
    RUN --> C4
    RUN --> C5
    RUN --> C6
    C1 --> SAGG
    C2 --> SAGG
    C3 --> SAGG
    C4 --> SAGG
    C5 --> SAGG
    C6 --> SAGG
    SAGG --> OUT
```

**Explanation:** Ankit's module takes a validated `ProblemInput` and runs six deterministic/heuristic checkers independently. Each checker catches its own unexpected exceptions via `runner.py` so a parsing quirk in one checker never aborts the others. The static aggregator tags every finding with `source: "static"` and one of `verified_deterministic`, `heuristic_warning`, or `requires_manual_verification`.

---

## 5. Result Aggregation Workflow

```mermaid
flowchart TD
    AI_RES["AIAnalysisResult\n(findings, difficulty, edge_cases, meta)"]
    ST_RES["StaticAnalysisResult\n(findings, complexity_assessment, meta)"]
    NORM["1. Normalise\nEnforce Finding schema, defaults, IDs"]
    DEDUP["2. Deduplicate\nMerge/flag near-duplicate (category + normalized title/evidence)"]
    PRIOR["3. Prioritize\nSort by severity (critical -> info), then deterministic before AI"]
    STATUS["4. Compute Overall Status\ncompleted | partial | failed"]
    SUM["5. Build Summary & Recommendations\nCounts by severity/source, top actionable fixes"]
    VAL["6. Final Pydantic Validation\nAuditResponse"]

    AI_RES --> NORM
    ST_RES --> NORM
    NORM --> DEDUP
    DEDUP --> PRIOR
    PRIOR --> STATUS
    STATUS --> SUM
    SUM --> VAL
```

**Explanation:** When static and AI findings overlap (for example, both flag `N^2` complexity at `N = 2e5`), the aggregator preserves the **deterministic static finding** as the primary evidence-backed record and merges or links any additional context from the AI finding instead of dropping deterministic proof. Final output is validated against `AuditResponse` before leaving the backend.

---

## 6. Frontend / Backend Communication

```mermaid
sequenceDiagram
    participant FE as React Frontend (Port 5173)
    participant CFG as VITE_USE_MOCK_API Flag
    participant MOCK as mockData.ts
    participant BE as FastAPI Backend (Port 8000)

    FE->>CFG: Check mode
    alt VITE_USE_MOCK_API = true
        FE->>MOCK: Return typed AuditResponse fixture
        MOCK-->>FE: Simulated delay + AuditResponse
    else VITE_USE_MOCK_API = false
        FE->>BE: GET /api/health
        BE-->>FE: { status: "ok", ... }
        FE->>BE: POST /api/audit (JSON)
        BE-->>FE: AuditResponse (JSON)
        opt Re-open saved report
            FE->>BE: GET /api/audit/{audit_id}
            BE-->>FE: AuditResponse (JSON)
        end
    end
```

**Explanation:** The mock-mode flag lets Aritri develop and test the entire UI against realistic contract-compliant fixtures before the live backend is ready. Switching to live integration requires only changing `.env` (`VITE_USE_MOCK_API=false`, `VITE_API_BASE_URL=http://localhost:8000`).

---

## 7. Three-Developer GitHub Workflow

```mermaid
gitGraph
    commit id: "init: architecture & shared contracts"
    branch feat/ai-backend
    branch feat/static-analysis
    branch feat/frontend-dashboard

    checkout feat/ai-backend
    commit id: "arya: LLM provider & coordinator"
    commit id: "arya: orchestrator & API routes"

    checkout feat/static-analysis
    commit id: "ankit: constraints & sample validator"
    commit id: "ankit: ops estimator & overflow detector"

    checkout feat/frontend-dashboard
    commit id: "aritri: form & mock API service"
    commit id: "aritri: results page & export"

    checkout main
    merge feat/static-analysis id: "PR #1: static analysis"
    merge feat/ai-backend id: "PR #2: AI backend & integration"
    merge feat/frontend-dashboard id: "PR #3: frontend dashboard"
    commit id: "integration checkpoint & E2E test"
```

**Explanation:** Phase 1 establishes the shared schemas and API contract directly on `main`. All three developers then branch independently into non-overlapping directories. Integration happens via reviewed PRs into `main`—Ankit's standalone module can merge first cleanly, followed by Arya's backend wiring it in, and Aritri's frontend switching off mock mode.
