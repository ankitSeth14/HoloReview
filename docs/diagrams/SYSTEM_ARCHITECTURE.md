# Diagram — System Architecture

See [Complete System Architecture](../architecture/COMPLETE_SYSTEM_ARCHITECTURE.md).

```mermaid
flowchart TB
    USER["Problem Setter / Reviewer"]
    FE["React + TypeScript SPA (Aritri)\nDashboard, Form, Progress, Results, Export"]
    API["FastAPI API Layer (Arya)\nGET /api/health | POST /api/audit | GET /api/audit/{id}"]
    VAL["Pydantic Request Validation\nShared Schemas (Protected Contract)"]
    ORCH["Audit Orchestrator (Arya)\nFault Isolation & Status Tracking"]
    AI["AI Analysis Engine (Arya)\nCoordinator + 4 Specialist Passes"]
    ST["Static Analysis Engine (Ankit)\nrun_static_checks(problem)"]
    AGG["Result Aggregator & Finding Validator (Arya)\nNormalise, Deduplicate, Sort"]
    STORE["In-Memory Audit Store (Arya)"]

    USER --> FE
    FE -->|"HTTP JSON"| API
    API --> VAL
    VAL --> ORCH
    ORCH --> AI
    ORCH --> ST
    AI -->|"AIAnalysisResult"| AGG
    ST -->|"StaticAnalysisResult"| AGG
    AGG -->|"AuditResponse"| STORE
    STORE --> API
    API -->|"JSON Response"| FE
    FE -->|"JSON / Markdown Export"| USER
```
