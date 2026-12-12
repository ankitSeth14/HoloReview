# HOLOREVIEW — API Contract (v1)

This document is the **single source of truth** shared between:
- **Arya** (`backend/app/schemas/`, `backend/app/api/`)
- **Ankit** (`backend/app/analysis/`)
- **Aritri** (`frontend/src/types/audit.ts`, `frontend/src/services/auditApi.ts`)

Base URL (local dev): `http://localhost:8000`
Content-Type: `application/json`

---

## 1. Endpoints Overview

| Method | Path | Description | Success Status |
|---|---|---|---|
| `GET` | `/api/health` | Service liveness & configuration status (no secrets). | `200 OK` |
| `POST` | `/api/audit` | Submit a problem for full static + AI audit. | `200 OK` |
| `GET` | `/api/audit/{audit_id}` | Retrieve a previously generated audit report. | `200 OK` |

---

## 2. `GET /api/health`

### Response (`200 OK`)
```json
{
  "status": "ok",
  "service": "holoreview-backend",
  "version": "0.1.0",
  "ai_provider_configured": true,
  "ai_provider": "gemini"
}
```

---

## 3. `POST /api/audit`

### Request Schema (`AuditRequest`)

| Field | Type | Required | Validation / Constraints |
|---|---|---|---|
| `title` | `string` | Yes | 3–200 chars |
| `statement` | `string` | Yes | 10–20,000 chars |
| `input_format` | `string` | Yes | 1–5,000 chars |
| `output_format` | `string` | Yes | 1–5,000 chars |
| `constraints` | `string` | Yes | 1–5,000 chars |
| `samples` | `SampleCase[]` | Yes | 1–20 items; each has `input` (str) & `output` (str) |
| `intended_algorithm` | `string` | Yes | 1–2,000 chars |
| `expected_time_complexity` | `string` | Yes | 1–200 chars (e.g. `O(N log N)`) |
| `expected_space_complexity` | `string` | Yes | 1–200 chars (e.g. `O(N)`) |
| `reference_implementation` | `string \| null` | No | Max 20,000 chars (never executed) |
| `editorial` | `string \| null` | No | Max 20,000 chars |
| `time_limit_seconds` | `number` | No | Default `1.0`; range `0.1–30.0` |
| `memory_limit_mb` | `integer` | No | Default `256`; range `16–4096` |
| `options` | `AuditOptions` | No | `{ "include_ai": true, "include_static": true }` |

### Example Request
```json
{
  "title": "Maximum Pair Product",
  "statement": "Given an array of N integers, find the maximum product of two distinct elements.",
  "input_format": "First line contains N. Second line contains N space-separated integers A_i.",
  "output_format": "Print a single integer — the maximum product.",
  "constraints": "1 <= N <= 200000\n-10^9 <= A_i <= 10^9",
  "samples": [
    { "input": "4\n1 5 2 3", "output": "15" }
  ],
  "intended_algorithm": "Brute force nested loop checking all pairs (i, j)",
  "expected_time_complexity": "O(N^2)",
  "expected_space_complexity": "O(N)",
  "reference_implementation": "int best = 0;\nfor (int i = 0; i < n; i++) for (int j = i+1; j < n; j++) best = max(best, a[i]*a[j]);",
  "editorial": "Check all pairs and return the maximum.",
  "time_limit_seconds": 1.0,
  "memory_limit_mb": 256
}
```

---

### Response Schema (`AuditResponse`)

| Field | Type | Description |
|---|---|---|
| `audit_id` | `string` | Unique identifier (e.g. `aud_01j...`). |
| `status` | `"completed" \| "partial" \| "failed"` | `partial` if one engine failed/skipped but usable results exist. |
| `difficulty` | `DifficultyAssessment \| null` | Estimated rating band, tags, rationale, confidence. |
| `summary` | `AuditSummary` | Total counts by severity/source and short executive overview. |
| `findings` | `Finding[]` | Sorted list of normalised findings from static and AI engines. |
| `edge_cases` | `EdgeCase[]` | Recommended boundary and adversarial test cases. |
| `complexity_assessment` | `ComplexityAssessment` | Parsed complexities, estimated operations, TL risk. |
| `recommendations` | `string[]` | Prioritised action items for the problem setter. |
| `verification_metadata` | `VerificationMetadata` | Engine status, specialist outcomes, warnings, timestamps, durations. |

### `Finding` Schema

| Field | Type | Allowed Values / Rules |
|---|---|---|
| `id` | `string` | Unique within report (e.g. `fnd_001`) |
| `category` | `string` | `statement`, `constraints`, `complexity`, `overflow`, `samples`, `editorial`, `edge_case`, `technical_risk` |
| `severity` | `string` | `critical`, `high`, `medium`, `low`, `info` |
| `title` | `string` | Concise issue summary |
| `evidence` | `string` | Concrete excerpt, calculation, or parsed bound |
| `explanation` | `string` | Why this matters for problem correctness or fairness |
| `recommendation` | `string` | Specific fix for the problem setter |
| `source` | `string` | `"static"` or `"ai"` |
| `confidence` | `number` | `0.0` to `1.0` (`1.0` for verified deterministic checks) |
| `verification_status` | `string` | `"verified_deterministic"`, `"heuristic_warning"`, `"requires_manual_verification"`, `"ai_suggested"` |

### Example Successful Response (`200 OK`)
```json
{
  "audit_id": "aud_7f3c9b12",
  "status": "completed",
  "difficulty": {
    "estimated_rating_range": "800–1000",
    "band": "easy",
    "confidence": 0.78,
    "prerequisite_tags": ["sorting", "greedy", "integer overflow"],
    "rationale": "Finding the max product of two elements reduces to tracking the two largest and two smallest values."
  },
  "summary": {
    "overall_verdict": "Needs Revision",
    "overview": "Multiple critical issues found: N=1 edge case violation, O(N^2) TLE risk, and 32-bit integer overflow.",
    "total_findings": 3,
    "counts_by_severity": { "critical": 2, "high": 1, "medium": 0, "low": 0, "info": 0 },
    "counts_by_source": { "static": 3, "ai": 0 }
  },
  "findings": [
    {
      "id": "fnd_001",
      "category": "complexity",
      "severity": "critical",
      "title": "O(N^2) likely exceeds time limit for N = 200,000",
      "evidence": "N <= 200000 with O(N^2) gives ~4.0e10 operations vs ~1.0e8 budget (1.0s).",
      "explanation": "A nested loop solution will receive TLE on maximal test cases.",
      "recommendation": "Use an O(N) single-pass or O(N log N) sorting solution, or lower N <= 10^4.",
      "source": "static",
      "confidence": 0.95,
      "verification_status": "heuristic_warning"
    },
    {
      "id": "fnd_002",
      "category": "overflow",
      "severity": "critical",
      "title": "Product A_i * A_j overflows 32-bit signed integer",
      "evidence": "(-10^9) * (-10^9) = 10^18 > 2^31 - 1 (2,147,483,647).",
      "explanation": "Reference snippet uses `int` which causes signed integer overflow (undefined behavior in C++).",
      "recommendation": "Use 64-bit signed integer (`long long` / `int64_t`) for products and `best`.",
      "source": "static",
      "confidence": 1.0,
      "verification_status": "verified_deterministic"
    },
    {
      "id": "fnd_003",
      "category": "constraints",
      "severity": "high",
      "title": "Constraint allows N = 1 for a problem requiring two distinct elements",
      "evidence": "constraints: `1 <= N <= 200000`; statement: `two distinct elements`.",
      "explanation": "No pair of distinct elements exists when N = 1.",
      "recommendation": "Tighten lower bound to `2 <= N <= 200000`.",
      "source": "static",
      "confidence": 1.0,
      "verification_status": "verified_deterministic"
    }
  ],
  "edge_cases": [
    {
      "title": "Two large negative numbers",
      "input_example": "3\n-1000000000 -1000000000 5",
      "expected_issue": "Greedy tracking only top 2 positives returns -5e9 instead of 1e18.",
      "source": "ai"
    }
  ],
  "complexity_assessment": {
    "expected_time_complexity": "O(N^2)",
    "expected_space_complexity": "O(N)",
    "estimated_max_operations": 40000000000,
    "time_limit_budget_ops": 100000000,
    "verdict": "likely_tle",
    "notes": ["Estimated operations exceed 1.0s heuristic budget by ~400x."]
  },
  "recommendations": [
    "Tighten constraint to 2 <= N <= 200000.",
    "Switch reference implementation and editorial guidance to 64-bit integers.",
    "Update intended algorithm to O(N) tracking of min/max pairs."
  ],
  "verification_metadata": {
    "static_engine_status": "completed",
    "ai_engine_status": "completed",
    "specialist_statuses": {
      "statement_auditor": "completed",
      "editorial_reviewer": "completed",
      "difficulty_calibrator": "completed",
      "edge_case_analyst": "completed"
    },
    "warnings": [],
    "created_at": "2026-12-12T09:15:00Z",
    "duration_ms": 1420
  }
}
```

---

## 4. `GET /api/audit/{audit_id}`

Returns the stored `AuditResponse` (`200 OK`) or `404 Not Found` using `ErrorResponse`.

---

## 5. Error Response Schema (`ErrorResponse`)

All `4xx` / `5xx` responses use a uniform JSON envelope:

```json
{
  "error_code": "VALIDATION_ERROR",
  "message": "Request payload failed validation.",
  "details": [
    { "field": "samples", "issue": "List should have at least 1 item." }
  ],
  "request_id": "req_a1b2c3d4"
}
```

| HTTP Status | `error_code` | Cause |
|---|---|---|
| `400` | `BAD_REQUEST` | Malformed JSON or invalid option combination |
| `404` | `AUDIT_NOT_FOUND` | Unknown `audit_id` |
| `413` | `PAYLOAD_TOO_LARGE` | Request exceeds size limit |
| `422` | `VALIDATION_ERROR` | Pydantic schema validation failure |
| `500` | `INTERNAL_ERROR` | Unexpected server error (no secrets/traces exposed) |
| `502` | `AI_PROVIDER_ERROR` | Returned only if `include_static=false` and AI provider fails |
