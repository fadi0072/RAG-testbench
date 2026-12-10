"""API key generation and hashing. Only the hash is ever stored."""

import hashlib
import hmac
import secrets

KEY_PREFIX = "rtb_"


def generate_api_key() -> str:
    return KEY_PREFIX + secrets.token_urlsafe(32)


def hash_api_key(raw_key: str, pepper: str) -> str:
    return hmac.new(pepper.encode(), raw_key.encode(), hashlib.sha256).hexdigest()


def verify_api_key(raw_key: str, stored_hash: str, pepper: str) -> bool:
    return hmac.compare_digest(hash_api_key(raw_key, pepper), stored_hash)
