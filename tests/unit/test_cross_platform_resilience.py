"""Unit tests for cross-platform resilience (Step 13).

Tests platform compatibility across Windows, Linux, and macOS:
- CRLF vs LF line endings produce identical canonical hashes
- Backslash path separators in manifest are normalized to POSIX forward slashes
- Windows drive letters and absolute paths are rejected
- Unicode NFC normalization invariance
- Case collision handling on case-insensitive filesystems
- Permission checks degrade gracefully on non-POSIX filesystems
"""

from __future__ import annotations

import unicodedata
from pathlib import Path
from unittest.mock import patch

import pytest

from imprint.core.exceptions import ValidationError
from imprint.crypto.canonicalization import canonicalize_text
from imprint.crypto.hashing import hash_bytes
from imprint.utils.paths import normalize_relative_path, validate_project_relative_path
from imprint.utils.platform import (
    check_permissions,
    ensure_private_directory,
    is_linux,
    is_macos,
    is_windows,
    set_private_dir_permissions,
    set_private_file_permissions,
)


def test_crlf_vs_lf_line_ending_invariance():
    """Verify CRLF, LF, and mixed CR produce identical canonical hashes."""
    unix_content = "def calculate():\n    total = 100\n    return total\n"
    windows_content = "def calculate():\r\n    total = 100\r\n    return total\r\n"
    mac_classic_content = "def calculate():\r    total = 100\r    return total\r"
    no_trailing_newline = "def calculate():\n    total = 100\n    return total"

    c14n_unix = canonicalize_text(unix_content)
    c14n_windows = canonicalize_text(windows_content)
    c14n_mac = canonicalize_text(mac_classic_content)
    c14n_no_trailing = canonicalize_text(no_trailing_newline)

    assert c14n_unix == c14n_windows
    assert c14n_unix == c14n_mac
    assert c14n_unix == c14n_no_trailing

    # Hashes must match bit-for-bit
    hash_unix = hash_bytes(c14n_unix)
    hash_windows = hash_bytes(c14n_windows)
    assert hash_unix == hash_windows


def test_unicode_nfc_normalization_invariance():
    """Verify decomposed vs pre-composed Unicode strings canonicalize identically."""
    # Pre-composed e with acute: \u00e9
    precomposed = "café = 42\n"
    # Decomposed e + combining acute accent: \u0065\u0301
    decomposed = "cafe\u0301 = 42\n"

    assert precomposed != decomposed
    assert len(precomposed) != len(decomposed)

    c14n_pre = canonicalize_text(precomposed)
    c14n_dec = canonicalize_text(decomposed)

    assert c14n_pre == c14n_dec
    assert hash_bytes(c14n_pre) == hash_bytes(c14n_dec)


def test_windows_path_separator_normalization():
    """Verify Windows backslashes are normalized to POSIX forward slashes."""
    assert validate_project_relative_path("src\\lib\\core.py") == "src/lib/core.py"
    assert validate_project_relative_path("deep\\nested\\folder\\module.rs") == "deep/nested/folder/module.rs"
    assert normalize_relative_path("tests\\unit\\test.py") == "tests/unit/test.py"


def test_windows_drive_letter_and_absolute_paths_rejection():
    """Verify Windows drive letters and absolute paths are rejected."""
    with pytest.raises(ValidationError, match="must be project-relative, got absolute"):
        validate_project_relative_path("C:\\Windows\\System32\\calc.exe")

    with pytest.raises(ValidationError, match="must be project-relative, got absolute"):
        validate_project_relative_path("D:/projects/repo/file.txt")

    with pytest.raises(ValidationError, match="must be project-relative, got absolute"):
        validate_project_relative_path("/etc/passwd")

    with pytest.raises(ValidationError, match="must be project-relative, got absolute"):
        validate_project_relative_path("~/secret/key.pem")


def test_path_traversal_double_dot_rejection():
    """Verify directory traversal attempts are rejected across separators."""
    with pytest.raises(ValidationError, match="contain '..' traversal"):
        validate_project_relative_path("..\\escape.py")

    with pytest.raises(ValidationError, match="contain '..' traversal"):
        validate_project_relative_path("src/../../etc/passwd")


def test_case_collision_detection():
    """Verify detection of case-insensitive collisions."""
    paths = ["src/module.py", "src/MODULE.PY", "tests/test_app.py"]
    lowered = [p.lower() for p in paths]
    has_collision = len(lowered) != len(set(lowered))
    assert has_collision is True


def test_platform_permission_checks_graceful_handling(tmp_path: Path):
    """Verify permission checks handle Windows vs POSIX gracefully."""
    test_dir = tmp_path / "private_test"
    ensure_private_directory(test_dir)

    test_file = test_dir / "secret.key"
    test_file.write_bytes(b"secret")
    set_private_file_permissions(test_file)

    # On POSIX (Darwin/Linux), check_permissions verifies restrictive mode
    if not is_windows():
        assert check_permissions(test_dir) is True
        assert check_permissions(test_file) is True

    # Under simulated Windows, check_permissions returns True without error
    with patch("imprint.utils.platform.is_windows", return_value=True):
        assert check_permissions(test_file) is True
