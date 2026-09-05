"""Tests for utility modules."""

from pathlib import Path
from imprint.utils.paths import validate_project_relative_path, safe_join, default_exclusions
from imprint.verify.scanner import _is_excluded
from imprint.utils.encoding import base64url_encode, base64url_decode, hex_encode, hex_decode, validate_utf8
from imprint.utils.time import utc_now, to_iso8601, from_iso8601
from imprint.utils.platform import is_macos, is_linux, is_windows, keychain_available
from imprint.utils.logging import configure_logging, get_logger
from imprint.utils.files import atomic_write_bytes, atomic_write_text, safe_read_text


def test_paths_utilities(tmp_path):
    p = validate_project_relative_path("src/imprint/core.py")
    assert p == "src/imprint/core.py"

    joined = safe_join(tmp_path, "sub/file.txt")
    assert str(joined).startswith(str(tmp_path))

    exclusions = default_exclusions()
    assert _is_excluded(".git/config", exclusions)
    assert _is_excluded("node_modules/pkg/index.js", exclusions)
    assert not _is_excluded("src/main.py", exclusions)


def test_encoding_utilities():
    data = b"Hello Imprint Security!"
    encoded = base64url_encode(data)
    decoded = base64url_decode(encoded)
    assert decoded == data

    hex_str = hex_encode(data)
    assert hex_decode(hex_str) == data
    assert validate_utf8(data) == "Hello Imprint Security!"


def test_time_utilities():
    now = utc_now()
    iso = to_iso8601(now)
    parsed = from_iso8601(iso)
    assert parsed.year == now.year


def test_platform_utilities():
    assert is_macos() or is_linux() or is_windows()
    assert isinstance(keychain_available(), bool)


def test_files_utilities(tmp_path):
    target = tmp_path / "test.txt"
    atomic_write_text(target, "hello atomic world")
    assert target.exists()
    content = safe_read_text(target)
    assert content == "hello atomic world"

    target_bytes = tmp_path / "test.bin"
    atomic_write_bytes(target_bytes, b"\x00\x01\x02")
    assert target_bytes.read_bytes() == b"\x00\x01\x02"


def test_logging_utilities():
    configure_logging(verbose=True)
    logger = get_logger("test_logger")
    logger.info("Test logging message")
