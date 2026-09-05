"""IMPRINT-1 identifier generators.

Opaque, cryptographically random identifiers per CRYPTOGRAPHIC-SPEC.md §24
and IDENTITY-MODEL.md §29.  Format: ``IMPRINT-{prefix}-{base64url_opaque}``.
"""

from __future__ import annotations

import os
import re

from imprint.core.exceptions import ValidationError
from imprint.utils.encoding import base64url_encode


# Central identifier regex from IDENTITY-MODEL.md §29.
_ID_RE = re.compile(r"^IMPRINT-[A-Z0-9]{1,4}-[A-Za-z0-9_-]{8,128}$")

# Registered prefix types from REGISTRY-SPEC.md §6.
REGISTERED_PREFIXES: frozenset[str] = frozenset({
    "R",     # Root identity
    "M1",    # Master identity
    "P",     # Project
    "F",     # Artifact (file)
    "V",     # Artifact version
    "Q",     # Release
    "K",     # Key
    "D",     # Delegation
    "MF",    # Manifest
    "S",     # Signature
    "FP",    # Fingerprint
    "L",     # Lineage event
    "VR",    # Verification result
    "EV",    # Evidence
    "M",     # Marker
})


def generate_id(prefix: str, byte_length: int = 16) -> str:
    """Generate a cryptographically random IMPRINT identifier.

    Parameters
    ----------
    prefix:
        One of the registered prefix types (e.g. ``"P"``, ``"MF"``).
    byte_length:
        Number of random bytes (default 16 = 128 bits of entropy).

    Returns
    -------
    str
        An identifier matching ``IMPRINT-{prefix}-{opaque}``.
    """
    if prefix not in REGISTERED_PREFIXES:
        raise ValidationError(
            f"Unknown identifier prefix {prefix!r}.  "
            f"Registered: {sorted(REGISTERED_PREFIXES)}"
        )
    opaque = base64url_encode(os.urandom(byte_length))
    identifier = f"IMPRINT-{prefix}-{opaque}"
    if not _ID_RE.match(identifier):
        raise ValidationError(f"Generated identifier failed format check: {identifier!r}")
    return identifier


def validate_id(value: str, expected_prefix: Optional[str] = None) -> str:
    """Validate that *value* is a well-formed IMPRINT identifier.

    If *expected_prefix* is given, ensures it matches.
    Raises :class:`ValidationError` on failure, returns *value* unchanged on
    success.
    """
    if not isinstance(value, str) or not value:
        raise ValidationError("Identifier must be a non-empty string.")
    if expected_prefix:
        full_prefix = f"IMPRINT-{expected_prefix}-"
        if not value.startswith(full_prefix):
            raise ValidationError(
                f"Identifier {value!r} must start with {full_prefix!r}."
            )
    if not _ID_RE.match(value):
        raise ValidationError(f"Identifier {value!r} has invalid IMPRINT syntax.")
    return value
