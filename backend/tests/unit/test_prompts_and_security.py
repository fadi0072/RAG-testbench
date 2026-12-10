from app.core.security import generate_api_key, hash_api_key, verify_api_key
from app.generation.prompts import build_user_prompt, cited_indices


def test_cited_indices_dedupes_and_drops_out_of_range():
    assert cited_indices("A [2] and B [1][2], C [9].", n_passages=3) == [2, 1]


def test_prompt_numbers_passages_from_one():
    prompt = build_user_prompt("Frage?", ["erste", "zweite"])
    assert "[1]\n<<<\nerste" in prompt and "[2]\n<<<\nzweite" in prompt


def test_api_key_hash_roundtrip_and_pepper_matters():
    key = generate_api_key()
    stored = hash_api_key(key, "pepper")
    assert key not in stored
    assert verify_api_key(key, stored, "pepper")
    assert not verify_api_key(key, stored, "other-pepper")
