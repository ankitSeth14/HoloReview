"""Edge-Case Analyst specialist (Owner: Arya)."""

from app.ai.prompts import BASE_SECURITY_POLICY, wrap_problem_data
from app.ai.providers.base import LLMProvider
from app.ai.specialists.schemas import EdgeCaseAnalysisOutput
from app.schemas.findings import EdgeCase
from app.schemas.problem import ProblemInput

SYSTEM_PROMPT = (
    f"{BASE_SECURITY_POLICY}\n\n"
    "ROLE: Competitive Programming Edge-Case Analyst.\n"
    "Identify potentially overlooked edge and adversarial test cases relevant ONLY to this problem:\n"
    "- Minimum/maximum permitted input sizes and values.\n"
    "- Empty or single-element structures (where permitted by constraints).\n"
    "- Duplicate, identical, all-zero, or negative values (where permitted).\n"
    "- Degenerate configurations and boundary transitions.\n"
    "Explain in `expected_issue` what bug or flawed assumption each case is meant to expose.\n"
    "Do NOT claim a case is missing from the setter's hidden test suite (you have not seen it).\n"
    "Return JSON: {\"edge_cases\": [{\"title\": \"...\", \"input_example\": \"...\", \"expected_issue\": \"...\"}]}"
)


async def run_edge_case_analyst(problem: ProblemInput, provider: LLMProvider) -> list[EdgeCase]:
    """Propose relevant boundary and adversarial cases for the problem specification."""
    payload = {
        "title": problem.title,
        "statement": problem.statement,
        "input_format": problem.input_format,
        "output_format": problem.output_format,
        "constraints": problem.constraints,
        "samples": [sample.model_dump() for sample in problem.samples],
        "intended_algorithm": problem.intended_algorithm,
    }
    user_prompt = wrap_problem_data(
        payload,
        "Suggest relevant edge and adversarial test cases consistent with the problem's "
        "input format and constraints, explaining what bug each case is intended to expose.",
    )
    output = await provider.generate_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        response_schema=EdgeCaseAnalysisOutput,
        schema_name="EdgeCaseAnalysisOutput",
    )
    return [draft.to_canonical() for draft in output.edge_cases]
