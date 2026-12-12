"""AI Review Coordinator interface stub (Owner: Arya).

TODO (Arya): Wire the 4 specialist passes behind `AIReviewCoordinator`:
  1. statement_auditor.py
  2. editorial_reviewer.py
  3. difficulty_calibrator.py
  4. edge_case_analyst.py
"""

from app.schemas.analysis import AIAnalysisResult
from app.schemas.problem import ProblemInput


class AIReviewCoordinator:
    """Coordinates bounded AI specialist passes over a single LLMProvider."""

    async def run(self, problem: ProblemInput) -> AIAnalysisResult:
        return AIAnalysisResult(
            status="skipped",
            findings=[],
            difficulty=None,
            edge_cases=[],
            specialist_statuses={
                "statement_auditor": "skipped",
                "editorial_reviewer": "skipped",
                "difficulty_calibrator": "skipped",
                "edge_case_analyst": "skipped",
            },
            warnings=["AI review specialists are not yet implemented (Arya)."],
        )
