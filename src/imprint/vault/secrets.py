"""IMPRINT-1 secret encryption and management.

Private key encryption/decryption using PBKDF2-HMAC-SHA256 + AES-256-GCM.

Source: KEY-MANAGEMENT.md §16, §30; CRYPTOGRAPHIC-SPEC.md §38–§39.
"""

from __future__ import annotations

import os
import struct
from typing import Optional

from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from cryptography.hazmat.primitives import hashes

from imprint.core.exceptions import VaultError


# KDF parameters.
_PBKDF2_ITERATIONS = 600_000
_SALT_LENGTH = 32
_KEY_LENGTH = 32  # AES-256.
_NONCE_LENGTH = 12  # AES-GCM standard nonce.

# Magic header for format detection.
_MAGIC = b"IMPRINT-ENC-1"


def encrypt_private_key(key_bytes: bytes, passphrase: str) -> bytes:
    """Encrypt *key_bytes* using a passphrase.

    Format:
    ``MAGIC | salt(32) | nonce(12) | ciphertext+tag``

    The passphrase is stretched with PBKDF2-HMAC-SHA256 (600k iterations).
    """
    if not passphrase:
        raise VaultError("Passphrase must not be empty.")
    if not key_bytes:
        raise VaultError("Key material must not be empty.")

    salt = os.urandom(_SALT_LENGTH)
    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=_KEY_LENGTH,
        salt=salt,
        iterations=_PBKDF2_ITERATIONS,
    )
    derived_key = kdf.derive(passphrase.encode("utf-8"))

    nonce = os.urandom(_NONCE_LENGTH)
    aesgcm = AESGCM(derived_key)
    ciphertext = aesgcm.encrypt(nonce, key_bytes, associated_data=_MAGIC)

    return _MAGIC + salt + nonce + ciphertext


def decrypt_private_key(encrypted: bytes, passphrase: str) -> bytes:
    """Decrypt *encrypted* using the passphrase.

    Raises :class:`VaultError` on failure (wrong passphrase, corrupted data).
    """
    if not passphrase:
        raise VaultError("Passphrase must not be empty.")

    magic_len = len(_MAGIC)
    min_len = magic_len + _SALT_LENGTH + _NONCE_LENGTH + 16  # 16 = GCM tag.
    if len(encrypted) < min_len:
        raise VaultError("Encrypted data too short or corrupted.")

    if encrypted[:magic_len] != _MAGIC:
        raise VaultError("Invalid encryption format (magic header mismatch).")

    offset = magic_len
    salt = encrypted[offset : offset + _SALT_LENGTH]
    offset += _SALT_LENGTH
    nonce = encrypted[offset : offset + _NONCE_LENGTH]
    offset += _NONCE_LENGTH
    ciphertext = encrypted[offset:]

    kdf = PBKDF2HMAC(
        algorithm=hashes.SHA256(),
        length=_KEY_LENGTH,
        salt=salt,
        iterations=_PBKDF2_ITERATIONS,
    )
    derived_key = kdf.derive(passphrase.encode("utf-8"))

    aesgcm = AESGCM(derived_key)
    try:
        plaintext = aesgcm.decrypt(nonce, ciphertext, associated_data=_MAGIC)
    except Exception as exc:
        raise VaultError(
            "Decryption failed — wrong passphrase or corrupted data."
        ) from exc

    return plaintext
