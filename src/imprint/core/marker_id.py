"""IMPRINT-1 marker identifier helpers.

Thin wrappers around :mod:`imprint.core.file_id` for marker-specific IDs.
"""

from __future__ import annotations

from imprint.core.file_id import generate_id, validate_id


def generate_marker_id() -> str:
    """Generate a marker identifier (``IMPRINT-M-...``)."""
    return generate_id("M")


def validate_marker_id(value: str) -> str:
    """Validate a marker identifier."""
    return validate_id(value, "M")
