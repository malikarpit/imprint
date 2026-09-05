"""IMPRINT-1 time utilities.

UTC-only timestamps per the protocol requirement that all IMPRINT timestamps
are timezone-aware UTC (CANONICALIZATION.md §4, identity/artifact models).
"""

from __future__ import annotations

from datetime import datetime, timezone

from imprint.core.exceptions import ValidationError


def utc_now() -> datetime:
    """Return the current time in UTC with timezone info."""
    return datetime.now(timezone.utc)


def validate_timezone_aware(dt: datetime, field_name: str = "timestamp") -> datetime:
    """Ensure *dt* is timezone-aware; raise if naive."""
    if dt.tzinfo is None:
        raise ValidationError(f"{field_name} must be timezone-aware (UTC).")
    return dt


def to_iso8601(dt: datetime) -> str:
    """Format *dt* as ISO 8601 string with UTC offset."""
    validate_timezone_aware(dt)
    return dt.isoformat()


def from_iso8601(text: str) -> datetime:
    """Parse an ISO 8601 string into a timezone-aware datetime."""
    try:
        dt = datetime.fromisoformat(text)
    except (ValueError, TypeError) as exc:
        raise ValidationError(f"Invalid ISO 8601 timestamp: {text!r}") from exc
    if dt.tzinfo is None:
        raise ValidationError(f"Parsed timestamp must include timezone: {text!r}")
    return dt
