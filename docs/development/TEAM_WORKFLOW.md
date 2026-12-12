# HOLOREVIEW — Team Workflow & Collaboration Guide

## 1. Branching Strategy

| Branch | Owner | Purpose |
|---|---|---|
| `main` | Shared (PRs only) | Always runnable, holds frozen shared contracts and integrated releases. |
| `feat/ai-backend` | **Arya** | FastAPI app, orchestration, AI provider abstraction, specialist passes, aggregator. |
| `feat/static-analysis` | **Ankit** | Deterministic static analysis checks and standalone pytest suite. |
| `feat/frontend-dashboard` | **Aritri** | React + TypeScript dashboard, form, results UI, mock mode, report export. |

Each developer commits from their own GitHub account on their assigned branch.

## 2. Shared-File Protection

Do **not** edit another developer's owned directory without coordinating first.

| File / Directory | Rule |
|---|---|
| `backend/app/schemas/` | **Frozen after Phase 1.** Any change requires a short PR + ping to all 3 developers. |
| `docs/api/API_CONTRACT.md` | Must stay in sync with `backend/app/schemas/` and `frontend/src/types/audit.ts`. |
| `backend/app/analysis/` | Only Ankit edits. Arya imports `run_static_checks(problem)` only. |
| `backend/app/ai/`, `api/`, `services/`, `core/` | Only Arya edits. |
| `frontend/` | Only Aritri edits. |

## 3. Commit Naming Convention

Use short Conventional Commits with module scope:
- `feat(static): add integer overflow detector for 32-bit products`
- `feat(ai): implement statement auditor specialist pass`
- `feat(frontend): build severity-coded FindingCard component`
- `test(static): cover N=1 and negative sample edge cases`
- `docs(api): clarify partial status behavior`

## 4. Pull Request & Merge Rules

1. Run your module's tests before opening a PR:
   - Ankit: `pytest backend/tests/analysis`
   - Arya: `pytest backend/tests/api backend/tests/ai`
   - Aritri: `npm run build` (and component tests if added)
2. Keep PRs focused on your branch scope.
3. Recommended merge order at integration checkpoints:
   1. `feat/static-analysis` → `main`
   2. `feat/ai-backend` → `main`
   3. `feat/frontend-dashboard` → `main`
4. Rebase or pull `main` after each merge to keep branches fresh.

## 5. Conflict Resolution

If a conflict occurs in a shared contract file (`schemas/` or `API_CONTRACT.md`):
1. Pause the conflicting edit.
2. Agree on the exact field name/type across all three developers.
3. Merge the contract update into `main` first, then pull into feature branches.
