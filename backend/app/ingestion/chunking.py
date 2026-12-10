"""Fixed-size chunking with overlap (milestone 1). Recursive and semantic
strategies plug in here later behind the same signature."""

from dataclasses import dataclass


@dataclass(frozen=True)
class PageText:
    page: int | None  # None for web pages
    text: str


@dataclass(frozen=True)
class ChunkDraft:
    ordinal: int
    text: str
    page: int | None
    token_count: int


def _tokens(text: str) -> list[str]:
    # Whitespace tokens keep this dependency-free and deterministic.
    # TODO: switch to the embedding model's tokenizer so sizes match its limit.
    return text.split()


def chunk_pages(pages: list[PageText], chunk_size: int, overlap: int) -> list[ChunkDraft]:
    """Split each page into windows of `chunk_size` tokens, stepping by
    `chunk_size - overlap`. Chunks never cross pages, so every citation has one page."""
    if chunk_size <= 0 or not 0 <= overlap < chunk_size:
        raise ValueError("need chunk_size > 0 and 0 <= overlap < chunk_size")

    step = chunk_size - overlap
    drafts: list[ChunkDraft] = []
    for page in pages:
        tokens = _tokens(page.text)
        start = 0
        while start < len(tokens):
            window = tokens[start : start + chunk_size]
            drafts.append(ChunkDraft(len(drafts), " ".join(window), page.page, len(window)))
            if start + chunk_size >= len(tokens):
                break
            start += step
    return drafts
