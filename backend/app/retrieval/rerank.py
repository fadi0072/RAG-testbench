"""Cross-encoder reranker interface (milestone 3), e.g. bge-reranker-v2-m3."""

from typing import Protocol


class Reranker(Protocol):
    def score(self, question: str, passages: list[str]) -> list[float]: ...


def get_reranker(model: str = "BAAI/bge-reranker-v2-m3") -> Reranker:
    # TODO(milestone 3): sentence_transformers.CrossEncoder(model), or Cohere Rerank.
    raise NotImplementedError("reranker not wired yet")
