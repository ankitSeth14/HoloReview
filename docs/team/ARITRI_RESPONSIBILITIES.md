# Aritri — Frontend & User Experience Responsibilities

**Branch:** `feat/frontend-dashboard` | **Owned Paths:** `frontend/`

## 1. Exact First Task (Once Team Approves Handbook)
Initialize the Vite + React + TypeScript project inside `frontend/` (preserving `src/types/audit.ts` and `src/services/`), configure `VITE_USE_MOCK_API=true`, and build `Layout` + `ProblemInputForm`.

## 2. Core Implementation Deliverables
1. **App Shell & Navigation** (`Layout.tsx`, routing/tabs) — Responsive desktop and mobile layout.
2. **Dashboard Page** (`DashboardPage.tsx`) — Product summary, quick-start CTA, recent session audits.
3. **New Audit Page & Form** (`NewAuditPage.tsx`, `ProblemInputForm.tsx`) — All 11 problem fields (9 required, 2 optional), dynamic add/remove sample rows, client-side validation, "Load Flawed Example" demo button.
4. **Audit Progress UI** (`AuditProgress.tsx`) — Clear loading/stage indicator while waiting for API.
5. **Results Dashboard** (`AuditResultsPage.tsx`) — Overall verdict, `status` badge (highlighting `"partial"` warnings clearly!), severity filter, counts summary.
6. **Finding Cards** (`FindingCard.tsx`) — Severity color coding, `source` badge (`Static` vs `AI`), `verification_status` chip, evidence, explanation, recommendation, confidence.
7. **Difficulty Panel** (`DifficultyPanel.tsx`) — Rating range, band, prerequisite tags, confidence, rationale (handles `null` gracefully).
8. **Edge Cases Panel** (`EdgeCasesPanel.tsx`) — Suggested inputs with copy-to-clipboard button.
9. **Technical Validation / Complexity Panel** (`ComplexityPanel.tsx`) — Expected Big-O, estimated ops vs budget, verdict.
10. **Export Interface** (`ExportReport.tsx`, `utils/export.ts`) — Client-side download as JSON and Markdown.
11. **Error & Empty States** (`ErrorBanner.tsx`) — Friendly display of `ApiError` / `422` validation details + retry.
12. **API Integration Layer** (`services/auditApi.ts`) — No raw `fetch()` inside components; test both mock mode and live mode (`VITE_USE_MOCK_API=false`).

## 3. Do Not Modify
- `backend/` (Arya & Ankit's domain)

## 4. Acceptance Criteria
- `npm run build` succeeds with zero TypeScript errors.
- Full user flow works in mock mode AND against live `http://localhost:8000`.
- Partial audit status (`status: "partial"`) displays a clear warning banner instead of looking fully completed.
- Export downloads valid JSON and readable Markdown reports.
