"""Safe JSON extraction and validation helpers for LLM outputs (Owner: Arya)."""

import json
import re
from typing import Any, TypeVar

from pydantic import BaseModel, ValidationError

from app.core.exceptions import AIProviderResponseError

T = TypeVar("T", bound=BaseModel)

_CODE_FENCE_RE = re.compile(r"^\s*```(?:json)?\s*(.*?)\s*```\s*$", re.DOTALL | re.IGNORECASE)


def _reject_non_finite_constant(value: str) -> Any:
    raise AIProviderResponseError(f"Model returned non-standard JSON constant: {value}.")


def extract_json_payload(raw_text: str, *, max_bytes: int = 131_072) -> Any:
    """Parse a JSON value from an LLM text response safely and strictly."""
    if not isinstance(raw_text, str):
        raise AIProviderResponseError("Model response content was not text.")

    encoded_size = len(raw_text.encode("utf-8"))
    if encoded_size > max_bytes:
        raise AIProviderResponseError(
            f"Model response exceeded maximum allowed size ({encoded_size} > {max_bytes} bytes)."
        )

    cleaned = raw_text.strip()
    if not cleaned:
        raise AIProviderResponseError("Model returned an empty response.")

    fence_match = _CODE_FENCE_RE.match(cleaned)
    if fence_match:
        cleaned = fence_match.group(1).strip()

    try:
        return json.loads(cleaned, parse_constant=_reject_non_finite_constant)
    except json.JSONDecodeError as exc:
        # Attempt a strict extraction of the outermost JSON object if the model added prose.
        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start != -1 and end > start:
            candidate = cleaned[start : end + 1]
            try:
                return json.loads(candidate, parse_constant=_reject_non_finite_constant)
            except json.JSONDecodeError:
                pass
        raise AIProviderResponseError(f"Model returned invalid JSON: {exc.msg}.") from exc


def validate_structured_response(
    raw_text: str,
    response_schema: type[T],
    *,
    max_bytes: int = 131_072,
) -> T:
    """Parse JSON and validate it against the given Pydantic schema."""
    payload = extract_json_payload(raw_text, max_bytes=max_bytes)
    if not isinstance(payload, dict):
        raise AIProviderResponseError("Model response must be a JSON object.")
    try:
        return response_schema.model_validate(payload)
    except ValidationError as exc:
        error_summary = "; ".join(
            f"{'.'.join(str(part) for part in err.get('loc', ())) or 'root'}: {err.get('msg', 'invalid')}"
            for err in exc.errors()[:5]
        )
        raise AIProviderResponseError(
            f"Model response failed schema validation: {error_summary}"
        ) from exc
