# Ankit — Static Analysis & Technical Validation Responsibilities

**Branch:** `feat/static-analysis` | **Owned Paths:** `backend/app/analysis/`, `backend/tests/analysis/`

## 1. Exact First Task (Once Team Approves Handbook)
Implement `constraint_validator.py` and `sample_validator.py` inside `backend/app/analysis/` and add unit tests against `examples/flawed_problem.json` in `backend/tests/analysis/`.

## 2. Core Implementation Deliverables
1. **Constraint Validator** (`constraint_validator.py`) — Parse numeric bounds, detect inverted ranges (`min > max`), missing bounds, and suspicious `N=0`/`N=1` limits for pair/distinct-element problems.
2. **Sample Input Validator** (`sample_validator.py`) — Detect empty samples, malformed line/token counts, and sample values violating constraints.
3. **Sample Output Boundary** — Check presence and basic formatting only; do **not** execute code to verify sample answer correctness.
4. **Complexity Analyzer** (`complexity_analyzer.py`) — Parse Big-O time/space strings and flag obvious mismatches against `intended_algorithm`.
5. **Operation Count Estimator** (`operation_estimator.py`) — Estimate worst-case operations from upper bounds against `~10^8 ops/s * time_limit_seconds`.
6. **Integer Overflow Detector** (`overflow_detector.py`) — Detect 32-bit/64-bit signed overflow from constraint arithmetic and flag risky `int` usage in `reference_implementation` text (never execute it).
7. **Technical Risk Detector** (`risk_detector.py`) — Flag fast I/O needs, recursion depth risks, floating-point precision, and modulo pitfalls.
8. **Static Result Aggregator & Runner** (`aggregator.py`, `runner.py`) — Wire all checkers into `run_static_checks(problem: ProblemInput) -> StaticAnalysisResult` with per-checker exception isolation.
9. **Automated Test Suite** (`backend/tests/analysis/`) — Cover flawed fixtures (`examples/flawed_problem.json`), valid baseline problems, empty/weird inputs, and contract validation.

## 3. Do Not Modify
- `backend/app/ai/`, `api/`, `services/`, `core/` (Arya's domain)
- `frontend/` (Aritri's domain)

## 4. Acceptance Criteria
- `pytest backend/tests/analysis` passes completely offline (no AI key, no running server).
- Zero imports from `app.ai`, `app.api`, or `app.services`.
- Every finding accurately sets `verification_status` (`verified_deterministic`, `heuristic_warning`, or `requires_manual_verification`).
- On `examples/flawed_problem.json`, detects at minimum: `N=1` constraint issue, `O(N^2)` TLE risk for `N=200000`, and 32-bit overflow for `(-10^9)^2`.
