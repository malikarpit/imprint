"""Unit tests for cryptographic key and ID derivation."""

import pytest
from imprint.crypto.derivation import (
    derive_hmac_sha256,
    generate_secret_derived_id,
)


def test_hmac_derivation():
    key = b"master-secret-key-32-bytes-long!"
    domain = "IMPRINT/ROOT"
    context = "rotation-1"

    derived_1 = derive_hmac_sha256(key, domain, context)
    derived_2 = derive_hmac_sha256(key, domain, context)

    assert derived_1 == derived_2
    assert len(derived_1) == 32

    # Different domain yields different output
    derived_diff_domain = derive_hmac_sha256(key, "IMPRINT/PROJECT", context)
    assert derived_1 != derived_diff_domain


def test_derived_id_generation():
    secret = b"sample-secret"
    did = generate_secret_derived_id(secret, "IMPRINT/PROJECT", "proj_context", "P")
    assert did.startswith("IMPRINT-P-")
