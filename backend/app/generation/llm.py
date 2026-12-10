"""Provider-agnostic LLM client. Implementations: hosted (Mistral EU / OpenAI /
Anthropic) and Ollama for offline demos. Selected via LLM_PROVIDER + RagConfig.llm_model."""

from dataclasses import dataclass
from typing import Protocol


@dataclass(frozen=True)
class Completion:
    text: str
    prompt_tokens: int
    completion_tokens: int


class LLMClient(Protocol):
    def complete(
        self, system: str, user: str, *, model: str, temperature: float
    ) -> Completion: ...


def get_llm_client(provider: str) -> LLMClient:
    # TODO(milestone 1): implement one hosted provider with httpx; add Ollama later.
    raise NotImplementedError(f"LLM provider {provider!r} not wired yet")
