"""IMPRINT-1 encoding utilities.

Hex, base64url, and UTF-8 helpers per CANONICALIZATION.md §9–§11.
"""

from __future__ import annotations

import base64

from imprint.core.exceptions import ValidationError


def hex_encode(data: bytes) -> str:
    """Encode *data* as lowercase hexadecimal."""
    return data.hex()


def hex_decode(hex_str: str) -> bytes:
    """Decode a hexadecimal string, raising on invalid input."""
    try:
        return bytes.fromhex(hex_str)
    except ValueError as exc:
        raise ValidationError(f"Invalid hexadecimal: {hex_str!r}") from exc


def base64url_encode(data: bytes) -> str:
    """Encode *data* using base64url (no padding)."""
    return base64.urlsafe_b64encode(data).rstrip(b"=").decode("ascii")


def base64url_decode(encoded: str) -> bytes:
    """Decode a base64url string, adding padding as needed."""
    padded = encoded + "=" * (-len(encoded) % 4)
    try:
        return base64.urlsafe_b64decode(padded)
    except Exception as exc:
        raise ValidationError(f"Invalid base64url: {encoded!r}") from exc


def base64_encode(data: bytes) -> str:
    """Standard base64 encoding (with padding)."""
    return base64.b64encode(data).decode("ascii")


def base64_decode(encoded: str) -> bytes:
    """Standard base64 decoding."""
    try:
        return base64.b64decode(encoded)
    except Exception as exc:
        raise ValidationError(f"Invalid base64: {encoded!r}") from exc


def validate_utf8(data: bytes) -> str:
    """Decode UTF-8 bytes, rejecting malformed sequences (CANONICALIZATION.md §11)."""
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError as exc:
        raise ValidationError(f"Malformed UTF-8: {exc}") from exc


def ensure_utf8_bytes(text: str) -> bytes:
    """Encode a string to UTF-8 bytes."""
    return text.encode("utf-8")
