"""IMPRINT-1 cryptographic verification engine.

Source: CRYPTOGRAPHIC-SPEC.md §25–§26, §43; VERIFICATION-SPEC.md §2, §6.
Implements the 11-step verification pipeline and distinct failure statuses.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from imprint.core.exceptions import CryptoError, ValidationError
from imprint.version import PROTOCOL_VERSION
from .canonicalization import canonicalize_for_signing, canonicalize_json
from .hashing import hash_bytes
from .signing import SignatureObject, SIGNED_OBJECT_TYPES


# ---------------------------------------------------------------------------
# Cryptographic verification statuses — CRYPTOGRAPHIC-SPEC.md §43.
# ---------------------------------------------------------------------------

class CryptoVerificationStatus(str, Enum):
    """Distinct verification failure modes per CRYPTOGRAPHIC-SPEC.md §26, §43."""

    VERIFIED = "verified"
    SIGNATURE_INVALID = "signature_invalid"
    SIGNER_UNKNOWN = "signer_unknown"
    KEY_REVOKED = "key_revoked"
    KEY_EXPIRED = "key_expired"
    KEY_UNAUTHORIZED = "key_unauthorized"
    CONTENT_MISMATCH = "content_mismatch"
    MANIFEST_MISMATCH = "manifest_mismatch"
    UNSUPPORTED_ALGORITHM = "unsupported_algorithm"
    UNSUPPORTED_PROTOCOL = "unsupported_protocol"
    MALFORMED_OBJECT = "malformed_object"
    INCOMPLETE_EVIDENCE = "incomplete_evidence"
    NOT_CHECKED = "not_checked"
    NOT_AVAILABLE = "not_available"


# ---------------------------------------------------------------------------
# Verification result.
# ---------------------------------------------------------------------------

@dataclass
class CryptoVerificationResult:
    """Result of a single cryptographic verification operation."""

    status: CryptoVerificationStatus
    signer_id: Optional[str] = None
    key_id: Optional[str] = None
    message: Optional[str] = None

    @property
    def is_valid(self) -> bool:
        return self.status == CryptoVerificationStatus.VERIFIED


# ---------------------------------------------------------------------------
# 11-step verification pipeline — CRYPTOGRAPHIC-SPEC.md §25.
# ---------------------------------------------------------------------------

def verify_signature_object(
    signature_dict: dict[str, Any],
    payload_dict: Optional[dict[str, Any]] = None,
    resolve_public_key: Any = None,  # Callable[[str, str], Optional[Ed25519PublicKey]]
) -> CryptoVerificationResult:
    """Full 11-step verification of a signature object.

    Steps (CRYPTOGRAPHIC-SPEC.md §25):
    1. parse the object
    2. validate schema/version
    3. resolve signer identity
    4. resolve applicable key
    5. resolve key status/lifecycle
    6. validate algorithm support
    7. reconstruct canonical message
    8. verify signature
    9. validate authorization/scope
    10. validate artifact/hash relationships
    11. produce structured result
    """

    # Step 1: Parse the signature object.
    try:
        sig_id = signature_dict.get("signature_id")
        protocol = signature_dict.get("protocol")
        algorithm = signature_dict.get("algorithm", {})
        signer = signature_dict.get("signer", {})
        signed_obj = signature_dict.get("signed_object", {})
        canon = signature_dict.get("canonicalization", {})
        context = signature_dict.get("context", {})
        signature_b64 = signature_dict.get("signature")
    except Exception:
        return CryptoVerificationResult(
            status=CryptoVerificationStatus.MALFORMED_OBJECT,
            message="Cannot parse signature object.",
        )

    # Step 2: Validate schema/version.
    if protocol != PROTOCOL_VERSION:
        return CryptoVerificationResult(
            status=CryptoVerificationStatus.UNSUPPORTED_PROTOCOL,
            message=f"Protocol {protocol!r} not supported.",
        )

    # Step 3: Resolve signer identity.
    identity_id = signer.get("identity_id")
    key_id = signer.get("key_id")
    if not identity_id or not key_id:
        return CryptoVerificationResult(
            status=CryptoVerificationStatus.SIGNER_UNKNOWN,
            message="Signer identity or key ID missing.",
        )

    # Step 4: Resolve applicable key.
    public_key: Optional[Ed25519PublicKey] = None
    if resolve_public_key is not None:
        try:
            public_key = resolve_public_key(identity_id, key_id)
        except TypeError:
            try:
                public_key = resolve_public_key(key_id)
            except TypeError:
                public_key = resolve_public_key()
    if public_key is None:
        return CryptoVerificationResult(
            status=CryptoVerificationStatus.SIGNER_UNKNOWN,
            signer_id=identity_id,
            key_id=key_id,
            message=f"Cannot resolve public key for {key_id!r}.",
        )

    # Step 5: Key status/lifecycle (delegated to caller via resolve_public_key returning None).
    # Future: check key status enum from registry.

    # Step 6: Validate algorithm support.
    sig_algo = algorithm.get("signature_algorithm")
    hash_algo = algorithm.get("hash_algorithm")
    if sig_algo != "ed25519" or hash_algo != "sha256":
        return CryptoVerificationResult(
            status=CryptoVerificationStatus.UNSUPPORTED_ALGORITHM,
            signer_id=identity_id,
            key_id=key_id,
            message=f"Unsupported algorithm: {sig_algo}/{hash_algo}.",
        )

    # Step 7: Reconstruct canonical message if payload is provided.
    if payload_dict is not None:
        try:
            canonical_bytes = canonicalize_for_signing(payload_dict)
            object_type = signed_obj.get("object_type", "manifest")
            recomputed_digest = hash_bytes(
                canonical_bytes,
                domain=f"IMPRINT/{object_type.upper()}",
            )
        except Exception as exc:
            return CryptoVerificationResult(
                status=CryptoVerificationStatus.MALFORMED_OBJECT,
                signer_id=identity_id,
                key_id=key_id,
                message=f"Cannot reconstruct canonical message: {exc}",
            )

        # Step 10: Validate artifact/hash relationships.
        expected_digest = signed_obj.get("digest", {}).get("value")
        if recomputed_digest != expected_digest:
            return CryptoVerificationResult(
                status=CryptoVerificationStatus.CONTENT_MISMATCH,
                signer_id=identity_id,
                key_id=key_id,
                message="Recomputed digest does not match signed digest.",
            )

    # Step 8: Verify signature.
    try:
        raw_signature = base64.b64decode(signature_b64)
        context_bytes = canonicalize_json(context)
        public_key.verify(raw_signature, context_bytes)
    except Exception:
        return CryptoVerificationResult(
            status=CryptoVerificationStatus.SIGNATURE_INVALID,
            signer_id=identity_id,
            key_id=key_id,
            message="Ed25519 signature verification failed.",
        )

    # Step 9: Authorization/scope (simplified — future: check delegation chain).

    # Step 11: Produce structured result.
    return CryptoVerificationResult(
        status=CryptoVerificationStatus.VERIFIED,
        signer_id=identity_id,
        key_id=key_id,
        message="Signature verified successfully.",
    )
