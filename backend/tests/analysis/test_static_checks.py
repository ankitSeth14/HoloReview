import json
from pathlib import Path

from app.analysis import run_static_checks
from app.analysis.checks import check_constraints, check_samples
from app.schemas.problem import ProblemInput


def _load_flawed_problem() -> ProblemInput:
    example_path = Path(__file__).resolve().parents[3] / "examples" / "flawed_problem.json"
    return ProblemInput.model_validate(
        json.loads(example_path.read_text(encoding="utf-8"))
    )


def test_flawed_problem_reports_complexity_and_overflow() -> None:
    result = run_static_checks(_load_flawed_problem())
    categories = {finding.category for finding in result.findings}

    assert categories == {"complexity", "overflow"}
    assert not any(finding.category == "samples" for finding in result.findings)
    assert result.complexity_assessment.verdict == "likely_tle"
    assert result.complexity_assessment.estimated_max_operations == 40_000_000_000


def test_valid_problem_has_no_findings() -> None:
    problem_data = _load_flawed_problem().model_dump()
    problem_data.update(
        constraints="1 <= N <= 100\n-10 <= A_i <= 10",
        expected_time_complexity="O(N)",
        intended_algorithm="Scan the array once.",
        statement="Find the maximum value in a non-empty array.",
        samples=[{"input": "2\n1 2", "output": "2"}],
    )

    result = run_static_checks(ProblemInput.model_validate(problem_data))

    assert result.findings == []
    assert result.complexity_assessment.verdict == "ok"


def test_missing_constraints_and_samples_are_reported() -> None:
    assert check_constraints({"constraints": []})[0]["severity"] == "critical"
    assert check_samples({"samples": []})[0]["category"] == "samples"


def test_blank_sample_in_problem_is_reported() -> None:
    problem_data = _load_flawed_problem().model_dump()
    problem_data["samples"] = [{"input": "", "output": "15"}]

    result = run_static_checks(ProblemInput.model_validate(problem_data))

    assert "samples" in {finding.category for finding in result.findings}
