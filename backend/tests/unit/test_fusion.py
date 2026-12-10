from app.retrieval.fusion import reciprocal_rank_fusion


def test_item_in_both_lists_ranks_first():
    fused = reciprocal_rank_fusion([["a", "b", "c"], ["c", "d"]])
    assert fused[0][0] == "c"
    assert {item for item, _ in fused} == {"a", "b", "c", "d"}


def test_empty_rankings():
    assert reciprocal_rank_fusion([[], []]) == []
