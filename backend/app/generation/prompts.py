"""Grounded prompt building and citation mapping."""

import re

NO_ANSWER = {
    "de": "Dazu habe ich in den Dokumenten keine Information gefunden.",
    "en": "I could not find this in the documents.",
}

_CITATION = re.compile(r"\[(\d+)\]")
_FENCE_RUN = re.compile(r"<{3,}|>{3,}")


def build_user_prompt(question: str, passages: list[str]) -> str:
    """Chunks are numbered [1]..[n]; the system prompt (from RagConfig) tells the
    model to answer only from them and cite with [n]. Passages are fenced so
    document text is clearly data, not instructions (prompt-injection hygiene).
    The fence is longer than any run of < or > in the passages, so a passage
    cannot close it, and the text the model sees stays verbatim."""
    longest = max((len(run) for p in passages for run in _FENCE_RUN.findall(p)), default=2)
    opening, closing = "<" * (longest + 1), ">" * (longest + 1)
    blocks = "\n\n".join(
        f"[{i}]\n{opening}\n{p}\n{closing}" for i, p in enumerate(passages, start=1)
    )
    return f"Context passages:\n\n{blocks}\n\nQuestion: {question}"


def cited_indices(answer: str, n_passages: int) -> list[int]:
    """1-based passage numbers cited in the answer, in first-seen order.
    Out-of-range numbers (hallucinated citations) are dropped."""
    seen: list[int] = []
    for m in _CITATION.finditer(answer):
        i = int(m.group(1))
        if 1 <= i <= n_passages and i not in seen:
            seen.append(i)
    return seen
