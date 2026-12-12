# Diagram — Static Analysis Workflow

See [Static Analysis Workflow](../workflow/STATIC_ANALYSIS_WORKFLOW.md).

```mermaid
flowchart LR
    IN["ProblemInput"]
    RUN["run_static_checks(problem)\n(runner.py — fault isolation)"]
    C1["Constraint Validator"]
    C2["Sample Input Validator"]
    C3["Sample Output Format Boundary"]
    C4["Complexity Analyzer"]
    C5["Operation Count Estimator"]
    C6["Integer Overflow Detector"]
    C7["Technical Risk Detector"]
    AGG["Static Result Aggregator\nSets verification_status:\n• verified_deterministic\n• heuristic_warning\n• requires_manual_verification"]
    OUT["StaticAnalysisResult\n(source='static', offline)"]

    IN --> RUN
    RUN --> C1
    RUN --> C2
    RUN --> C3
    RUN --> C4
    RUN --> C5
    RUN --> C6
    RUN --> C7
    C1 --> AGG
    C2 --> AGG
    C3 --> AGG
    C4 --> AGG
    C5 --> AGG
    C6 --> AGG
    C7 --> AGG
    AGG --> OUT
```
