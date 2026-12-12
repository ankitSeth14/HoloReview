# GitHub Collaboration Workflow

See [GitHub Workflow Diagram](../diagrams/GITHUB_WORKFLOW.md).

## 1. Branch Strategy **[AGREED]**
| Branch | Owner | Rule |
|---|---|---|
| `main` | Shared | Always runnable. Updates via Pull Requests only. |
| `feat/ai-backend` | Arya | AI intelligence, backend API, orchestration, aggregator. |
| `feat/static-analysis` | Ankit | Static analysis engine & standalone tests. |
| `feat/frontend-dashboard` | Aritri | React + TypeScript frontend. |

Each developer **must** commit using their own GitHub account so everyone receives genuine contribution credit.

## 2. Standard Developer Workflow (Copy-Paste Commands)

```bash
# 1. Start from latest main
git checkout main
git pull origin main

# 2. Create or switch to your assigned branch
git checkout -b feat/static-analysis   # Ankit (or feat/ai-backend / feat/frontend-dashboard)

# 3. Make changes strictly inside your owned directories, then commit
git add backend/app/analysis backend/tests/analysis
git commit -m "feat(static): implement constraint and sample validators"

# 4. Push to origin
git push -u origin feat/static-analysis

# 5. Open a Pull Request into main on GitHub
```

## 3. Commit Naming Convention
Use short Conventional Commits scoped to your module:
- `feat(ai): ...` / `fix(api): ...` / `test(ai): ...` (Arya)
- `feat(static): ...` / `fix(static): ...` / `test(static): ...` (Ankit)
- `feat(frontend): ...` / `fix(ui): ...` (Aritri)
- `docs(handbook): ...` / `chore(contract): ...` (Shared)

## 4. Pull Request & Code Review Checklist
Before opening a PR to `main`:
- [ ] Only files in your owned directory were modified (unless coordinated).
- [ ] Tests/build pass for your module (`pytest` or `npm run build`).
- [ ] No `.env`, API keys, `node_modules/`, or `.venv/` staged.
- [ ] PR description briefly states what changed and how to test it.

## 5. Integration Merge Order
1. `feat/static-analysis` → `main` (Ankit — zero external dependencies).
2. `feat/ai-backend` → `main` (Arya — rebases/pulls `main` to wire real `run_static_checks`).
3. `feat/frontend-dashboard` → `main` (Aritri — tests live API against `main`).

## 6. Conflict Resolution
- **Inside owned directories:** Owner resolves directly.
- **Shared contracts (`schemas/`, `API_CONTRACT.md`, `types/audit.ts`):** Stop, align all 3 developers on the exact change, merge the contract PR into `main` first, then pull `main` into all feature branches.
