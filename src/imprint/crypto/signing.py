"""IMPRINT-1 Ed25519 signing module.

Source: CRYPTOGRAPHIC-SPEC.md §17–§18, §35, §42; signature.schema.json.
Uses the ``cryptography`` library for all primitive operations (§37, C9).
"""

from __future__ import annotations

import base64
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Optional

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)
from cryptography.hazmat.primitives import serialization

from imprint.core.exceptions import CryptoError, ValidationError
from imprint.core.file_id import generate_id
from imprint.version import CANONICALIZATION_PROFILE, PROTOCOL_VERSION, SCHEMA_VERSION
from .canonicalization import canonicalize_for_signing, canonicalize_json
from .hashing import hash_bytes


# ---------------------------------------------------------------------------
# Key generation — CRYPTOGRAPHIC-SPEC.md §42.
# ---------------------------------------------------------------------------

def generate_signing_keypair() -> tuple[Ed25519PrivateKey, Ed25519PublicKey]:
    """Generate an Ed25519 signing key pair.

    Uses the ``cryptography`` library's OS-backed CSPRNG.
    """
    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()
    return private_key, public_key


def public_key_bytes(public_key: Ed25519PublicKey) -> bytes:
    """Extract raw 32-byte public key material."""
    return public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw,
    )


def private_key_bytes(private_key: Ed25519PrivateKey) -> bytes:
    """Extract raw 32-byte private key material.

    ⚠ This must only be used for vault encryption — never log or print.
    """
    return private_key.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption(),
    )


def load_public_key(raw_bytes: bytes) -> Ed25519PublicKey:
    """Load an Ed25519 public key from 32 raw bytes."""
    return Ed25519PublicKey.from_public_bytes(raw_bytes)


def load_private_key(raw_bytes: bytes) -> Ed25519PrivateKey:
    """Load an Ed25519 private key from 32 raw bytes."""
    return Ed25519PrivateKey.from_private_bytes(raw_bytes)


# ---------------------------------------------------------------------------
# Signing — CRYPTOGRAPHIC-SPEC.md §17–§18.
# ---------------------------------------------------------------------------

def sign_bytes(private_key: Ed25519PrivateKey, data: bytes) -> bytes:
    """Sign *data* with Ed25519, returning the 64-byte signature."""
    try:
        return private_key.sign(data)
    except Exception as exc:
        raise CryptoError(f"Signing failed: {exc}") from exc


def verify_signature_bytes(
    public_key: Ed25519PublicKey,
    signature: bytes,
    data: bytes,
) -> bool:
    """Verify an Ed25519 signature.  Returns True if valid, False otherwise."""
    try:
        public_key.verify(signature, data)
        return True
    except Exception:
        return False


# Aliases
sign = sign_bytes
verify_signature = verify_signature_bytes


# ---------------------------------------------------------------------------
# Signed object types — signature.schema.json.
# ---------------------------------------------------------------------------

SIGNED_OBJECT_TYPES = frozenset({
    "identity", "project", "artifact", "manifest",
    "release", "attestation", "delegation",
})


# ---------------------------------------------------------------------------
# Signature object — matches signature.schema.json exactly.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SignatureObject:
    """Machine-readable IMPRINT-1 signature record."""

    signature_id: str
    signer_identity_id: str
    signer_key_id: str
    signed_object_type: str
    signed_object_id: str
    content_digest: str
    signature_value: str  # base64-encoded
    created_at: datetime
    context: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        if self.signed_object_type not in SIGNED_OBJECT_TYPES:
            raise ValidationError(
                f"signed_object_type must be one of {sorted(SIGNED_OBJECT_TYPES)}, "
                f"got: {self.signed_object_type!r}"
            )

    def to_dict(self) -> dict[str, Any]:
        """Serialize to schema-compliant dict."""
        return {
            "object_type": "imprint_signature",
            "schema_version": SCHEMA_VERSION,
            "signature_id": self.signature_id,
            "protocol": PROTOCOL_VERSION,
            "algorithm": {
                "signature_algorithm": "ed25519",
                "hash_algorithm": "sha256",
            },
            "signer": {
                "identity_id": self.signer_identity_id,
                "key_id": self.signer_key_id,
            },
            "signed_object": {
                "object_type": self.signed_object_type,
                "object_id": self.signed_object_id,
                "digest": {
                    "algorithm": "sha256",
                    "value": self.content_digest,
                },
            },
            "canonicalization": {
                "profile": CANONICALIZATION_PROFILE,
            },
            "context": self.context,
            "signature": self.signature_value,
        }


# ---------------------------------------------------------------------------
# High-level sign/verify helpers.
# ---------------------------------------------------------------------------

def sign_object(
    private_key: Ed25519PrivateKey,
    obj: dict[str, Any],
    *,
    signer_identity_id: str,
    signer_key_id: str,
    object_type: str,
    object_id: str,
    operation: str = "sign",
) -> SignatureObject:
    """Canonicalize, hash, and sign an object.

    Implements the sign-then-bind pattern (CRYPTOGRAPHIC-SPEC.md §18, §35):
    - Bind protocol_version + object_type + object_id + operation +
      canonicalization_id + payload_digest into the signed message.
    """
    # 1. Canonicalize the object (excluding any existing signature field).
    canonical_bytes = canonicalize_for_signing(obj)

    # 2. Hash the canonical bytes with domain separation.
    content_digest = hash_bytes(canonical_bytes, domain=f"IMPRINT/{object_type.upper()}")

    # 3. Build the context-binding message (sign-then-bind, §35).
    context = {
        "protocol_version": PROTOCOL_VERSION,
        "domain": f"IMPRINT/{object_type.upper()}",
        "object_type": object_type,
        "object_id": object_id,
        "operation": operation,
        "canonicalization": CANONICALIZATION_PROFILE,
        "payload_digest": content_digest,
    }
    context_bytes = canonicalize_json(context)

    # 4. Sign the context bytes.
    raw_signature = sign_bytes(private_key, context_bytes)
    signature_b64 = base64.b64encode(raw_signature).decode("ascii")

    return SignatureObject(
        signature_id=generate_id("S"),
        signer_identity_id=signer_identity_id,
        signer_key_id=signer_key_id,
        signed_object_type=object_type,
        signed_object_id=object_id,
        content_digest=content_digest,
        signature_value=signature_b64,
        created_at=datetime.now(timezone.utc),
        context=context,
    )


def verify_object(
    public_key: Ed25519PublicKey,
    signature_obj: SignatureObject,
    obj: dict[str, Any],
) -> bool:
    """Verify a signed object against its signature.

    Reproduces the canonical bytes → hash → context → verify pipeline.
    """
    # 1. Reconstruct canonical bytes.
    canonical_bytes = canonicalize_for_signing(obj)

    # 2. Recompute the content digest.
    recomputed_digest = hash_bytes(
        canonical_bytes,
        domain=f"IMPRINT/{signature_obj.signed_object_type.upper()}",
    )

    # 3. Check digest matches.
    if recomputed_digest != signature_obj.content_digest:
        return False

    # 4. Reconstruct context and verify signature.
    context_bytes = canonicalize_json(signature_obj.context)
    raw_signature = base64.b64decode(signature_obj.signature_value)
    return verify_signature_bytes(public_key, raw_signature, context_bytes)
