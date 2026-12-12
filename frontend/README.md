# HOLOREVIEW Frontend (Owner: Aritri)

React + TypeScript SPA consuming the contract defined in `docs/api/API_CONTRACT.md`.

## Planned Structure
- `src/pages/` — `DashboardPage`, `NewAuditPage`, `AuditResultsPage`
- `src/components/` — `ProblemInputForm`, `AuditProgress`, `FindingCard`, `DifficultyPanel`, `EdgeCasesPanel`, `ComplexityPanel`, `ExportReport`, `Layout`, `ErrorBanner`
- `src/services/` — `auditApi.ts` (single HTTP entry point), `mockData.ts`
- `src/hooks/` — `useAudit.ts`
- `src/types/` — `audit.ts` (1:1 mirror of `backend/app/schemas/`)
- `src/utils/` — `export.ts` (JSON & Markdown export)

## Independent Development (Mock Mode)
Keep `VITE_USE_MOCK_API=true` in `frontend/.env` to build and test all UI flows without running the backend. Switch to `false` for live integration against `http://localhost:8000`.
