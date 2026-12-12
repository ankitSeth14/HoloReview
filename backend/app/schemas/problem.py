"""Shared problem input schemas (PROTECTED CONTRACT — see docs/api/API_CONTRACT.md)."""

from pydantic import BaseModel, Field


class SampleCase(BaseModel):
    input: str = Field(..., max_length=10_000, description="Raw sample input text.")
    output: str = Field(..., max_length=10_000, description="Expected sample output text.")


class AuditOptions(BaseModel):
    include_ai: bool = Field(default=True, description="Run AI specialist review passes.")
    include_static: bool = Field(default=True, description="Run deterministic static checks.")


class ProblemInput(BaseModel):
    """Core competitive programming problem payload shared across AI and Static engines."""

    title: str = Field(..., min_length=3, max_length=200)
    statement: str = Field(..., min_length=10, max_length=20_000)
    input_format: str = Field(..., min_length=1, max_length=5_000)
    output_format: str = Field(..., min_length=1, max_length=5_000)
    constraints: str = Field(..., min_length=1, max_length=5_000)
    samples: list[SampleCase] = Field(..., min_length=1, max_length=20)
    intended_algorithm: str = Field(..., min_length=1, max_length=2_000)
    expected_time_complexity: str = Field(..., min_length=1, max_length=200)
    expected_space_complexity: str = Field(..., min_length=1, max_length=200)
    reference_implementation: str | None = Field(
        default=None,
        max_length=20_000,
        description="Optional source code treated strictly as untrusted text (never executed).",
    )
    editorial: str | None = Field(default=None, max_length=20_000)
    time_limit_seconds: float = Field(default=1.0, ge=0.1, le=30.0)
    memory_limit_mb: int = Field(default=256, ge=16, le=4096)


class AuditRequest(ProblemInput):
    """HTTP request body for POST /api/audit."""

    options: AuditOptions = Field(default_factory=AuditOptions)
