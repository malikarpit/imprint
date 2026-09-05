"""IMPRINT-1 canonicalization engine.

Implements ``imprint-c14n-1`` profile: deterministic JSON serialization
following RFC 8785 (JCS) principles, and text canonicalization for source
artifacts.

Source: CANONICALIZATION.md §1–§27, CRYPTOGRAPHIC-SPEC.md §36.
"""

from __future__ import annotations

import json
import math
import unicodedata
from typing import Any

from imprint.core.exceptions import CanonicalizationError

PROFILE_ID = "imprint-c14n-1"


# ---------------------------------------------------------------------------
# JSON canonicalization (RFC 8785 / JCS-aligned).
# ---------------------------------------------------------------------------

def _canonical_value(value: Any) -> str:
    """Recursively serialise *value* into canonical JSON text."""
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, int):
        return str(value)
    if isinstance(value, float):
        if math.isnan(value) or math.isinf(value):
            raise CanonicalizationError("NaN/Infinity cannot be canonicalized.")
        # Shortest IEEE 754 representation.
        return json.dumps(value)
    if isinstance(value, str):
        # JSON string with \\uXXXX escaping for control chars.
        return json.dumps(value, ensure_ascii=False)
    if isinstance(value, (list, tuple)):
        elements = ",".join(_canonical_value(v) for v in value)
        return f"[{elements}]"
    if isinstance(value, dict):
        # RFC 8785: sort members by their UTF-16 code-unit representation.
        # In Python this is equivalent to sorting by the raw string key.
        pairs = sorted(value.items(), key=lambda kv: kv[0])
        members = ",".join(
            f"{json.dumps(k, ensure_ascii=False)}:{_canonical_value(v)}"
            for k, v in pairs
        )
        return "{" + members + "}"
    raise CanonicalizationError(
        f"Unsupported type for canonicalization: {type(value).__name__}"
    )


def canonicalize_json(obj: dict) -> bytes:
    """Return the canonical UTF-8 byte sequence for *obj*.

    The result is deterministic for identical logical input under the
    ``imprint-c14n-1`` profile (CANONICALIZATION.md §4).
    """
    if not isinstance(obj, dict):
        raise CanonicalizationError("Top-level canonical object must be a dict.")
    text = _canonical_value(obj)
    return text.encode("utf-8")


def canonicalize_for_signing(obj: dict) -> bytes:
    """Canonicalize *obj* for signing, excluding the ``signature`` field.

    Source: CANONICALIZATION.md §19–§20 — self-reference avoidance.
    """
    filtered = {k: v for k, v in obj.items() if k != "signature"}
    return canonicalize_json(filtered)


# ---------------------------------------------------------------------------
# Text canonicalization for source artifacts.
# ---------------------------------------------------------------------------

def canonicalize_text(content: str) -> bytes:
    """Canonicalize a text artifact for hashing.

    Rules (CANONICALIZATION.md §10–§12):
    - LF line endings (no CRLF/CR).
    - NFC Unicode normalization (§9).
    - UTF-8 encoding (§11).
    - Terminal newline always present (§12).
    """
    # Normalise line endings to LF.
    normalised = content.replace("\r\n", "\n").replace("\r", "\n")
    # NFC Unicode normalisation.
    normalised = unicodedata.normalize("NFC", normalised)
    # Ensure terminal newline.
    if normalised and not normalised.endswith("\n"):
        normalised += "\n"
    return normalised.encode("utf-8")
