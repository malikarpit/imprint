"""Adversarial tests for canonicalization invariance and edge cases."""

from __future__ import annotations

import math
import pytest

from imprint.core.exceptions import CanonicalizationError
from imprint.crypto.canonicalization import canonicalize_json, canonicalize_text


def test_json_canonicalization_key_ordering_invariance() -> None:
    # Different key insertion orders must yield identical canonical bytes
    dict_a = {"z": 100, "a": "first", "m": [3, 2, 1]}
    dict_b = {"a": "first", "m": [3, 2, 1], "z": 100}
    dict_c = {"m": [3, 2, 1], "z": 100, "a": "first"}

    bytes_a = canonicalize_json(dict_a)
    bytes_b = canonicalize_json(dict_b)
    bytes_c = canonicalize_json(dict_c)

    assert bytes_a == bytes_b == bytes_c
    assert bytes_a == b'{"a":"first","m":[3,2,1],"z":100}'


def test_json_canonicalization_rejects_nan_and_infinity() -> None:
    with pytest.raises(CanonicalizationError):
        canonicalize_json({"val": float("nan")})

    with pytest.raises(CanonicalizationError):
        canonicalize_json({"val": float("inf")})

    with pytest.raises(CanonicalizationError):
        canonicalize_json({"val": float("-inf")})


def test_json_canonicalization_nested_types() -> None:
    nested = {
        "flag": True,
        "empty": None,
        "sub": {
            "arr": [False, None, 42, 3.14],
        },
    }
    canon = canonicalize_json(nested)
    assert b'"flag":true' in canon
    assert b'"empty":null' in canon
    assert b'"arr":[false,null,42,3.14]' in canon


def test_text_canonicalization_line_endings() -> None:
    text_crlf = "line 1\r\nline 2\r\nline 3\r\n"
    text_lf = "line 1\nline 2\nline 3\n"
    text_cr = "line 1\rline 2\rline 3\r"

    assert canonicalize_text(text_crlf) == canonicalize_text(text_lf)
    assert canonicalize_text(text_cr) == canonicalize_text(text_lf)


def test_text_canonicalization_terminal_newline_and_unicode_nfc() -> None:
    # Text without terminal newline gets one appended
    no_newline = "line 1\nline 2"
    with_newline = "line 1\nline 2\n"
    assert canonicalize_text(no_newline) == with_newline.encode("utf-8")

    # NFD decomposed unicode normalized to NFC
    nfd_e_accent = "Re\u0301ne\u0301"  # e + combining acute accent
    nfc_e_accent = "R\u00e9n\u00e9"  # precomposed Réné
    assert canonicalize_text(nfd_e_accent) == canonicalize_text(nfc_e_accent)


def test_unicode_utf8_invariance() -> None:
    payload = {"greeting": "こんにちは世界", "emojis": "🚀🔐", "author": "René"}
    canon = canonicalize_json(payload)
    # UTF-8 encoded
    assert "こんにちは世界".encode("utf-8") in canon
    assert "🚀🔐".encode("utf-8") in canon
    assert "René".encode("utf-8") in canon
