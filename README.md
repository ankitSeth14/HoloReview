# HOLOREVIEW

**AI-Powered Competitive Programming Problem Design, Difficulty Calibration & Editorial Auditor**

HOLOREVIEW helps competitive programming problem setters, contest reviewers, and organisers audit draft problems **before publication**. It combines **deterministic static analysis** (constraints, operation budgets, integer overflow, sample validation, technical risks) with **structured AI specialist reviews** (statement clarity, editorial soundness, difficulty calibration, edge-case discovery).

> **Project Status:** Documentation-only planning phase complete. No product functionality has been implemented or verified yet. Read the **Team Development Handbook** before starting implementation.

---

## Start Here — Team Development Handbook

**[Open the Complete Handbook (`docs/README.md`)](docs/README.md)**

| Section | Key Documents |
|---|---|
| **Architecture** | [System Overview](docs/architecture/SYSTEM_OVERVIEW.md) · [Complete System Architecture](docs/architecture/COMPLETE_SYSTEM_ARCHITECTURE.md) · [Modular Architecture](docs/architecture/MODULAR_ARCHITECTURE.md) · [Component Responsibilities](docs/architecture/COMPONENT_RESPONSIBILITIES.md) · [Security & Reliability](docs/architecture/SECURITY_AND_RELIABILITY.md) |
| **Workflows** | [End-to-End Workflow](docs/workflow/END_TO_END_WORKFLOW.md) · [AI Analysis Workflow](docs/workflow/AI_ANALYSIS_WORKFLOW.md) · [Static Analysis Workflow](docs/workflow/STATIC_ANALYSIS_WORKFLOW.md) · [Data Flow](docs/workflow/DATA_FLOW.md) |
| **Team & Git** | [Team Structure & Ownership](docs/team/TEAM_STRUCTURE.md) · [Arya](docs/team/ARYA_RESPONSIBILITIES.md) · [Ankit](docs/team/ANKIT_RESPONSIBILITIES.md) · [Aritri](docs/team/ARITRI_RESPONSIBILITIES.md) · [GitHub Collaboration](docs/team/GITHUB_COLLABORATION.md) |
| **Development & QA** | [Implementation Roadmap](docs/development/IMPLEMENTATION_ROADMAP.md) · [Phase-by-Phase Tasks](docs/development/PHASE_BY_PHASE_TASKS.md) · [Integration Guide](docs/development/INTEGRATION_GUIDE.md) · [Testing Strategy](docs/development/TESTING_STRATEGY.md) · [Definition of Done](docs/development/DEFINITION_OF_DONE.md) |
| **Diagrams** | [System](docs/diagrams/SYSTEM_ARCHITECTURE.md) · [Application](docs/diagrams/APPLICATION_WORKFLOW.md) · [AI Agent](docs/diagrams/AI_AGENT_WORKFLOW.md) · [Static Analysis](docs/diagrams/STATIC_ANALYSIS_WORKFLOW.md) · [GitHub](docs/diagrams/GITHUB_WORKFLOW.md) |
| **API Contract** | [API Contract v1 (Proposed)](docs/api/API_CONTRACT.md) |

---

## Team Snapshot

| Developer | Role | Branch | Owned Area |
|---|---|---|---|
| **Arya** | AI Intelligence & Backend | `feat/ai-backend` | `backend/app/{main.py,api,core,ai,services,utils}/`, `backend/tests/{api,ai}/` |
| **Ankit** | Static Analysis & Validation | `feat/static-analysis` | `backend/app/analysis/`, `backend/tests/analysis/` |
| **Aritri** | Frontend & UX | `feat/frontend-dashboard` | `frontend/` |

## License

MIT — see [LICENSE](LICENSE).
