"""Targeted unit tests to elevate subsystem coverage across weakest modules:
- imprint.verify.comparator
- imprint.vault.keychain
- imprint.formats (json, toml, yaml, xml, markdown, text)
- imprint.utils.encoding
- imprint.utils.logging
"""

from __future__ import annotations

import logging
from pathlib import Path
from unittest.mock import MagicMock, patch
import pytest

from imprint.core.exceptions import ValidationError, VaultError
from imprint.crypto.signing import (
    generate_signing_keypair,
    private_key_bytes,
    public_key_bytes,
)
from imprint.crypto.hashing import hash_bytes
from imprint.formats.json import dump_json, load_json
from imprint.formats.markdown import inject_attribution_section
from imprint.formats.text import inject_text_header
from imprint.formats.toml import load_toml
from imprint.formats.xml import extract_xml_imprint_tags
from imprint.formats import yaml as yaml_mod
from imprint.utils.encoding import (
    base64_decode,
    base64_encode,
    base64url_decode,
    base64url_encode,
    ensure_utf8_bytes,
    hex_decode,
    hex_encode,
    validate_utf8,
)
from imprint.utils.logging import configure_logging, get_logger, redact_secrets
from imprint.vault.keychain import MacOSKeychainProvider
from imprint.verify.comparator import ArtifactComparison, compare_artifacts
from imprint.verify.report import IntegrityStatus


# ===========================================================================
# 1. imprint.verify.comparator Tests
# ===========================================================================

def test_compare_artifacts_matching_and_scanned_files(tmp_path: Path):
    file1 = tmp_path / "src" / "main.py"
    file1.parent.mkdir(parents=True, exist_ok=True)
    file1.write_text("print('hello')", encoding="utf-8")
    d1 = hash_bytes(b"print('hello')")

    manifest_artifacts = [
        {
            "path": "src/main.py",
            "artifact_id": "IMPRINT-ART-001",
            "version_id": "IMPRINT-VER-001",
            "digest": {"value": d1},
        }
    ]

    # Explicit scanned_files passed
    comparisons, summary = compare_artifacts(
        project_root=tmp_path,
        manifest_artifacts=manifest_artifacts,
        scanned_files=[Path("src/main.py")],
    )
    assert summary.status == IntegrityStatus.MATCH
    assert summary.matching == 1
    assert summary.modified == 0
    assert summary.missing == 0
    assert summary.extra == 0
    assert comparisons[0].status == IntegrityStatus.MATCH


def test_compare_artifacts_missing_file(tmp_path: Path):
    manifest_artifacts = [
        {
            "path": "nonexistent.py",
            "artifact_id": "IMPRINT-ART-002",
            "version_id": "IMPRINT-VER-002",
            "digest": {"value": "abcdef"},
        }
    ]
    comparisons, summary = compare_artifacts(
        project_root=tmp_path,
        manifest_artifacts=manifest_artifacts,
        scanned_files=[],
    )
    assert summary.status == IntegrityStatus.MISMATCH
    assert summary.missing == 1
    assert comparisons[0].status == IntegrityStatus.MISSING
    assert comparisons[0].expected_digest == "abcdef"


def test_compare_artifacts_modified_file(tmp_path: Path):
    file1 = tmp_path / "modified.py"
    file1.write_text("current content", encoding="utf-8")
    actual_hash = hash_bytes(b"current content")

    manifest_artifacts = [
        {
            "path": "modified.py",
            "artifact_id": "IMPRINT-ART-MOD",
            "digest": {"value": "old_different_hash"},
        }
    ]

    comparisons, summary = compare_artifacts(
        project_root=tmp_path,
        manifest_artifacts=manifest_artifacts,
        scanned_files=[Path("modified.py")],
    )
    assert summary.status == IntegrityStatus.MISMATCH
    assert summary.modified == 1
    assert comparisons[0].status == IntegrityStatus.MISMATCH
    assert comparisons[0].actual_digest == actual_hash
    assert comparisons[0].expected_digest == "old_different_hash"


def test_compare_artifacts_hash_exception(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    file1 = tmp_path / "error.py"
    file1.write_text("error", encoding="utf-8")

    manifest_artifacts = [
        {
            "path": "error.py",
            "artifact_id": "IMPRINT-ART-003",
            "digest": {"value": "some_hash"},
        }
    ]

    def mock_hash_file(_p):
        raise OSError("Permission denied / disk I/O error")

    monkeypatch.setattr("imprint.verify.comparator.hash_file", mock_hash_file)

    comparisons, summary = compare_artifacts(
        project_root=tmp_path,
        manifest_artifacts=manifest_artifacts,
        scanned_files=[Path("error.py")],
    )
    assert summary.status == IntegrityStatus.MISMATCH
    assert summary.modified == 1
    assert comparisons[0].status == IntegrityStatus.UNSUPPORTED
    assert "Permission denied" in (comparisons[0].error or "")


def test_compare_artifacts_extra_files(tmp_path: Path):
    file1 = tmp_path / "valid.py"
    file1.write_text("content", encoding="utf-8")
    d1 = hash_bytes(b"content")

    extra = tmp_path / "extra.py"
    extra.write_text("extra", encoding="utf-8")

    manifest_artifacts = [
        {
            "path": "valid.py",
            "artifact_id": "IMPRINT-ART-004",
            "digest": {"value": d1},
        }
    ]

    comparisons, summary = compare_artifacts(
        project_root=tmp_path,
        manifest_artifacts=manifest_artifacts,
        scanned_files=[Path("valid.py"), Path("extra.py")],
    )
    assert summary.status == IntegrityStatus.EXTRA
    assert summary.matching == 1
    assert summary.extra == 1
    extra_cmp = [c for c in comparisons if c.path == "extra.py"][0]
    assert extra_cmp.status == IntegrityStatus.EXTRA
    assert extra_cmp.actual_digest is not None


def test_compare_artifacts_extra_files_hash_failure(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    extra = tmp_path / "extra.py"
    extra.write_text("extra", encoding="utf-8")

    def mock_hash_file(_p):
        raise OSError("Failed to read extra")

    monkeypatch.setattr("imprint.verify.comparator.hash_file", mock_hash_file)

    comparisons, summary = compare_artifacts(
        project_root=tmp_path,
        manifest_artifacts=[],
        scanned_files=[Path("extra.py")],
    )
    assert summary.status == IntegrityStatus.EXTRA
    assert summary.extra == 1
    assert comparisons[0].actual_digest is None


# ===========================================================================
# 2. imprint.vault.keychain Tests (MacOSKeychainProvider)
# ===========================================================================

def test_keychain_provider_unavailable():
    with patch("imprint.vault.keychain.keychain_available", return_value=False):
        with pytest.raises(VaultError, match="requires the 'keyring' package"):
            MacOSKeychainProvider()


def test_keychain_provider_operations():
    mock_keyring = MagicMock()
    mock_storage: dict[tuple[str, str], str] = {}

    def mock_set_password(service: str, username: str, password: str):
        mock_storage[(service, username)] = password

    def mock_get_password(service: str, username: str):
        return mock_storage.get((service, username))

    def mock_delete_password(service: str, username: str):
        if (service, username) in mock_storage:
            del mock_storage[(service, username)]
        else:
            raise RuntimeError("Key not found in mock keyring")

    mock_keyring.set_password.side_effect = mock_set_password
    mock_keyring.get_password.side_effect = mock_get_password
    mock_keyring.delete_password.side_effect = mock_delete_password

    with patch("imprint.vault.keychain.keychain_available", return_value=True):
        with patch.dict("sys.modules", {"keyring": mock_keyring}):
            provider = MacOSKeychainProvider()

            priv, pub = generate_signing_keypair()
            key_id = "test-macos-key"
            passphrase = "super-secret-passphrase"

            # Store key
            provider.store_key(key_id, priv, passphrase)
            assert provider.has_key(key_id)
            assert provider.list_keys() == []

            # Retrieve key
            retrieved_priv = provider.retrieve_key(key_id, passphrase)
            assert private_key_bytes(retrieved_priv) == private_key_bytes(priv)

            # Retrieve missing key
            with pytest.raises(VaultError, match="not found in Keychain"):
                provider.retrieve_key("missing-key", passphrase)

            # Delete key
            provider.delete_key(key_id)
            assert not provider.has_key(key_id)

            # Delete nonexistent key (exception handled gracefully)
            provider.delete_key("already-deleted")


# ===========================================================================
# 3. imprint.formats Tests
# ===========================================================================

def test_formats_json(tmp_path: Path):
    data = {"name": "imprint", "version": "0.2.1"}
    json_path = tmp_path / "test.json"
    json_path.write_text(dump_json(data), encoding="utf-8")

    # Load from Path
    res1 = load_json(json_path)
    assert res1 == data

    # Load from path string that exists
    res2 = load_json(str(json_path))
    assert res2 == data

    # Load from raw json string
    res3 = load_json('{"key": "value"}')
    assert res3 == {"key": "value"}

    # Load from primitive json string without { or [
    res4 = load_json('123')
    assert res4 == 123


def test_formats_toml(tmp_path: Path):
    toml_path = tmp_path / "test.toml"
    content = '[project]\nname = "imprint"\nversion = "0.2.1"\n'
    toml_path.write_text(content, encoding="utf-8")

    # Load from Path
    res1 = load_toml(toml_path)
    assert res1["project"]["name"] == "imprint"

    # Load from str path
    res2 = load_toml(str(toml_path))
    assert res2["project"]["name"] == "imprint"

    # Load from raw string
    res3 = load_toml(content)
    assert res3["project"]["name"] == "imprint"


def test_formats_yaml(tmp_path: Path):
    data = {"project": "imprint", "modules": ["vault", "crypto"]}
    yaml_str = yaml_mod.dump_yaml(data)
    assert "project: imprint" in yaml_str

    yaml_path = tmp_path / "test.yaml"
    yaml_path.write_text(yaml_str, encoding="utf-8")

    # Load from Path
    res1 = yaml_mod.load_yaml(yaml_path)
    assert res1["project"] == "imprint"

    # Load from str path
    res2 = yaml_mod.load_yaml(str(yaml_path))
    assert res2["project"] == "imprint"

    # Load from raw string
    res3 = yaml_mod.load_yaml(yaml_str)
    assert res3["project"] == "imprint"

    # When yaml is missing
    with patch.object(yaml_mod, "yaml", None):
        with pytest.raises(ImportError, match="pyyaml is required"):
            yaml_mod.load_yaml(yaml_path)
        with pytest.raises(ImportError, match="pyyaml is required"):
            yaml_mod.dump_yaml(data)


def test_formats_xml():
    xml_data = """<?xml version="1.0" encoding="UTF-8"?>
    <root>
        <imprint_author>Arpit</imprint_author>
        <item imprint_meta="value123" />
    </root>
    """
    tags = extract_xml_imprint_tags(xml_data)
    assert tags.get("imprint_author") == "Arpit"
    assert tags.get("imprint_meta") == "value123"

    # Malformed XML returns empty dict gracefully
    assert extract_xml_imprint_tags("<unclosed tag") == {}


def test_formats_markdown():
    initial = "# My Project\n\nSome description."
    section = "## Attribution\nAuthored by Arpit."

    # Inject first time
    result = inject_attribution_section(initial, section)
    assert "## Attribution" in result
    assert "Authored by Arpit." in result

    # Inject second time (already present)
    result2 = inject_attribution_section(result, section)
    assert result2 == result


def test_formats_text():
    content = "Sample text file content."
    header = "# Managed by IMPRINT"

    # Inject first time
    res = inject_text_header(content, header)
    assert res.startswith("# Managed by IMPRINT\nSample text")

    # Inject second time (already present)
    res2 = inject_text_header(res, header)
    assert res2 == res


# ===========================================================================
# 4. imprint.utils.encoding Tests
# ===========================================================================

def test_encoding_hex():
    data = b"hello world"
    encoded = hex_encode(data)
    assert encoded == "68656c6c6f20776f726c64"
    assert hex_decode(encoded) == data

    with pytest.raises(ValidationError, match="Invalid hexadecimal"):
        hex_decode("not-valid-hex-zzz")


def test_encoding_base64url():
    data = b"hello \xfe\xff world"
    encoded = base64url_encode(data)
    assert base64url_decode(encoded) == data

    with pytest.raises(ValidationError, match="Invalid base64url"):
        base64url_decode("===invalid-base64url!!")


def test_encoding_base64():
    data = b"standard base64 test"
    encoded = base64_encode(data)
    assert base64_decode(encoded) == data

    with pytest.raises(ValidationError, match="Invalid base64"):
        base64_decode("invalid base64 characters ~!@#$")


def test_encoding_utf8():
    text = "IMPRINT \u2014 \u00e9\u00e0\u00fc"
    raw_bytes = ensure_utf8_bytes(text)
    assert validate_utf8(raw_bytes) == text

    # Malformed UTF-8
    with pytest.raises(ValidationError, match="Malformed UTF-8"):
        validate_utf8(b"\x80\x81\xfe\xff")


# ===========================================================================
# 5. imprint.utils.logging Tests
# ===========================================================================

def test_logging_redact_secrets():
    data = {
        "project_id": "IMPRINT-P-123",
        "private_key": "raw_secret_material",
        "master_secret": "sensitive_val",
        "passphrase": "my-password",
        "nested": {
            "token": "safe",
            "recovery_key": "should_be_redacted",
            "deeper": {
                "key_bytes": "also_redacted",
                "normal": 42,
            },
        },
    }
    redacted = redact_secrets(data)
    assert redacted["project_id"] == "IMPRINT-P-123"
    assert redacted["private_key"] == "[REDACTED]"
    assert redacted["master_secret"] == "[REDACTED]"
    assert redacted["passphrase"] == "[REDACTED]"
    assert redacted["nested"]["token"] == "safe"
    assert redacted["nested"]["recovery_key"] == "[REDACTED]"
    assert redacted["nested"]["deeper"]["key_bytes"] == "[REDACTED]"
    assert redacted["nested"]["deeper"]["normal"] == 42


def test_logging_configuration():
    logger = get_logger("test")
    assert logger.name == "imprint.test"

    # Test configure_logging levels
    configure_logging(verbose=True)
    root_imprint_logger = logging.getLogger("imprint")
    assert root_imprint_logger.level == logging.DEBUG

    configure_logging(quiet=True)
    assert root_imprint_logger.level == logging.WARNING

    configure_logging(verbose=False, quiet=False)
    assert root_imprint_logger.level == logging.INFO
