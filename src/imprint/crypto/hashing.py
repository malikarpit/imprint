"""IMPRINT-1 hashing module.

SHA-256 hashing with domain separation per CRYPTOGRAPHIC-SPEC.md §9, §20–§21.
"""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Optional

from imprint.core.exceptions import CryptoError

HASH_ALGORITHM = "sha256"
_CHUNK_SIZE = 8192  # 8 KB streaming reads.


# ---------------------------------------------------------------------------
# Domain separation labels — CRYPTOGRAPHIC-SPEC.md §9.
# ---------------------------------------------------------------------------

class HashDomain:
    MANIFEST = "IMPRINT/MANIFEST"
    ARTIFACT = "IMPRINT/ARTIFACT"
    IDENTITY = "IMPRINT/IDENTITY"
    RELEASE = "IMPRINT/RELEASE"
    ATTESTATION = "IMPRINT/ATTESTATION"


def hash_bytes(data: bytes, domain: Optional[str] = None) -> str:
    """SHA-256 hash of *data*, returning 64-char lowercase hex.

    If *domain* is provided, domain separation is applied by prefixing
    ``domain + '\\x00'`` before the actual data (CRYPTOGRAPHIC-SPEC.md §9).
    """
    h = hashlib.sha256()
    if domain:
        h.update(domain.encode("utf-8"))
        h.update(b"\x00")
    h.update(data)
    return h.hexdigest()


def hash_file(path: Path, domain: Optional[str] = None) -> str:
    """Streaming SHA-256 hash of file at *path*.

    Uses 8 KB chunks for memory efficiency on large files.
    """
    h = hashlib.sha256()
    if domain:
        h.update(domain.encode("utf-8"))
        h.update(b"\x00")
    try:
        with open(path, "rb") as f:
            while True:
                chunk = f.read(_CHUNK_SIZE)
                if not chunk:
                    break
                h.update(chunk)
    except OSError as exc:
        raise CryptoError(f"Cannot hash file {path}: {exc}") from exc
    return h.hexdigest()


def hash_canonical_manifest(manifest_bytes: bytes) -> str:
    """Hash canonicalized manifest bytes with MANIFEST domain separation."""
    return hash_bytes(manifest_bytes, domain=HashDomain.MANIFEST)


def hash_artifact_content(content_bytes: bytes) -> str:
    """Hash artifact content bytes with ARTIFACT domain separation."""
    return hash_bytes(content_bytes, domain=HashDomain.ARTIFACT)


def verify_digest(expected: str, actual: str) -> bool:
    """Constant-time comparison of two hex digest strings."""
    import hmac
    return hmac.compare_digest(expected.lower(), actual.lower())
