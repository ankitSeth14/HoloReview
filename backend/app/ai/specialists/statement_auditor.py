"""Statement Auditor specialist (Owner: Arya)."""

from app.ai.prompts import BASE_SECURITY_POLICY, wrap_problem_data
from app.ai.providers.base import LLMProvider
from app.ai.specialists.schemas import StatementAuditOutput
from app.schemas.findings import Finding
from app.schemas.problem import ProblemInput

SYSTEM_PROMPT = (
    f"{BASE_SECURITY_POLICY}\n\n"
    "ROLE: Competitive Programming Statement Auditor.\n"
    "Audit the problem statement, input/output format, constraints, and samples for:\n"
    "1. Ambiguous terminology or unclear requirements that change the correct answer.\n"
    "2. Undefined variables, missing definitions, or inconsistent notation.\n"
    "3. Missing assumptions that genuinely affect correctness (e.g., 0/1-indexing, "
    "connectedness, modulo, or tie-breaking ONLY when the output requests an index, pair, "
    "subset, ordering, or construction rather than a unique scalar value like a max/min/sum/count).\n"
    "4. Unclear or incomplete input/output descriptions.\n"
    "5. Contradictory requirements between statement, constraints, and samples.\n"
    "FALSE-POSITIVE RULES:\n"
    "- Do NOT flag missing tie-breaking or uniqueness rules when the output is a single optimal numeric value.\n"
    "- Do NOT emit generic checklist warnings that do not affect correctness for this specific problem.\n"
    "- Clearly distinguish actual missing definitions (higher severity) from optional clarifications (low/info).\n"
    "- Do NOT assign 'critical' or 'high' severity to uncertain guesses (confidence < 0.5).\n"
    "Quote exact supporting excerpts from <problem_data> in `evidence`. Never fabricate quotes.\n"
    "Do not focus on arithmetic overflow or operation-count estimation (handled deterministically elsewhere).\n"
    "Return JSON: {\"findings\": [{\"category\": \"statement\", \"severity\": \"critical|high|medium|low|info\", "
    "\"title\": \"...\", \"evidence\": \"...\", \"explanation\": \"...\", \"recommendation\": \"...\", "
    "\"confidence\": 0.0-1.0}]}"
)


async def run_statement_auditor(problem: ProblemInput, provider: LLMProvider) -> list[Finding]:
    """Audit the problem statement for clarity, ambiguity, notation, and consistency."""
    payload = {
        "title": problem.title,
        "statement": problem.statement,
        "input_format": problem.input_format,
        "output_format": problem.output_format,
        "constraints": problem.constraints,
        "samples": [sample.model_dump() for sample in problem.samples],
    }
    user_prompt = wrap_problem_data(
        payload,
        "Identify genuine, problem-specific statement clarity, ambiguity, notation, definition, "
        "and consistency issues with exact supporting evidence. Avoid generic warnings and "
        "irrelevant tie-breaking remarks for scalar outputs. Use category 'statement' for every finding.",
    )
    output = await provider.generate_structured(
        system_prompt=SYSTEM_PROMPT,
        user_prompt=user_prompt,
        response_schema=StatementAuditOutput,
        schema_name="StatementAuditOutput",
    )
    return [
        draft.to_canonical(finding_id=f"ai_stmt_{idx:03d}", forced_category="statement")
        for idx, draft in enumerate(output.findings, start=1)
    ]
