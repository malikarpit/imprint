"""Python hash helper for the polyglot example."""

import hashlib


def sha256_hex(payload: bytes) -> str:
    """Return the lowercase SHA-256 hex digest of payload."""
    return hashlib.sha256(payload).hexdigest()
