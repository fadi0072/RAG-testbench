"""Reciprocal Rank Fusion: merge ranked lists from vector and keyword search."""

from collections.abc import Hashable, Sequence

RRF_K = 60  # standard constant from Cormack et al. (2009)


def reciprocal_rank_fusion(
    rankings: Sequence[Sequence[Hashable]], k: int = RRF_K
) -> list[tuple[Hashable, float]]:
    """Each ranking is a list of ids, best first. Returns (id, score), best first."""
    scores: dict[Hashable, float] = {}
    for ranking in rankings:
        for rank, item in enumerate(ranking, start=1):
            scores[item] = scores.get(item, 0.0) + 1.0 / (k + rank)
    return sorted(scores.items(), key=lambda kv: kv[1], reverse=True)
