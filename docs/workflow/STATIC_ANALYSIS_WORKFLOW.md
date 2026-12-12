# Static Analysis Workflow

See [Handbook Index](../README.md) and [Static Analysis Workflow Diagram](../diagrams/STATIC_ANALYSIS_WORKFLOW.md).

## 1. Standalone Public Contract **[PROPOSED]**
```python
run_static_checks(problem: ProblemInput) -> StaticAnalysisResult
```
Owner: **Ankit** (`backend/app/analysis/runner.py`).
- Zero dependency on FastAPI, `app.ai`, `app.services`, or any network/LLM key.
- Must **never** execute submitted `reference_implementation` code.

## 2. Check Pipeline Order
1. **Constraint Validator** — Extracts variable bounds (`N`, `M`, `A_i`, `T`, etc.), flags inverted bounds (`min > max`), missing bounds, and suspicious `N=0` / `N=1` edge cases when text references pairs/distinct elements.
2. **Sample Input Validator** — Checks sample emptiness, line/token counts, and whether numeric sample values respect parsed constraints.
3. **Sample Output Review (Boundary Only)** — Verifies sample output is present, non-empty, and matches basic format cues (e.g., single integer vs array). Does **not** verify algorithmic correctness of sample outputs.
4. **Complexity Analyzer** — Parses `expected_time_complexity` and `expected_space_complexity` into normalized growth classes and checks basic mismatches against `intended_algorithm`.
5. **Operation Count Estimator** — Estimates worst-case operations from upper bounds + Big-O against a heuristic budget (`~10^8 ops/sec * time_limit_seconds`).
6. **Integer Overflow Detector** — Checks products/sums/powers against signed 32-bit (`2,147,483,647`) and 64-bit (`9.22 × 10^18`) limits, and scans reference text for risky `int` declarations.
7. **Technical Risk Detector** — Flags fast I/O requirements, deep recursion stack risks, floating-point precision hazards, and modulo overflow patterns.
8. **Static Result Aggregator** — Normalises every finding with `source: "static"`, appropriate `confidence`, and exact `verification_status`.

## 3. Verification Boundary Table

| Check Type | `verification_status` | Typical `confidence` |
|---|---|---|
| Empty sample, `min > max`, sample value outside bound, `max_a * max_b > 2^31 - 1` | `verified_deterministic` | `1.0` |
| `O(N^2)` at `N = 2e5` vs 1s TL, fast I/O recommendation, recursion depth risk | `heuristic_warning` | `0.7 – 0.95` |
| Ambiguous constraint phrasing, `int` pattern in unparsed code snippet, float equality | `requires_manual_verification` | `0.5 – 0.8` |

## 4. Fault Isolation
`runner.py` wraps each checker call in a `try/except` block. If one checker raises an unexpected error, it appends a warning to `StaticAnalysisResult.warnings` and continues running the remaining checkers.
