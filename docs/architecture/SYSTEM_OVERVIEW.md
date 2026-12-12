# System Overview

See [Handbook Index & Shared Definitions](../README.md) for status labels and canonical enums.

## 1. What HOLOREVIEW Is
**HOLOREVIEW** is a pre-publication quality-assurance platform for competitive programming problem setters, contest reviewers, and organisers. It examines a draft problem specification and produces a single unified technical audit report combining:

1. **Deterministic & heuristic static validation** (constraint consistency, operation counts, integer overflow risks, sample checks, technical risks).
2. **Structured AI-assisted specialist reviews** (statement ambiguity, editorial soundness, difficulty calibration, edge-case discovery).

HOLOREVIEW exists to strengthen contest quality and fairness **before** problems go live. It is not a live-contest solver or cheating assistant.

## 2. Target Users
- **Problem Setters** — Catch flawed bounds, overflow bugs, and missing edge cases before review.
- **Contest Reviewers / Testers** — Get an evidence-backed checklist instead of starting from scratch.
- **Contest Organisers** — Verify difficulty spread and statement clarity across a problemset.

## 3. Core Product Scope

### In Scope — 2-Hour MVP **[AGREED]**
- Web form accepting all 11 problem fields (9 required, 2 optional: `reference_implementation`, `editorial`).
- Synchronous `POST /api/audit` pipeline combining Ankit's static engine and Arya's AI specialist passes.
- `GET /api/audit/{audit_id}` report retrieval (in-memory store).
- `GET /api/health` readiness endpoint.
- Results dashboard with severity-coded findings, `source` (`static` vs `ai`) and `verification_status` badges, difficulty assessment, complexity summary, and edge-case suggestions.
- Client-side export of the unified audit report (JSON and Markdown).
- Graceful partial-result handling when the AI provider is unavailable or unconfigured.

### Out of Scope — 2-Hour MVP **[EXCLUDED]**
- Executing submitted `reference_implementation` code inside the backend.
- User accounts, login/authentication, or role-based access control.
- Multi-service/microservice deployment, Kubernetes, message queues, or Redis.
- Persistent production database (in-memory repository behind an interface suffices for MVP).
- Real-time contest judge integration or automatic problem submission to external platforms.

### Optional Future Enhancements **[FUTURE]**
- Sandboxed code execution (isolated microVM/container) to run stress tests against generated edge cases.
- Persistent database (PostgreSQL) with audit history and diffing between draft revisions.
- PDF report export and batch problemset auditing.
- Live WebSocket/SSE progress streaming per specialist pass.
