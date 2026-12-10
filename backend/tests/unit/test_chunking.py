import pytest

from app.ingestion.chunking import PageText, chunk_pages


def words(n: int) -> str:
    return " ".join(f"w{i}" for i in range(n))


def test_overlap_repeats_tail_of_previous_chunk():
    chunks = chunk_pages([PageText(1, words(10))], chunk_size=4, overlap=1)
    assert [c.text for c in chunks] == ["w0 w1 w2 w3", "w3 w4 w5 w6", "w6 w7 w8 w9"]


def test_chunks_never_cross_pages_and_keep_page_number():
    chunks = chunk_pages([PageText(1, words(3)), PageText(2, words(3))], 10, 0)
    assert [(c.page, c.ordinal) for c in chunks] == [(1, 0), (2, 1)]


def test_empty_page_gives_no_chunks():
    assert chunk_pages([PageText(1, "   ")], 10, 2) == []


@pytest.mark.parametrize("size,overlap", [(0, 0), (5, 5), (5, -1)])
def test_invalid_settings_rejected(size, overlap):
    with pytest.raises(ValueError):
        chunk_pages([PageText(1, "a b c")], size, overlap)
