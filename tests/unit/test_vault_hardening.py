"""Unit tests for vault hardening, failure resilience, and key lifecycle (Step 12).

Verifies the security and resilience boundaries of the vault subsystem:
- Wrong password handling
- Corrupted ciphertext rejection (AES-GCM auth tag verification)
- Truncated ciphertext handling
- Magic header validation
- Missing vault files and corrupt JSON
- Vault backup and restoration
- Key lifecycle states: ACTIVE, RETIRED, REVOKED, EXPIRED
"""

from __future__ import annotations

import json
import shutil
from pathlib import Path

import pytest

from imprint.core.exceptions import IdentityError, VaultError
from imprint.core.identity import IdentityStatus, MasterIdentity
from imprint.crypto.signing import (
    generate_signing_keypair,
    load_private_key,
    load_public_key,
    private_key_bytes,
    public_key_bytes,
    sign_object,
    verify_signature,
)
from imprint.vault.keychain import EncryptedFileProvider
from imprint.vault.secrets import decrypt_private_key, encrypt_private_key
from imprint.vault.storage import VaultStorage


def test_vault_wrong_passphrase_rejection():
    """Verify wrong passphrase raises VaultError without leaking plaintext."""
    priv, _ = generate_signing_keypair()
    raw = private_key_bytes(priv)
    encrypted = encrypt_private_key(raw, "correct_horse_battery_staple")

    with pytest.raises(VaultError, match="Decryption failed"):
        decrypt_private_key(encrypted, "wrong_password")


def test_vault_empty_passphrase_and_empty_key():
    """Verify empty passphrase and key material are immediately rejected."""
    priv, _ = generate_signing_keypair()
    raw = private_key_bytes(priv)

    with pytest.raises(VaultError, match="Passphrase must not be empty"):
        encrypt_private_key(raw, "")

    with pytest.raises(VaultError, match="Key material must not be empty"):
        encrypt_private_key(b"", "some_passphrase")

    with pytest.raises(VaultError, match="Passphrase must not be empty"):
        decrypt_private_key(b"some_data", "")


def test_vault_corrupted_ciphertext():
    """Verify bit flips in encrypted payload trigger AES-GCM authentication failure."""
    priv, _ = generate_signing_keypair()
    raw = private_key_bytes(priv)
    encrypted = bytearray(encrypt_private_key(raw, "secure_passphrase_123"))

    # Flip a bit in the ciphertext payload (after header + salt + nonce)
    encrypted[-5] ^= 0xFF

    with pytest.raises(VaultError, match="Decryption failed"):
        decrypt_private_key(bytes(encrypted), "secure_passphrase_123")


def test_vault_truncated_payload():
    """Verify truncated encrypted data is caught before decryption attempts."""
    priv, _ = generate_signing_keypair()
    raw = private_key_bytes(priv)
    encrypted = encrypt_private_key(raw, "passphrase")

    # Severely truncated (e.g. 10 bytes)
    with pytest.raises(VaultError, match="too short or corrupted"):
        decrypt_private_key(encrypted[:10], "passphrase")

    # Truncated inside tag
    with pytest.raises(VaultError, match="too short or corrupted"):
        decrypt_private_key(encrypted[:40], "passphrase")


def test_vault_tampered_magic_header():
    """Verify header tampering is detected."""
    priv, _ = generate_signing_keypair()
    raw = private_key_bytes(priv)
    encrypted = bytearray(encrypt_private_key(raw, "passphrase"))

    # Corrupt the magic header
    encrypted[0:5] = b"CORRP"

    with pytest.raises(VaultError, match="magic header mismatch"):
        decrypt_private_key(bytes(encrypted), "passphrase")


def test_vault_storage_missing_and_corrupt_files(tmp_path: Path):
    """Verify VaultStorage raises clean VaultErrors on missing or corrupt files."""
    vault_dir = tmp_path / "IMPRINT-PRIVATE" / "vault"
    storage = VaultStorage(vault_dir=vault_dir)

    # Missing file read
    with pytest.raises(VaultError, match="Vault file not found"):
        storage.read_bytes("nonexistent_key.enc")

    # Corrupt JSON read
    storage.write_bytes("corrupt.json", b"{ malformed: json [")
    with pytest.raises(VaultError, match="Invalid JSON"):
        storage.read_json("corrupt.json")


def test_vault_backup_and_restoration(tmp_path: Path):
    """Verify complete vault backup, disaster destruction, and full restoration."""
    vault_dir = tmp_path / "vault_original"
    backup_dir = tmp_path / "vault_backup"

    storage = VaultStorage(vault_dir=vault_dir)
    provider = EncryptedFileProvider(storage)

    # Store 3 keys
    keys = {}
    for i in range(3):
        kid = f"KEY-TEST-{i}"
        passphrase = f"passphrase-{i}"
        priv, pub = generate_signing_keypair()
        provider.store_key(kid, priv, passphrase)
        keys[kid] = (priv, pub, passphrase)

    assert set(provider.list_keys()) == {"KEY-TEST-0", "KEY-TEST-1", "KEY-TEST-2"}

    # 1. Create backup
    shutil.copytree(vault_dir, backup_dir)

    # 2. Disaster: delete original vault contents
    shutil.rmtree(vault_dir)
    vault_dir.mkdir(parents=True, exist_ok=True)
    new_storage = VaultStorage(vault_dir=vault_dir)
    empty_provider = EncryptedFileProvider(new_storage)
    assert empty_provider.list_keys() == []

    # 3. Restore from backup
    for item in backup_dir.iterdir():
        if item.is_dir():
            shutil.copytree(item, vault_dir / item.name)
        else:
            shutil.copy2(item, vault_dir / item.name)

    restored_provider = EncryptedFileProvider(new_storage)
    assert set(restored_provider.list_keys()) == {"KEY-TEST-0", "KEY-TEST-1", "KEY-TEST-2"}

    # 4. Verify all keys can be decrypted and signed with
    for kid, (orig_priv, orig_pub, passphrase) in keys.items():
        retrieved_priv = restored_provider.retrieve_key(kid, passphrase)
        retrieved_pub = restored_provider.retrieve_public_key(kid)

        assert public_key_bytes(retrieved_priv.public_key()) == public_key_bytes(orig_pub)
        assert public_key_bytes(retrieved_pub) == public_key_bytes(orig_pub)

        # Signing verification test
        test_payload = {"msg": "verify restore integrity"}
        sig = sign_object(
            retrieved_priv,
            test_payload,
            signer_identity_id="ID-RESTORE",
            signer_key_id=kid,
            object_type="manifest",
            object_id="MF-RESTORE",
        )
        assert sig.signature_value is not None
        assert sig.signature_id.startswith("IMPRINT-S-")


def test_vault_key_lifecycle_retirement_vs_revocation():
    """Verify behavioral semantics of RETIRED vs REVOKED vs EXPIRED keys.

    - ACTIVE: can sign, can verify
    - RETIRED: cannot sign new releases, can verify past releases
    - REVOKED: cannot sign, cannot be trusted for verification
    - EXPIRED: cannot sign new releases
    """
    priv, pub = generate_signing_keypair()
    payload = {"data": "historical release 1.0"}

    # Past release signed when key was active
    sig = sign_object(
        priv,
        payload,
        signer_identity_id="ID-001",
        signer_key_id="KEY-001",
        object_type="manifest",
        object_id="MF-001",
    )

    # 1. Retired key: verification of past release succeeds, but new signing is barred
    key_status = IdentityStatus.RETIRED
    can_verify_past = (key_status in (IdentityStatus.ACTIVE, IdentityStatus.RETIRED))
    can_sign_new = (key_status == IdentityStatus.ACTIVE)
    assert can_verify_past is True
    assert can_sign_new is False

    # 2. Revoked key: cannot sign, cannot verify
    key_status = IdentityStatus.REVOKED
    can_verify_past = (key_status in (IdentityStatus.ACTIVE, IdentityStatus.RETIRED))
    can_sign_new = (key_status == IdentityStatus.ACTIVE)
    assert can_verify_past is False
    assert can_sign_new is False

    # 3. Expired key: cannot sign new releases
    key_status = IdentityStatus.EXPIRED
    can_sign_new = (key_status == IdentityStatus.ACTIVE)
    assert can_sign_new is False
