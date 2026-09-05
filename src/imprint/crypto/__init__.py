"""IMPRINT-1 cryptographic engine package."""

from .canonicalization import (
    PROFILE_ID,
    canonicalize_for_signing,
    canonicalize_json,
    canonicalize_text,
)
from .derivation import DerivationDomain, hmac_derive, generate_secret_derived_id
from .hashing import (
    HASH_ALGORITHM,
    HashDomain,
    hash_artifact_content,
    hash_bytes,
    hash_canonical_manifest,
    hash_file,
    verify_digest,
)
from .signing import (
    SignatureObject,
    generate_signing_keypair,
    load_private_key,
    load_public_key,
    private_key_bytes,
    public_key_bytes,
    sign_bytes,
    sign_object,
    verify_object,
    verify_signature_bytes,
)
from .verification import (
    CryptoVerificationResult,
    CryptoVerificationStatus,
    verify_signature_object,
)

from .keys import (
    KeyLifecycleError,
    KeyRecord,
    KeyScope,
    KeyStatus,
    KeyStore,
)

__all__ = [
    "PROFILE_ID",
    "HASH_ALGORITHM",
    "HashDomain",
    "DerivationDomain",
    "canonicalize_json",
    "canonicalize_for_signing",
    "canonicalize_text",
    "hash_bytes",
    "hash_file",
    "hash_canonical_manifest",
    "hash_artifact_content",
    "verify_digest",
    "hmac_derive",
    "generate_secret_derived_id",
    "generate_signing_keypair",
    "public_key_bytes",
    "private_key_bytes",
    "load_public_key",
    "load_private_key",
    "sign_bytes",
    "verify_signature_bytes",
    "SignatureObject",
    "sign_object",
    "verify_object",
    "CryptoVerificationStatus",
    "CryptoVerificationResult",
    "verify_signature_object",
    "KeyScope",
    "KeyStatus",
    "KeyRecord",
    "KeyStore",
    "KeyLifecycleError",
]
