"""IMPRINT-1 key provider abstraction.

Source: KEY-MANAGEMENT.md §11–§12, §15.
"""

from __future__ import annotations

from abc import ABC, abstractmethod
from pathlib import Path
from typing import Optional, Protocol, runtime_checkable

from cryptography.hazmat.primitives.asymmetric.ed25519 import (
    Ed25519PrivateKey,
    Ed25519PublicKey,
)

from imprint.core.exceptions import VaultError
from imprint.crypto.signing import (
    generate_signing_keypair,
    load_private_key,
    load_public_key,
    private_key_bytes,
    public_key_bytes,
)
from imprint.utils.platform import keychain_available
from .secrets import decrypt_private_key, encrypt_private_key
from .storage import VaultStorage


# ---------------------------------------------------------------------------
# Abstract key provider — KEY-MANAGEMENT.md §12.
# ---------------------------------------------------------------------------

@runtime_checkable
class KeyProvider(Protocol):
    """Abstract key-provider interface for future hardware/OS integration."""

    def store_key(self, key_id: str, private_key: Ed25519PrivateKey, passphrase: str) -> None:
        ...

    def retrieve_key(self, key_id: str, passphrase: str) -> Ed25519PrivateKey:
        ...

    def delete_key(self, key_id: str) -> None:
        ...

    def list_keys(self) -> list[str]:
        ...

    def has_key(self, key_id: str) -> bool:
        ...


# ---------------------------------------------------------------------------
# Encrypted file provider — fallback.
# ---------------------------------------------------------------------------

class EncryptedFileProvider:
    """Key provider storing encrypted private keys in the vault.

    Key activation lifecycle (KEY-MANAGEMENT.md §15):
    GENERATE → VERIFY → REGISTER → AUTHORIZE → ACTIVATE
    """

    def __init__(self, vault: VaultStorage) -> None:
        self._vault = vault
        self._keys_dir = "keys"

    def _key_path(self, key_id: str) -> str:
        return f"{self._keys_dir}/{key_id}.enc"

    def _pub_path(self, key_id: str) -> str:
        return f"{self._keys_dir}/{key_id}.pub"

    def store_key(
        self,
        key_id: str,
        private_key: Ed25519PrivateKey,
        passphrase: str,
    ) -> None:
        """Encrypt and store a private key, and store the public key alongside."""
        raw = private_key_bytes(private_key)
        encrypted = encrypt_private_key(raw, passphrase)
        self._vault.write_bytes(self._key_path(key_id), encrypted)

        # Store public key in raw form (not secret).
        pub = public_key_bytes(private_key.public_key())
        self._vault.write_bytes(self._pub_path(key_id), pub)

    def retrieve_key(self, key_id: str, passphrase: str) -> Ed25519PrivateKey:
        """Decrypt and return a stored private key."""
        encrypted = self._vault.read_bytes(self._key_path(key_id))
        raw = decrypt_private_key(encrypted, passphrase)
        return load_private_key(raw)

    def retrieve_public_key(self, key_id: str) -> Ed25519PublicKey:
        """Return the stored public key (no passphrase needed)."""
        raw = self._vault.read_bytes(self._pub_path(key_id))
        return load_public_key(raw)

    def delete_key(self, key_id: str) -> None:
        """Delete both private and public key files."""
        self._vault.delete(self._key_path(key_id))
        self._vault.delete(self._pub_path(key_id))

    def list_keys(self) -> list[str]:
        """List stored key IDs."""
        files = self._vault.list_files(self._keys_dir)
        return [f.removesuffix(".enc") for f in files if f.endswith(".enc")]

    def has_key(self, key_id: str) -> bool:
        return self._vault.exists(self._key_path(key_id))


# ---------------------------------------------------------------------------
# macOS Keychain provider stub — KEY-MANAGEMENT.md §11.
# ---------------------------------------------------------------------------

class MacOSKeychainProvider:
    """Key provider using macOS Keychain via the ``keyring`` library.

    This is a Stage 2 integration per KEY-MANAGEMENT.md §11.
    Falls back to :class:`EncryptedFileProvider` if keyring is unavailable.
    """

    _SERVICE = "com.imprint.keys"

    def __init__(self) -> None:
        if not keychain_available():
            raise VaultError(
                "macOS Keychain provider requires the 'keyring' package. "
                "Install with: pip install imprint[keychain]"
            )
        import keyring as _keyring
        self._keyring = _keyring

    def store_key(self, key_id: str, private_key: Ed25519PrivateKey, passphrase: str) -> None:
        raw = private_key_bytes(private_key)
        encrypted = encrypt_private_key(raw, passphrase)
        self._keyring.set_password(self._SERVICE, key_id, encrypted.hex())

    def retrieve_key(self, key_id: str, passphrase: str) -> Ed25519PrivateKey:
        stored = self._keyring.get_password(self._SERVICE, key_id)
        if stored is None:
            raise VaultError(f"Key {key_id!r} not found in Keychain.")
        encrypted = bytes.fromhex(stored)
        raw = decrypt_private_key(encrypted, passphrase)
        return load_private_key(raw)

    def delete_key(self, key_id: str) -> None:
        try:
            self._keyring.delete_password(self._SERVICE, key_id)
        except Exception:
            pass

    def list_keys(self) -> list[str]:
        return []  # Keyring API doesn't support listing.

    def has_key(self, key_id: str) -> bool:
        return self._keyring.get_password(self._SERVICE, key_id) is not None
