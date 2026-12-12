# HOLOREVIEW — Technical Architecture & Team Development Handbook

> **Status:** Documentation-Only Planning Baseline. No product features are implemented or verified yet. All contracts are **proposed** until formally agreed upon by Arya, Ankit, and Aritri at Phase 0.

This handbook is the single central reference for building **HOLOREVIEW**, an AI-powered Competitive Programming Problem Design, Difficulty Calibration, and Editorial Auditor.

---

## Status Labels Used Throughout This Handbook

| Label | Meaning |
|---|---|
| **[AGREED]** | Core architectural decision established for the hackathon baseline. |
| **[PROPOSED]** | Interface, schema, or contract requiring confirmation by all 3 developers in Phase 0/1. |
| **[FUTURE]** | Optional post-hackathon enhancement. Do not build during the 2-hour MVP. |
| **[EXCLUDED]** | Explicitly out of scope for the 2-hour MVP. |

---

## Shared Canonical Definitions

All other documents link back here instead of duplicating definitions:

- **Problem Audit**: A single pre-publication quality-assurance run against a competitive programming problem draft (`title`, `statement`, `input_format`, `output_format`, `constraints`, `samples`, `intended_algorithm`, `expected_time_complexity`, `expected_space_complexity`, optional `reference_implementation`, optional `editorial`).
- **Finding**: A structured, evidence-backed observation emitted by either the static analysis engine or an AI specialist reviewer. Standard fields (`[PROPOSED]`): `id`, `category`, `severity`, `title`, `evidence`, `explanation`, `recommendation`, `source`, `confidence`, `verification_status`.
- **Verification Status Enum (`[PROPOSED]`)**:
  - `verified_deterministic` — Proven by exact parsing or arithmetic (Static Engine only).
  - `heuristic_warning` — Rule-based engineering estimate (e.g., `O(N^2)` at `N=2e5` likely TLE).
  - `requires_manual_verification` — Pattern flagged, requires human judgment.
  - `ai_suggested` — Produced by an LLM specialist pass (never claimed as mathematically verified).
- **Finding Severity Enum (`[PROPOSED]`)**: `critical`, `high`, `medium`, `low`, `info`.
- **Finding Category Enum (`[PROPOSED]`)**: `statement`, `constraints`, `complexity`, `overflow`, `samples`, `editorial`, `edge_case`, `technical_risk`.
- **Finding Source Enum (`[PROPOSED]`)**: `static` | `ai`.
- **Audit Status Enum (`[PROPOSED]`)**: `completed` (both engines succeeded) | `partial` (one engine skipped/failed, usable output returned) | `failed` (no usable analysis produced).

---

## Handbook Navigation

### 1. Architecture
- [System Overview](architecture/SYSTEM_OVERVIEW.md) — What HOLOREVIEW is, target users, MVP scope.
- [Complete System Architecture](architecture/COMPLETE_SYSTEM_ARCHITECTURE.md) — Layered modular monolith, runtime topology, resilience.
- [Modular Architecture](architecture/MODULAR_ARCHITECTURE.md) — Module boundaries, dependency rules, public contracts.
- [Component Responsibilities](architecture/COMPONENT_RESPONSIBILITIES.md) — Detailed I/O breakdown for every Frontend, Backend/AI, and Static Analysis component.
- [Security and Reliability](architecture/SECURITY_AND_RELIABILITY.md) — Prompt injection, untrusted code policy, secret handling, error envelopes.

### 2. Workflows
- [End-to-End Workflow](workflow/END_TO_END_WORKFLOW.md) — Complete 16-step audit lifecycle + failure paths.
- [AI Analysis Workflow](workflow/AI_ANALYSIS_WORKFLOW.md) — Central coordinator + 4 specialist passes + prompt boundaries.
- [Static Analysis Workflow](workflow/STATIC_ANALYSIS_WORKFLOW.md) — Deterministic vs heuristic checks and standalone execution.
- [Data Flow](workflow/DATA_FLOW.md) — Proposed data/API contracts, JSON payloads, TS↔Python parity.

### 3. Team & Collaboration
- [Team Structure & Ownership Matrix](team/TEAM_STRUCTURE.md) — Strict file ownership, shared contracts, parallel work rules.
- [Arya — AI & Backend Responsibilities](team/ARYA_RESPONSIBILITIES.md)
- [Ankit — Static Analysis Responsibilities](team/ANKIT_RESPONSIBILITIES.md)
- [Aritri — Frontend & UX Responsibilities](team/ARITRI_RESPONSIBILITIES.md)
- [GitHub Collaboration Workflow](team/GITHUB_COLLABORATION.md) — Branching, commits, PRs, conflict resolution.

### 4. Development & QA
- [Implementation Roadmap](development/IMPLEMENTATION_ROADMAP.md) — Dependency order + realistic 2-hour hackathon timeline.
- [Phase-by-Phase Tasks](development/PHASE_BY_PHASE_TASKS.md) — Phases 0–6 with per-developer tasks, blockers, and handoffs.
- [Integration Guide](development/INTEGRATION_GUIDE.md) — Connecting Ankit → Arya → Aritri.
- [Testing Strategy](development/TESTING_STRATEGY.md) — Unit, contract, integration, E2E, and demo dataset checks.
- [Definition of Done](development/DEFINITION_OF_DONE.md) — Exit criteria per module and for the MVP.

### 5. Diagrams
- [System Architecture Diagram](diagrams/SYSTEM_ARCHITECTURE.md)
- [Application Workflow Diagram](diagrams/APPLICATION_WORKFLOW.md)
- [AI Agent Workflow Diagram](diagrams/AI_AGENT_WORKFLOW.md)
- [Static Analysis Workflow Diagram](diagrams/STATIC_ANALYSIS_WORKFLOW.md)
- [GitHub Workflow Diagram](diagrams/GITHUB_WORKFLOW.md)

### Reference
- [API Contract (v1 — Proposed)](api/API_CONTRACT.md) — Full endpoint specs and JSON examples.
