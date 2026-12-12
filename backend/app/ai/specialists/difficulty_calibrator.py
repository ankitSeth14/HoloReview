"""Difficulty Calibrator specialist (Owner: Arya)."""

from app.ai.prompts import BASE_SECURITY_POLICY, wrap_problem_data
from app.ai.providers.base import LLMProvider
from app.ai.specialists.schemas import DifficultyCalibrationOutput
from app.schemas.analysis import DifficultyAssessment
from app.schemas.problem import ProblemInput

SYSTEM_PROMPT = (
    f"{BASE_SECURITY_POLICY}\n\n"
    "ROLE: Competitive Programming Difficulty Calibrator.\n"
    "Estimate an approximate difficulty band and rating range based on:\n"
    "- Required algorithmic concepts and how many concepts interact.\n"
    "- Prerequisite knowledge.\n"
    "- Reasoning / proof complexity.\n"
    "- Implementation complexity and edge-case burden.\n"
    "- Algorithmic optimization requirements given the constraints.\n"
    "CALIBRATION RULES:\n"
    "- Always return a range (e.g. '800-1100'), never false single-number precision.\n"
    "- Never claim the estimate is an official Codeforces or AtCoder rating.\n"
    "- Explicitly justify the band and uncertainty inside `rationale`.\n"
    "Return JSON: {\"estimated_rating_range\": \"800-1100\", "
    "\"band\": \"beginner|easy|medium|hard|expert|unknown\", "
    "\"confidence\": 0.0-1.0, \"prerequisite_tags\": [\"...\"], \"rationale\": \"...\"}"
)


async def run_difficulty_calibrator(
    problem: ProblemInput,
    provider: LLMProvider,
) -> DifficultyAssessment:
    """Estimate problem difficulty with justified rationale and prerequisite concepts."""
    payload = {
        "title": problem.title,
        "statement": problem.statement,
        "input_format": problem.input_format,
        "output_format": problem.output_format,
        "constraints": problem.constraints,
        "intended_algorithm": problem.intended_algorithm,
        "expected_time_complexity": problem.expected_time_complexity,
        "expected_space_complexity": problem.expected_space_complexity,
        "editorial": problem.editorial or "",
        "time_limit_seconds": problem.time_limit_seconds,
        "memory_limit_mb": problem.memory_limit_mb,
    }
    user_prompt = wrap_problem_data(
        payload,
        "Estimate the difficulty band, approximate rating range (clearly non-official), "
        "prerequisite tags, calibrated confidence, and justified rationale citing the deciding factors.",
    )
    output = await provider.generate_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        response_schema=DifficultyCalibrationOutput,
        schema_name="DifficultyCalibrationOutput",
    )
    return output.to_canonical()
