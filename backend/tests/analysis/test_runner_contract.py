"""Contract smoke test for Module B: run_static_checks(problem) (Owner: Ankit)."""

import json
from pathlib import Path

from app.analysis import run_static_checks
from app.schemas.analysis import StaticAnalysisResult
from app.schemas.problem import ProblemInput


def test_run_static_checks_matches_shared_contract() -> None:
    example_path = Path(__file__).resolve().parents[3] / "examples" / "flawed_problem.json"
    problem = ProblemInput.model_validate(json.loads(example_path.read_text(encoding="utf-8")))

    result = run_static_checks(problem)

    assert isinstance(result, StaticAnalysisResult)
    assert result.complexity_assessment.expected_time_complexity == problem.expected_time_complexity
