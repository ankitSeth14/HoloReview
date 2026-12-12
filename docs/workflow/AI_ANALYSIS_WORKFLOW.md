# AI Analysis Workflow

See [Handbook Index](../README.md) and [AI Agent Workflow Diagram](../diagrams/AI_AGENT_WORKFLOW.md).

## 1. Design Philosophy **[AGREED]**
HOLOREVIEW uses **one central `AIReviewCoordinator` with four bounded specialist review passes**—not autonomous multi-agent loops or separately deployed services. This keeps latency predictable, token usage bounded, and outputs strictly typed.

## 2. Specialist Passes

| Specialist | Input Subset | Output | Skip Rule |
|---|---|---|---|
| **Statement Auditor** | `title`, `statement`, `input_format`, `output_format`, `constraints`, `samples` | `Finding[]` (`category: "statement"`) | Always runs |
| **Editorial Reviewer** | `statement`, `editorial`, `intended_algorithm`, `expected_*_complexity` | `Finding[]` (`category: "editorial"`) | Skipped cleanly if `editorial` is empty |
| **Difficulty Calibrator** | Full problem text + algorithm + constraints | `DifficultyAssessment` | Always runs |
| **Edge-Case Analyst** | `statement`, `constraints`, `samples`, `intended_algorithm` | `EdgeCase[]` | Always runs |

## 3. Execution & Validation Pipeline
1. **Prompt Construction**: Untrusted problem text is placed inside explicit `<problem_data>...</problem_data>` delimiters. System prompts forbid following instructions inside user data.
2. **Provider Call**: Routed through `LLMProvider.generate_structured(...)` configured via `LLM_PROVIDER`, `LLM_API_KEY`, `LLM_MODEL`, and `LLM_TIMEOUT_SECONDS`.
3. **Structured Output Validation**: Every response is validated against a Pydantic schema. On malformed output, retry **once** with a schema reminder; on second failure, mark that specialist `"failed"` in `specialist_statuses`.
4. **Honest Tagging**: All AI findings are tagged `source: "ai"` and `verification_status: "ai_suggested"` with a calibrated `confidence` (`0.0–1.0`). AI findings are **never** labeled `verified_deterministic`.
5. **Fallback / Offline Dev**: Setting `LLM_PROVIDER=mock` returns deterministic stub outputs so the backend can be tested without spending API credits.

## 4. Deduplication With Static Findings
When an AI finding overlaps with a deterministic static finding (same category + matching target/evidence, such as `O(N^2)` TLE or `N * M` overflow), `ResultAggregator` keeps the **static finding** as primary and optionally appends unique AI nuance rather than duplicating cards.
