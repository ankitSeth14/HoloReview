# Diagram — AI Agent / Specialist Workflow

See [AI Analysis Workflow](../workflow/AI_ANALYSIS_WORKFLOW.md).

```mermaid
flowchart TD
    IN["Validated ProblemInput"]
    COORD["AIReviewCoordinator\nWraps untrusted text in <problem_data> tags"]
    S1["Statement Auditor\n(ambiguity, I/O gaps)"]
    S2["Editorial Reviewer\n(proof/complexity gaps; skip if empty)"]
    S3["Difficulty Calibrator\n(rating band, tags, confidence)"]
    S4["Edge-Case Analyst\n(adversarial/boundary inputs)"]
    LLM["LLMProvider Interface\n(Mock | Gemini | OpenAI via .env)"]
    VAL["Pydantic Structured Validation\n(1 retry on malformed output)"]
    TAG["Tag source='ai'\nverification_status='ai_suggested'"]
    OUT["AIAnalysisResult\n(findings, difficulty, edge_cases, specialist_statuses)"]

    IN --> COORD
    COORD --> S1
    COORD --> S2
    COORD --> S3
    COORD --> S4
    S1 --> LLM
    S2 --> LLM
    S3 --> LLM
    S4 --> LLM
    LLM --> VAL
    VAL --> TAG
    TAG --> OUT
```
