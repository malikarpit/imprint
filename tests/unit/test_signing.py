"""Unit tests for Ed25519 signing and verification."""

import pytest
from imprint.core.file_id import generate_id
from imprint.crypto.signing import (
    SignatureObject,
    generate_signing_keypair,
    public_key_bytes,
    sign_bytes,
    sign_object,
    verify_object,
    verify_signature_bytes,
)


def test_ed25519_sign_and_verify():
    priv_key, pub_key = generate_signing_keypair()
    message = b"Canonical imprint payload"
    sig = sign_bytes(priv_key, message)

    assert verify_signature_bytes(pub_key, sig, message)

    # Corrupted message fails
    assert not verify_signature_bytes(pub_key, sig, b"Tampered payload")

    # Corrupted signature fails
    corrupted_sig = bytes([sig[0] ^ 0xFF]) + sig[1:]
    assert not verify_signature_bytes(pub_key, corrupted_sig, message)


def test_signature_object_roundtrip():
    priv_key, pub_key = generate_signing_keypair()
    payload = {"manifest_id": "IMPRINT-MF-1234567890", "project_id": "IMPRINT-P-1234567890"}

    sig_obj = sign_object(
        priv_key,
        payload,
        signer_identity_id="IMPRINT-P-1234567890",
        signer_key_id="IMPRINT-K-1234567890",
        object_type="manifest",
        object_id="IMPRINT-MF-1234567890",
    )

    sig_dict = sig_obj.to_dict()
    assert sig_dict["object_type"] == "imprint_signature"
    assert sig_dict["algorithm"]["signature_algorithm"] == "ed25519"
    assert "signature" in sig_dict

    assert verify_object(pub_key, sig_obj, payload)
