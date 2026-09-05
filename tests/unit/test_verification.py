"""Unit tests for cryptographic verification statuses."""

import pytest
from imprint.crypto.signing import (
    generate_signing_keypair,
    sign_object,
)
from imprint.crypto.verification import (
    CryptoVerificationStatus,
    verify_signature_object,
)


def test_verify_signature_valid():
    priv, pub = generate_signing_keypair()
    payload = {"manifest_id": "IMPRINT-MF-1234567890", "project_id": "IMPRINT-P-1234567890"}

    sig_obj = sign_object(
        priv,
        payload,
        signer_identity_id="IMPRINT-P-1234567890",
        signer_key_id="IMPRINT-K-1234567890",
        object_type="manifest",
        object_id="IMPRINT-MF-1234567890",
    )
    sig_dict = sig_obj.to_dict()

    res = verify_signature_object(sig_dict, payload_dict=payload, resolve_public_key=lambda iid, kid: pub)
    assert res.status == CryptoVerificationStatus.VERIFIED


def test_verify_signature_tampered():
    priv, pub = generate_signing_keypair()
    payload = {"manifest_id": "IMPRINT-MF-1234567890", "project_id": "IMPRINT-P-1234567890"}

    sig_obj = sign_object(
        priv,
        payload,
        signer_identity_id="IMPRINT-P-1234567890",
        signer_key_id="IMPRINT-K-1234567890",
        object_type="manifest",
        object_id="IMPRINT-MF-1234567890",
    )
    sig_dict = sig_obj.to_dict()

    # Tamper with signed digest
    sig_dict["signed_object"]["digest"]["value"] = "0" * 64

    res = verify_signature_object(sig_dict, payload_dict=payload, resolve_public_key=lambda iid, kid: pub)
    assert res.status in (CryptoVerificationStatus.SIGNATURE_INVALID, CryptoVerificationStatus.CONTENT_MISMATCH)
