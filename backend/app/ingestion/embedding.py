"""Embedder interface. The model name comes from the RagConfig, never from code."""

from typing import Protocol


class Embedder(Protocol):
    model: str

    def embed(self, texts: list[str]) -> list[list[float]]: ...


def get_embedder(model: str) -> Embedder:
    # TODO(milestone 1): hosted embedding API client (e.g. Mistral/OpenAI) or
    # sentence-transformers bge-m3 when EMBEDDING_PROVIDER=local.
    raise NotImplementedError(f"no embedder wired for {model!r} yet")
