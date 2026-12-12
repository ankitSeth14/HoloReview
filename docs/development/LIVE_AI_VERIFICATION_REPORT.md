# HOLOREVIEW — Live AI Provider Verification & Audit Quality Report

**Branch:** `main` (integrated backend: Arya AI engine + Ankit deterministic static analysis)
**Date:** 2026-12-12
**Live Provider Status:** **BLOCKED — NO LIVE API CREDENTIALS CONFIGURED**
**Final Verdict:** **CONDITIONALLY READY**

---

## 1. Executive Summary & Blocker Statement

Live external LLM verification could **not** be executed in this environment because no live provider credentials are configured:

- `backend/.env` does not exist.
- No `LLM_*`, `GEMINI_*`, `OPENAI_*`, or `GOOGLE_API_KEY` environment variables are set in the shell.
- Effective runtime settings loaded by `app.core.config.Settings`:
  - `llm_provider`: `"mock"`
  - `llm_model`: `"gemini-2.0-flash"`
  - `llm_base_url_set`: `False`
  - `llm_api_key_set`: `False`
  - `ai_provider_configured`: `True` (because `mock` is selected)
  - `llm_timeout_seconds`: `30.0`
  - `llm_max_retries`: `1`
  - `llm_max_response_bytes`: `131072`

**No live LLM API calls were made, and no live provider results are fabricated in this report.** All adapter, reliability, orchestration, and regression checks below were verified using deterministic mocks and `httpx.MockTransport`.

---

## 2. Provider Configuration Inspection

Both live provider adapters remain intact and ready for configuration without code changes:

- **`GeminiProvider`** (`backend/app/ai/providers/gemini.py`): Uses Google Gemini REST `generateContent` over HTTPS with `x-goog-api-key` header authentication (never placed in the URL query string), JSON response MIME type, streaming byte-limit enforcement, `finishReason` safety checks, and secret redaction.
- **`OpenAIProvider`** (`backend/app/ai/providers/openai.py`): Uses OpenAI / OpenAI-compatible `/chat/completions` with `Authorization: Bearer` header authentication, `response_format: {"type": "json_object"}`, streaming byte-limit enforcement, `finish_reason` filtering checks, and secret redaction.
- **`create_llm_provider()`** (`backend/app/ai/providers/factory.py`): Fails fast with `AIProviderNotConfiguredError` when `gemini`, `openai`, or `openai_compatible` is selected with an empty `LLM_API_KEY`, or when an unsupported provider name is supplied.

To run live verification once credentials are available:

```bash
cd backend
cp .env.example .env
# Set LLM_PROVIDER=gemini (or openai) and LLM_API_KEY=<your-key>
# Optional: set LLM_MODEL and LLM_BASE_URL
uvicorn app.main:app --port 8000
```

Then submit `examples/flawed_problem.json` and the *Maximum Subarray Sum* payload to `POST http://localhost:8000/api/audit` and inspect `verification_metadata.warnings` (the mock-provider warning must be absent).

---

## 3. Integrated `POST /api/audit` Execution Evidence (Offline `mock` Mode)

With both engines integrated on `main` (and `LLM_PROVIDER=mock`), `POST /api/audit` on the *Maximum Subarray Sum* payload (`1 <= N <= 200000`, `-10^9 <= A_i <= 10^9`, non-empty contiguous subarray, intentionally incorrect sample output `"99"`, declared `O(N^2)` complexity, brief editorial) returned:

- **HTTP Status:** `200 OK`
- **Overall `status`:** `"completed"`
- **`verification_metadata.static_engine_status`:** `"completed"`
- **`verification_metadata.ai_engine_status`:** `"completed"`
- **`verification_metadata.specialist_statuses`:** all 4 specialists (`statement_auditor`, `editorial_reviewer`, `difficulty_calibrator`, `edge_case_analyst`) `"completed"`
- **`verification_metadata.warnings`:** `["AI analysis used deterministic MockLLMProvider (not a live LLM review)."]`
- **`summary`:** `overall_verdict="Needs Revision"`, `total_findings=6`, `counts_by_severity={"critical": 1, "high": 1, "medium": 2, "low": 2, "info": 0}`, `counts_by_source={"static": 2, "ai": 4}`
- **`complexity_assessment`:** `estimated_max_operations=40000000000`, `time_limit_budget_ops=100000000`, `verdict="likely_tle"`

Representative findings observed:

| ID | Source | Verification Status | Category | Severity | Title |
|---|---|---|---|---|---|
| `fnd_001` | `static` | `verified_deterministic` | `complexity` | `critical` | `Claimed O(n^2) complexity infeasible for N <= 200,000` |
| `fnd_002` | `static` | `verified_deterministic` | `overflow` | `high` | `32-bit signed integer overflow risk` (`2.00e+14`) |
| `fnd_003` | `ai` | `ai_suggested` | `editorial` | `medium` | `Editorial appears brief and omits correctness justification` |
| `fnd_004` | `ai` | `ai_suggested` | `editorial` | `medium` | `Editorial does not justify time or space complexity against limits` |
| `fnd_005` | `ai` | `ai_suggested` | `statement` | `low` | `Confirm non-empty subarray behavior on all-negative inputs is clear` |
| `fnd_006` | `ai` | `ai_suggested` | `statement` | `low` | `Check whether uniqueness or tie-breaking assumptions are stated` |

---

## 4. AI Output Quality Assessment

**Scope disclaimer:** Because no live LLM key was configured, quality assessment below applies to the **verified contract/pipeline behavior under `MockLLMProvider`**. Live semantic quality (nuance, hallucination rate, quotation fidelity, and difficulty calibration accuracy on real Gemini/OpenAI outputs) remains **unverified** until executed with real credentials.

| Quality Dimension | Current Status | Evidence / Assessment |
|---|---|---|
| **Relevance of findings** | Partial (mock only) | `fnd_003`–`fnd_005` are directly relevant to the brief editorial, `O(N^2)` gap, and all-negative non-empty subarray pitfall. `fnd_006` (tie-breaking) is a generic heuristic check. |
| **Accuracy of supporting evidence** | Verified (schema/pipeline) | Excerpts are drawn directly from supplied fields; no fabricated quotes. Live LLM hallucination resistance still requires real-provider evaluation. |
| **Specificity of recommendations** | Partial (mock only) | Recommendations are concrete and actionable (correctness sketch, complexity analysis, clarifying all-negative behavior). |
| **Difficulty justification** | Partial (mock only) | Correctly labels `900-1200` (`easy`) as *"not an official Codeforces or AtCoder rating"* with prerequisite tags (`implementation`, `dynamic programming`, `prefix sums`, `integer arithmetic`). Real difficulty calibration accuracy requires live LLM runs across diverse problems. |
| **Edge-case relevance** | Verified (mock only) | Suggests `Single-element input (N = 1)`, `All-negative array for non-empty subarray`, and `Duplicate and zero values`, explicitly marked *"unverified against setter tests"*. |
| **Duplicate findings** | Verified | No duplicate findings emitted; static/AI deduplication preserves deterministic static proof (`test_post_and_get_audit_end_to_end_with_dedup`, `test_jaccard_dedup_keeps_distinct_specific_findings`). |
| **Unsupported claims** | Verified | All AI findings are forced to `source="ai"` and `verification_status="ai_suggested"`. Mock disclaimer warning is always emitted. |
| **Invalid structured responses** | Verified | Invalid JSON, non-finite JSON (`NaN`/`Infinity`), missing required fields, and oversized bodies are rejected with retry-once on malformed JSON. |

---

## 5. Provider Reliability Verification (Automated)

| Failure Mode | Verified Behavior | Covering Test(s) |
|---|---|---|
| Missing / unknown provider credentials | Raises `AIProviderNotConfiguredError`; coordinator returns `skipped` with warning | `test_factory_rejects_missing_api_key_for_live_providers`, `test_factory_rejects_unknown_provider`, `test_unconfigured_provider_returns_skipped_with_warning`, `test_generate_structured_checks_is_configured` |
| Invalid credentials (`401`/`403`) | Raises `AIProviderAuthError` without exposing API key | `test_gemini_provider_handles_401_429_500_without_leaking_key`, `test_openai_provider_handles_401_429_and_content_filter` |
| Rate limiting (`429`) | Raises `AIProviderRateLimitError` without exposing API key | `test_gemini_provider_handles_401_429_500_without_leaking_key`, `test_openai_provider_handles_401_429_and_content_filter` |
| Provider timeout | Per-call `AIProviderTimeoutError` and coordinator `overall_timeout_seconds` return `failed` with warning | `test_provider_timeout_raises_timeout_error`, `test_coordinator_overall_timeout_marks_failed` |
| Malformed / non-standard / oversized output | Rejected safely; retries once on malformed JSON; blocks `SAFETY` / `content_filter` | `test_validate_structured_response_rejects_invalid_json`, `test_validate_structured_response_rejects_missing_required_fields`, `test_validate_structured_response_rejects_nan_and_infinity`, `test_validate_structured_response_rejects_oversized_payload`, `test_provider_retries_once_on_malformed_json_and_succeeds`, `test_gemini_provider_rejects_safety_blocked_and_oversized_responses` |
| Partial specialist failure | Marks exact failed specialist `"failed"`, sets `ai_engine_status="partial"` | `test_individual_specialist_failure_marks_partial` |
| Provider unavailable / network error | Redacts credentials; returns `200 partial` when static succeeds, `502 AI_PROVIDER_ERROR` when `include_static=false` | `test_openai_provider_network_error_redacts_secret`, `test_ai_failure_with_static_enabled_returns_partial_200`, `test_ai_only_failure_returns_502_error_response` |

---

## 6. Sample Semantic Validation Limitation

Sample semantic validation is **not currently implemented**:

- `backend/app/analysis/checks/samples.py` checks only whether sample pairs exist and have non-empty `input`/`output` strings.
- It does **not** mathematically verify whether sample outputs are correct (for example, it does not detect that output `"99"` is wrong for `5\n-2 1 -3 4 -1` in the *Maximum Subarray Sum* demo).
- Submitted `reference_implementation` code is treated strictly as untrusted text and is **never executed** by the backend. No unsafe code execution was added.

---

## 7. Regression Test Results

Command: `cd backend && python3 -m pytest -v`

- **Collected:** 44
- **Passed:** 44
- **Failed:** 0
- **Skipped:** 0
- **Duration:** 0.39s

---

## 8. Final Verdict

**CONDITIONALLY READY**

**Evidence-based rationale:**
- The integrated backend (Arya's AI engine + Ankit's deterministic static analyzer) passes **44/44** automated tests cleanly in 0.39s, honors `API_CONTRACT.md`, isolates failures honestly, protects API credentials, and keeps AI findings clearly separated from deterministic findings.
- It is **CONDITIONALLY READY** (rather than `READY FOR FRONTEND INTEGRATION`) solely because **no live Gemini or OpenAI API key is configured in this environment**, so live LLM output quality and latency against a real external provider have not yet been verified. Once a real `LLM_API_KEY` is supplied and one live audit smoke test confirms clean structured outputs across all four specialists, the backend is ready for frontend integration.
