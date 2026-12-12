"""Editorial Reviewer specialist (Owner: Arya)."""

from app.ai.prompts import BASE_SECURITY_POLICY, wrap_problem_data
from app.ai.providers.base import LLMProvider
from app.ai.specialists.schemas import EditorialReviewOutput
from app.schemas.findings import Finding
from app.schemas.problem import ProblemInput

SYSTEM_PROMPT = (
    f"{BASE_SECURITY_POLICY}\n\n"
    "ROLE: Competitive Programming Editorial Reviewer.\n"
    "Audit the provided editorial against the problem statement, intended algorithm, and expected complexities:\n"
    "1. Whether the intended algorithm is clearly explained.\n"
    "2. Whether important logical, proof, or implementation steps are missing.\n"
    "3. Whether the editorial matches the actual problem requirements and constraints.\n"
    "4. Whether proof/correctness reasoning is adequately justified or contains unsupported leaps.\n"
    "5. Whether time and space complexity explanations are justified.\n"
    "QUALITY RULES:\n"
    "- Explicitly distinguish MISSING explanation/omitted justification from ACTUAL INCORRECT reasoning.\n"
    "- Do NOT claim an editorial is mathematically proven or provably wrong without concrete evidence.\n"
    "- Quote exact supporting excerpts from <problem_data> in `evidence`.\n"
    "- Do NOT assign 'critical' or 'high' severity to uncertain guesses (confidence < 0.5).\n"
    "Return JSON: {\"findings\": [{\"category\": \"editorial\", \"severity\": \"critical|high|medium|low|info\", "
    "\"title\": \"...\", \"evidence\": \"...\", \"explanation\": \"...\", \"recommendation\": \"...\", "
    "\"confidence\": 0.0-1.0}]}"
)


async def run_editorial_reviewer(problem: ProblemInput, provider: LLMProvider) -> list[Finding]:
    """Review editorial completeness, proof gaps, and consistency with the problem."""
    if not problem.editorial or not problem.editorial.strip():
        return []

    payload = {
        "title": problem.title,
        "statement": problem.statement,
        "constraints": problem.constraints,
        "intended_algorithm": problem.intended_algorithm,
        "expected_time_complexity": problem.expected_time_complexity,
        "expected_space_complexity": problem.expected_space_complexity,
        "editorial": problem.editorial,
    }
    user_prompt = wrap_problem_data(
        payload,
        "Evaluate the editorial for completeness, proof/reasoning gaps, unsupported assumptions, "
        "and mismatches with the problem statement or declared complexities. Distinguish missing "
        "explanations from incorrect reasoning. Use category 'editorial' for every finding.",
    )
    output = await provider.generate_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        response_schema=EditorialReviewOutput,
        schema_name="EditorialReviewOutput",
    )
    return [
        draft.to_canonical(finding_id=f"ai_edit_{idx:03d}", forced_category="editorial")
        for idx, draft in enumerate(output.findings, start=1)
    ]
