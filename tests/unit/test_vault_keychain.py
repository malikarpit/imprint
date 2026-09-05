"""Tests for vault storage and keychain providers."""

from imprint.vault.storage import VaultStorage
from imprint.vault.keychain import EncryptedFileProvider, KeyProvider
from imprint.crypto.signing import generate_signing_keypair, private_key_bytes, public_key_bytes


def test_vault_storage_crud(tmp_path):
    storage = VaultStorage(vault_root=tmp_path / "vault")
    storage.write_bytes("test/sample.dat", b"secret payload")
    assert storage.exists("test/sample.dat")
    assert storage.read_bytes("test/sample.dat") == b"secret payload"

    files = storage.list_files("test")
    assert "sample.dat" in files

    storage.delete("test/sample.dat")
    assert not storage.exists("test/sample.dat")


def test_encrypted_file_provider(tmp_path):
    storage = VaultStorage(vault_root=tmp_path / "vault")
    provider = EncryptedFileProvider(storage)
    assert isinstance(provider, KeyProvider)

    priv_key, pub_key = generate_signing_keypair()
    passphrase = "test-strong-passphrase"
    key_id = "test-key-id"

    provider.store_key(key_id, priv_key, passphrase)
    assert provider.has_key(key_id)
    assert key_id in provider.list_keys()

    retrieved_pub = provider.retrieve_public_key(key_id)
    assert public_key_bytes(retrieved_pub) == public_key_bytes(pub_key)

    retrieved_priv = provider.retrieve_key(key_id, passphrase)
    assert private_key_bytes(retrieved_priv) == private_key_bytes(priv_key)

    provider.delete_key(key_id)
    assert not provider.has_key(key_id)
    assert key_id not in provider.list_keys()
