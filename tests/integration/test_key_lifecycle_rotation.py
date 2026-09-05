"""Integration test for key lifecycle rotation and historical release verification."""

from __future__ import annotations

import json
import pytest
from pathlib import Path

from imprint.core.file_id import generate_id
from imprint.crypto.canonicalization import canonicalize_for_signing
from imprint.crypto.keys import (
    KeyLifecycleError,
    KeyRecord,
    KeyScope,
    KeyStatus,
    KeyStore,
)
from imprint.crypto.signing import (
    generate_signing_keypair,
    load_public_key,
    public_key_bytes,
    sign_object,
)
from imprint.crypto.verification import (
    CryptoVerificationStatus,
    verify_signature_object,
)
from imprint.utils.time import utc_now


def test_complete_key_lifecycle_rotation_and_historical_verification() -> None:
    store = KeyStore()
    now = utc_now()

    # 1. Create Root and Master Key M1
    priv_m1, pub_m1 = generate_signing_keypair()
    pub_m1_bytes = public_key_bytes(pub_m1)
    key_id_m1 = generate_id("K")
    root_id = generate_id("R")
    owner_m1 = generate_id("M1")

    rec_m1 = KeyRecord(
        key_id=key_id_m1,
        algorithm="ed25519",
        scope=KeyScope.MASTER,
        public_key=pub_m1_bytes,
        status=KeyStatus.ACTIVE,
        owner_id=owner_m1,
        created_at=now,
    )
    store.register(rec_m1)
    assert store.can_sign(key_id_m1) is True

    # 2. Sign Release A Manifest with M1
    manifest_a = {
        "object_type": "imprint_manifest",
        "manifest_id": generate_id("MF"),
        "protocol": "IMPRINT-1",
        "schema_version": "1",
        "project_id": generate_id("P"),
        "created_at": now.isoformat(),
        "artifacts": [{"path": "src/v1.py", "digest": {"algorithm": "sha256", "value": "abc1"}}],
    }
    sig_obj_a = sign_object(
        priv_m1,
        manifest_a,
        signer_identity_id=owner_m1,
        signer_key_id=key_id_m1,
        object_type="manifest",
        object_id=manifest_a["manifest_id"],
    )

    # Verify Release A with M1 key
    resolver = lambda identity_id, key_id="": pub_m1
    res_a = verify_signature_object(sig_obj_a.to_dict(), manifest_a, resolver)
    assert res_a.status == CryptoVerificationStatus.VERIFIED

    # 3. Rotate Key: Retire M1 and mark as Historical
    store.transition(key_id_m1, KeyStatus.RETIRED, reason="scheduled annual rotation")
    assert store.can_sign(key_id_m1) is False
    store.transition(key_id_m1, KeyStatus.HISTORICAL, reason="archived for verification")
    assert store.get(key_id_m1).status == KeyStatus.HISTORICAL

    # Retired/historical key cannot be reactivated
    with pytest.raises(KeyLifecycleError):
        store.transition(key_id_m1, KeyStatus.ACTIVE)

    # 4. Create Master Key M2 linked to M1 as predecessor
    priv_m2, pub_m2 = generate_signing_keypair()
    pub_m2_bytes = public_key_bytes(pub_m2)
    key_id_m2 = generate_id("K")

    rec_m2 = KeyRecord(
        key_id=key_id_m2,
        algorithm="ed25519",
        scope=KeyScope.MASTER,
        public_key=pub_m2_bytes,
        status=KeyStatus.ACTIVE,
        owner_id=owner_m1,
        predecessor_key_id=key_id_m1,
        created_at=utc_now(),
    )
    store.register(rec_m2)
    assert store.can_sign(key_id_m2) is True
    assert store.get(key_id_m2).predecessor_key_id == key_id_m1

    # 5. Sign Release B Manifest with active M2 key
    manifest_b = {
        "object_type": "imprint_manifest",
        "manifest_id": generate_id("MF"),
        "protocol": "IMPRINT-1",
        "schema_version": "1",
        "project_id": manifest_a["project_id"],
        "created_at": utc_now().isoformat(),
        "artifacts": [{"path": "src/v2.py", "digest": {"algorithm": "sha256", "value": "abc2"}}],
    }
    sig_obj_b = sign_object(
        priv_m2,
        manifest_b,
        signer_identity_id=owner_m1,
        signer_key_id=key_id_m2,
        object_type="manifest",
        object_id=manifest_b["manifest_id"],
    )

    # Verify Release B with M2
    res_b = verify_signature_object(
        sig_obj_b.to_dict(),
        manifest_b,
        lambda identity_id, key_id="": pub_m2,
    )
    assert res_b.status == CryptoVerificationStatus.VERIFIED

    # 6. HISTORICAL VERIFICATION: Release A must still verify with historical M1 key!
    key_resolver_multi = lambda identity_id, k_id="": (
        pub_m1 if k_id == key_id_m1 else pub_m2 if k_id == key_id_m2 else None
    )
    res_a_hist = verify_signature_object(sig_obj_a.to_dict(), manifest_a, key_resolver_multi)
    assert res_a_hist.status == CryptoVerificationStatus.VERIFIED

    # 7. Terminal state: Revoked key cannot transition anywhere
    key_id_bad = generate_id("K")
    _, pub_bad = generate_signing_keypair()
    rec_bad = KeyRecord(
        key_id=key_id_bad,
        algorithm="ed25519",
        scope=KeyScope.PROJECT,
        public_key=public_key_bytes(pub_bad),
        status=KeyStatus.ACTIVE,
    )
    store.register(rec_bad)
    store.transition(key_id_bad, KeyStatus.REVOKED, reason="compromise")
    assert store.can_sign(key_id_bad) is False
    with pytest.raises(KeyLifecycleError):
        store.transition(key_id_bad, KeyStatus.ACTIVE)
    with pytest.raises(KeyLifecycleError):
        store.transition(key_id_bad, KeyStatus.RETIRED)


def test_multi_generation_rotation_chain_and_store_queries() -> None:
    """Test 3-generation key rotation (M1 -> M2 -> M3) and query filters."""
    store = KeyStore()
    now = utc_now()
    owner = generate_id("M1")

    keys: list[str] = []
    prev_id = None
    for i in range(3):
        kid = generate_id("K")
        keys.append(kid)
        _, pub = generate_signing_keypair()
        rec = KeyRecord(
            key_id=kid,
            algorithm="ed25519",
            scope=KeyScope.MASTER,
            public_key=public_key_bytes(pub),
            status=KeyStatus.ACTIVE,
            owner_id=owner,
            predecessor_key_id=prev_id,
            created_at=now,
        )
        store.register(rec)
        prev_id = kid

    # M1 -> RETIRED -> HISTORICAL
    store.transition(keys[0], KeyStatus.RETIRED)
    store.transition(keys[0], KeyStatus.HISTORICAL)

    # M2 -> RETIRED
    store.transition(keys[1], KeyStatus.RETIRED)

    # M3 remains ACTIVE
    assert store.can_sign(keys[0]) is False
    assert store.can_sign(keys[1]) is False
    assert store.can_sign(keys[2]) is True

    # Check predecessor linkages
    assert store.get(keys[0]).predecessor_key_id is None
    assert store.get(keys[1]).predecessor_key_id == keys[0]
    assert store.get(keys[2]).predecessor_key_id == keys[1]

    # Query filters
    hist_keys = store.list_keys(scope=KeyScope.MASTER, status=KeyStatus.HISTORICAL)
    assert len(hist_keys) == 1
    assert hist_keys[0].key_id == keys[0]

    active_keys = store.list_keys(scope=KeyScope.MASTER, status=KeyStatus.ACTIVE)
    assert len(active_keys) == 1
    assert active_keys[0].key_id == keys[2]


def test_key_store_validation_errors() -> None:
    """Test edge cases: duplicate registration, missing key, invalid self-predecessor."""
    store = KeyStore()
    kid = generate_id("K")
    _, pub = generate_signing_keypair()
    rec = KeyRecord(
        key_id=kid,
        algorithm="ed25519",
        scope=KeyScope.PROJECT,
        public_key=public_key_bytes(pub),
    )
    store.register(rec)

    # Duplicate registration
    with pytest.raises(KeyLifecycleError):
        store.register(rec)

    # Missing key access
    with pytest.raises(KeyLifecycleError):
        store.get("IMPRINT-K-nonexistent")

    # can_sign on non-existent key returns False
    assert store.can_sign("IMPRINT-K-nonexistent") is False

    # Invalid public key length
    with pytest.raises(KeyLifecycleError):
        KeyRecord(
            key_id=generate_id("K"),
            algorithm="ed25519",
            scope=KeyScope.PROJECT,
            public_key=b"too-short",
        )

    # Self-predecessor
    self_kid = generate_id("K")
    with pytest.raises(KeyLifecycleError):
        KeyRecord(
            key_id=self_kid,
            algorithm="ed25519",
            scope=KeyScope.PROJECT,
            public_key=public_key_bytes(pub),
            predecessor_key_id=self_kid,
        )

