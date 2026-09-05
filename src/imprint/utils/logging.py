"""IMPRINT-1 structured logging.

Provides a safe logger that redacts secret fields per KEY-MANAGEMENT.md §30:
private keys, master secrets, recovery material must never be logged.
"""

from __future__ import annotations

import logging
import re
from typing import Any


_SECRET_PATTERNS = re.compile(
    r"(secret|private|key_bytes|passphrase|password|recovery|master_secret)",
    re.IGNORECASE,
)

_REDACTED = "[REDACTED]"


def get_logger(name: str) -> logging.Logger:
    """Return a logger using the IMPRINT namespace."""
    return logging.getLogger(f"imprint.{name}")


def redact_secrets(data: dict[str, Any]) -> dict[str, Any]:
    """Return a shallow copy of *data* with secret-looking values redacted."""
    result: dict[str, Any] = {}
    for key, value in data.items():
        if _SECRET_PATTERNS.search(key):
            result[key] = _REDACTED
        elif isinstance(value, dict):
            result[key] = redact_secrets(value)
        else:
            result[key] = value
    return result


def configure_logging(verbose: bool = False, quiet: bool = False) -> None:
    """Configure the root IMPRINT logger."""
    level = logging.DEBUG if verbose else (logging.WARNING if quiet else logging.INFO)
    handler = logging.StreamHandler()
    handler.setFormatter(
        logging.Formatter("%(levelname)s [%(name)s] %(message)s")
    )
    root = logging.getLogger("imprint")
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(level)
