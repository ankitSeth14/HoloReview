# Diagram — GitHub Three-Developer Workflow

See [GitHub Collaboration Workflow](../team/GITHUB_COLLABORATION.md).

```mermaid
gitGraph
    commit id: "Phase 0-1: handbook & shared contracts"
    branch feat/static-analysis
    branch feat/ai-backend
    branch feat/frontend-dashboard

    checkout feat/static-analysis
    commit id: "ankit: validators & tests"
    commit id: "ankit: ops, overflow & risks"

    checkout feat/ai-backend
    commit id: "arya: LLMProvider & specialists"
    commit id: "arya: orchestrator & API routes"

    checkout feat/frontend-dashboard
    commit id: "aritri: form & mock API"
    commit id: "aritri: results dashboard & export"

    checkout main
    merge feat/static-analysis id: "PR #1: static analysis"
    merge feat/ai-backend id: "PR #2: AI backend & integration"
    merge feat/frontend-dashboard id: "PR #3: frontend dashboard"
    commit id: "Phase 4-6: E2E, polish & demo"
```
