"""IMPRINT-1 HMAC-SHA-256 derivation.

Source: CRYPTOGRAPHIC-SPEC.md §22–§23.
"""

from __future__ import annotations

import hashlib
import hmac
import os

from imprint.core.exceptions import CryptoError, ValidationError


# ---------------------------------------------------------------------------
# Domain labels — CRYPTOGRAPHIC-SPEC.md §9.
# ---------------------------------------------------------------------------

class DerivationDomain:
    ROOT = "IMPRINT/ROOT"
    IDENTITY = "IMPRINT/IDENTITY"
    PROJECT = "IMPRINT/PROJECT"
    ARTIFACT = "IMPRINT/ARTIFACT"
    MANIFEST = "IMPRINT/MANIFEST"
    RELEASE = "IMPRINT/RELEASE"
    DELEGATION = "IMPRINT/DELEGATION"
    FINGERPRINT = "IMPRINT/FINGERPRINT"
    RECOVERY = "IMPRINT/RECOVERY"
    ATTESTATION = "IMPRINT/ATTESTATION"


def hmac_derive(
    key: bytes,
    domain: str,
    context: bytes,
    length: int = 32,
) -> bytes:
    """HMAC-SHA-256 key derivation with domain separation.

    Source: CRYPTOGRAPHIC-SPEC.md §22 — every derivation specifies
    ``(algorithm, domain, input, context, output_length)``.

    Parameters
    ----------
    key:
        Secret key material.
    domain:
        Purpose-specific domain string (e.g. ``IMPRINT/PROJECT``).
    context:
        Additional context bytes binding the derivation.
    length:
        Desired output length in bytes (max 32 for SHA-256).
    """
    if not key:
        raise ValidationError("Derivation key must not be empty.")
    if not domain:
        raise ValidationError("Derivation domain must not be empty.")
    if length < 1 or length > 32:
        raise ValidationError("Output length must be 1–32 bytes for SHA-256.")

    # Build message: domain + NUL separator + context.
    ctx_bytes = context.encode("utf-8") if isinstance(context, str) else context
    message = domain.encode("utf-8") + b"\x00" + ctx_bytes
    derived = hmac.new(key, message, hashlib.sha256).digest()
    return derived[:length]


derive_hmac_sha256 = hmac_derive


def generate_secret_derived_id(
    secret: bytes,
    domain: str,
    context: str,
    prefix: Optional[str] = None,
) -> str:
    """Generate a non-reversible identifier from a secret.

    Source: CRYPTOGRAPHIC-SPEC.md §23 — large output space, non-reversible.
    Uses HMAC-SHA-256 truncated to 128 bits then hex-encoded.
    """
    derived = hmac_derive(secret, domain, context.encode("utf-8"), length=16)
    hex_val = derived.hex()
    if prefix:
        return f"IMPRINT-{prefix}-{hex_val}"
    return hex_val


def generate_random_secret(length: int = 32) -> bytes:
    """Generate *length* bytes of cryptographic randomness.

    Source: CRYPTOGRAPHIC-SPEC.md §42 — OS cryptographic RNG.
    """
    return os.urandom(length)
