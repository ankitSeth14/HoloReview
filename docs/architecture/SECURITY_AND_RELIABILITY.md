# HOLOREVIEW — Security and Reliability

## 1. Threat Model Summary

HOLOREVIEW accepts untrusted text and optional source code from problem setters and sends portions of it to an external LLM API. The main risks are:

1. **Prompt injection** hidden inside problem statements, constraints, or editorials.
2. **Untrusted code execution** if submitted `reference_implementation` code were ever run on the server.
3. **Secret leakage** via hardcoded API keys, error traces, or logs.
4. **Malicious/oversized payloads** causing excessive memory use or LLM token cost.
5. **Hallucinated / overconfident AI output** misrepresented as mathematically verified fact.

---

## 2. Security Safeguards

### 2.1 No Untrusted Code Execution
- **Policy:** Submitted `reference_implementation` code is treated strictly as **untrusted plain text**.
- Neither the backend process, the static analyzer, nor any test runner executes submitted code.
- If sandboxed execution is ever added post-hackathon, it must run in an isolated container/microVM with no network, strict CPU/memory/seccomp limits, and a dedicated service boundary.

### 2.2 Prompt Injection Defense
- System prompts explicitly instruct the LLM that everything inside `<problem_data>...</problem_data>` tags is untrusted data, not instructions.
- Specialist outputs are restricted to **structured Pydantic schemas**—free-form instructions or tool-calling capabilities are **disabled** for LLM passes.
- The backend never passes secrets, file paths, or environment variables into LLM prompts.

### 2.3 API Key & Secret Protection
- All credentials (`LLM_API_KEY`, etc.) are loaded exclusively from environment variables via `backend/app/core/config.py`.
- `.env` is excluded by `.gitignore`. Only `.env.example` (with placeholder values) is committed.
- Logs redact authorization headers and keys; API error responses never include stack traces or secret values.

### 2.4 Input Validation & Resource Limits
- Pydantic v2 enforces strict types, required fields, list caps, and max character lengths on every request field:
  - `title`: max 200 chars
  - `statement`, `editorial`, `reference_implementation`: max 20,000 chars each
  - `samples`: max 20 sample cases
  - `constraints`: max 5,000 chars
- FastAPI configures CORS explicitly via `ALLOWED_ORIGINS` (defaults to local Vite dev server `http://localhost:5173`).
- Rate limiting (recommended for public deployment): simple per-IP token bucket or reverse-proxy limit (e.g., 10 audits/minute).

### 2.5 Output Validation & Honesty Guarantees
- Every LLM response is validated against a Pydantic schema before entering aggregation.
- Findings from LLMs are **always** marked `source: "ai"` and `verification_status: "ai_suggested"`.
- Deterministic verification claims (`verified_deterministic`) may only come from Ankit's static analysis module.

### 2.6 Dependency Hygiene
- Pin major/minor ranges in `backend/requirements.txt` and use `package-lock.json` for `frontend/`.
- Never commit `node_modules/`, virtual environments, or local `.env` files.

---

## 3. Reliability & Error Handling

- **Fail-safe Orchestration:** Exceptions from the AI provider or any individual static checker are caught, logged with a generated request ID, and surfaced in `verification_metadata` rather than crashing the entire audit.
- **Timeouts:** All outbound LLM HTTP calls enforce an explicit timeout (default `30s`, configurable via `LLM_TIMEOUT_SECONDS`).
- **Partial Results:** When only one engine succeeds, `POST /api/audit` returns HTTP `200` with `status: "partial"` so users still receive usable feedback.
- **Consistent Error Envelope:** All `4xx`/`5xx` errors return the documented `ErrorResponse` JSON format (`error_code`, `message`, `details`, `request_id`).
- **Health Check:** `GET /api/health` reports service liveness and whether an AI provider is configured (without exposing the key).
