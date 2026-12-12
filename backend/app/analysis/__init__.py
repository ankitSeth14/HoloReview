"""Module B — Static Analysis & Technical Validation (Owner: Ankit).

Public entry point: `run_static_checks(problem: ProblemInput) -> StaticAnalysisResult`
Must remain independent of `app.ai`, `app.api`, and `app.services`.
"""

from app.analysis.runner import run_static_checks

__all__ = ["run_static_checks"]
