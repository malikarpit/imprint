"""Tests for KeyRecord, KeyScope, KeyStatus, and KeyStore lifecycle manager."""

import pytest
from imprint.crypto.keys import (
    KeyRecord,
    KeyScope,
    KeyStatus,
    KeyStore,
    KeyLifecycleError,
)
from imprint.crypto.signing import generate_signing_keypair, public_key_bytes


def test_key_record_validation():
    _, pub = generate_signing_keypair()
    pub_raw = public_key_bytes(pub)

    record = KeyRecord(
        key_id="IMPRINT-K-ABCDEF123456",
        algorithm="ed25519",
        scope=KeyScope.PROJECT,
        public_key=pub_raw,
    )
    assert record.key_id == "IMPRINT-K-ABCDEF123456"
    assert record.scope == KeyScope.PROJECT
    assert record.status == KeyStatus.ACTIVE

    # Invalid public key length
    with pytest.raises(KeyLifecycleError):
        KeyRecord(
            key_id="IMPRINT-K-ABCDEF123456",
            algorithm="ed25519",
            scope=KeyScope.PROJECT,
            public_key=b"too-short",
        )

    # Self-predecessor rejected
    with pytest.raises(KeyLifecycleError):
        KeyRecord(
            key_id="IMPRINT-K-ABCDEF123456",
            algorithm="ed25519",
            scope=KeyScope.PROJECT,
            public_key=pub_raw,
            predecessor_key_id="IMPRINT-K-ABCDEF123456",
        )


def test_keystore_lifecycle_transitions():
    _, pub = generate_signing_keypair()
    pub_raw = public_key_bytes(pub)

    store = KeyStore()
    record = KeyRecord(
        key_id="IMPRINT-K-CYCLE012345",
        algorithm="ed25519",
        scope=KeyScope.PROJECT,
        public_key=pub_raw,
    )
    store.register(record)

    assert store.can_sign("IMPRINT-K-CYCLE012345")

    # Transition ACTIVE -> RETIRED
    store.transition("IMPRINT-K-CYCLE012345", KeyStatus.RETIRED)
    assert store.get("IMPRINT-K-CYCLE012345").status == KeyStatus.RETIRED
    assert not store.can_sign("IMPRINT-K-CYCLE012345")

    # Cannot reactivate retired key
    with pytest.raises(KeyLifecycleError):
        store.transition("IMPRINT-K-CYCLE012345", KeyStatus.ACTIVE)

    # Transition RETIRED -> REVOKED
    store.transition("IMPRINT-K-CYCLE012345", KeyStatus.REVOKED)
    assert store.get("IMPRINT-K-CYCLE012345").status == KeyStatus.REVOKED

    # Terminal state: cannot transition revoked key to anything
    with pytest.raises(KeyLifecycleError):
        store.transition("IMPRINT-K-CYCLE012345", KeyStatus.ACTIVE)
    with pytest.raises(KeyLifecycleError):
        store.transition("IMPRINT-K-CYCLE012345", KeyStatus.RETIRED)
