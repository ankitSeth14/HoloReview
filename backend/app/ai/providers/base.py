"""Abstract interface for configurable LLM providers (Owner: Arya)."""

from abc import ABC, abstractmethod
from typing import TypeVar

from pydantic import BaseModel

T = TypeVar("T", bound=BaseModel)


class LLMProvider(ABC):
    """Provider-agnostic interface implemented by Gemini, OpenAI, and Mock adapters."""

    @abstractmethod
    async def generate_structured(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: type[T],
    ) -> T:
        """Generate a response validated against `response_model`.

        Implementations must treat user problem data as untrusted text and enforce
        configured request timeouts.
        """
