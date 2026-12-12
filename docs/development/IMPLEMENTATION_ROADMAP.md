# Implementation Roadmap

## 1. Dependency-Based Sequence

```text
Phase 0: Architecture & Handbook Approval (All 3)
   │
   ▼
Phase 1: Repository, Env & Shared Contract Freeze (All 3)
   │
   ├──► Phase 2A: Arya   — AI Specialists, Orchestrator, API (feat/ai-backend)
   ├──► Phase 2B: Ankit  — Static Analysis Engine & Tests    (feat/static-analysis)
   └──► Phase 2C: Aritri — React Dashboard (Mock Mode)       (feat/frontend-dashboard)
           │
           ▼
Phase 3: Module Integration (Ankit → Arya → Aritri on main)
   │
   ▼
Phase 4: Complete End-to-End Audit Pipeline (All 3)
   │
   ▼
Phase 5: Testing, Failure Handling & Hardening (All 3)
   │
   ▼
Phase 6: Product Polish & Hackathon Demonstration (All 3)
```

## 2. Realistic 2-Hour Hackathon Timeline

| Window | Phase | Milestone Check |
|---|---|---|
| **0:00 – 0:10** | Phase 0 — Architecture Agreement | All 3 approve this handbook, ownership, and proposed API contract. |
| **0:10 – 0:20** | Phase 1 — Setup & Contract Freeze | Branches created; env installs verified; `API_CONTRACT.md` + `schemas/` + `types/audit.ts` frozen. |
| **0:20 – 1:10** | Phase 2 — Parallel Development | Arya, Ankit, and Aritri build independently on their own branches (50 min focus block). |
| **1:10 – 1:25** | Phase 3 — Integration | Merge Ankit → `main`, Arya wires real static checks, Aritri switches off mock mode. |
| **1:25 – 1:40** | Phase 4 — Full Audit Pipeline | End-to-end run on `examples/flawed_problem.json`; tune dedupe, prompts, and UI badges. |
| **1:40 – 1:52** | Phase 5 — Testing & Hardening | Test partial AI outage, `422`, `404`, empty editorial, run `pytest` + `npm run build`. |
| **1:52 – 2:00** | Phase 6 — Polish & Demo | Finalize README, load demo preset, rehearse 2–3 minute pitch. |

Detailed per-developer tasks and handoff requirements are in [Phase-by-Phase Tasks](PHASE_BY_PHASE_TASKS.md).
