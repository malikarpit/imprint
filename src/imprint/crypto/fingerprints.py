"""IMPRINT-1 cryptographic key fingerprints.

These are short display representations of public keys for human identification,
NOT the engineering fingerprint system (which is in imprint.fingerprint).
"""

from __future__ import annotations

import hashlib

from imprint.utils.encoding import hex_encode


def key_fingerprint(public_key_bytes: bytes) -> str:
    """Compute a display-friendly fingerprint of a public key.

    Returns a SHA-256 hex string of the raw public key bytes.
    """
    return hashlib.sha256(public_key_bytes).hexdigest()


def short_fingerprint(public_key_bytes: bytes, length: int = 16) -> str:
    """Truncated key fingerprint for display (first *length* hex chars)."""
    full = key_fingerprint(public_key_bytes)
    return full[:length]
