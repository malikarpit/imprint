"""IMPRINT-1 public identity-domain models.

This module contains non-secret identity objects and lifecycle-safe operations.
Private keys and recovery secrets are deliberately outside these data classes.
The implementation uses opaque identifiers and explicit object types so a
project ID cannot accidentally be interpreted as an artifact ID.

Source: IDENTITY-MODEL.md, IDENTITY-LIFECYCLE.md, KEY-MANAGEMENT.md §13.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import re
from typing import Mapping, Optional, Sequence

from .exceptions import InvariantViolation, IdentityError, ValidationError


# Central identifier regex — IDENTITY-MODEL.md §29.
_ID_RE = re.compile(r"^IMPRINT-[A-Z0-9]{1,4}-[A-Za-z0-9_-]{8,128}$")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


def _validate_id(value: str, expected_prefix: str) -> str:
    """Validate that *value* starts with *expected_prefix* and matches the
    IMPRINT identifier format."""
    if not isinstance(value, str) or not value:
        raise ValidationError("Identifier must be a non-empty string.")
    if not value.startswith(expected_prefix):
        raise ValidationError(
            f"Identifier {value!r} must start with {expected_prefix!r}."
        )
    if not _ID_RE.match(value):
        raise ValidationError(f"Identifier {value!r} has invalid IMPRINT syntax.")
    return value


# ---------------------------------------------------------------------------
# Identity lifecycle states — IDENTITY-LIFECYCLE.md §2, state machine §26.
# ---------------------------------------------------------------------------

class IdentityStatus(str, Enum):
    ACTIVE = "active"
    SUSPENDED = "suspended"
    SUPERSEDED = "superseded"
    REVOKED = "revoked"
    COMPROMISED = "compromised"
    EXPIRED = "expired"
    RETIRED = "retired"


class Visibility(str, Enum):
    PUBLIC = "public"
    PROJECT_PUBLIC = "project_public"
    PRIVATE = "private"
    SECRET_REFERENCE = "secret_reference"


# ---------------------------------------------------------------------------
# Key purpose separation — CRYPTOGRAPHIC-SPEC.md §8.
# ---------------------------------------------------------------------------

class KeyPurpose(str, Enum):
    ROOT_AUTHORITY = "root_authority"
    IDENTITY_SIGNING = "identity_signing"
    PROJECT_SIGNING = "project_signing"
    RELEASE_SIGNING = "release_signing"
    BUILD_ATTESTATION = "build_attestation"
    DELEGATION = "delegation"
    RECOVERY = "recovery"


class KeyStatus(str, Enum):
    CREATED = "created"
    ACTIVE = "active"
    SUSPENDED = "suspended"
    REVOKED = "revoked"
    EXPIRED = "expired"
    COMPROMISED = "compromised"
    RETIRED = "retired"


# ---------------------------------------------------------------------------
# Contributor roles — IMPRINT-1-SPEC.md §22.
# ---------------------------------------------------------------------------

class ContributorRole(str, Enum):
    AUTHOR = "author"
    CONTRIBUTOR = "contributor"
    MAINTAINER = "maintainer"
    REVIEWER = "reviewer"
    BUILDER = "builder"
    SIGNER = "signer"
    RELEASE_MANAGER = "release_manager"


# ---------------------------------------------------------------------------
# Public key reference — KEY-MANAGEMENT.md §13.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PublicKeyReference:
    """Non-secret reference to a public verification key."""

    key_id: str
    algorithm: str
    public_key_bytes: bytes
    purpose: KeyPurpose
    status: KeyStatus = KeyStatus.CREATED
    valid_from: Optional[datetime] = None
    valid_until: Optional[datetime] = None
    provider: Optional[str] = None

    def __post_init__(self) -> None:
        _validate_id(self.key_id, "IMPRINT-K-")
        if not self.algorithm:
            raise ValidationError("Key algorithm must be specified.")
        if not self.public_key_bytes:
            raise ValidationError("Public key bytes must not be empty.")


# ---------------------------------------------------------------------------
# Key binding — links identity to key with scope.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class KeyBinding:
    """Associates an identity with a key and its authorised scope."""

    identity_id: str
    key_id: str
    scope: str
    capabilities: tuple[str, ...] = ()


# ---------------------------------------------------------------------------
# Identity persona — IDENTITY-MODEL.md §7.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class IdentityPersona:
    """An optional public-facing persona or pseudonym."""

    persona_id: str
    display_name: str
    visibility: Visibility = Visibility.PUBLIC
    metadata: Mapping[str, str] = field(default_factory=dict)


# ---------------------------------------------------------------------------
# Identity lifecycle events — IDENTITY-LIFECYCLE.md §24.
# ---------------------------------------------------------------------------

class LifecycleEventType(str, Enum):
    IDENTITY_CREATED = "identity.created"
    IDENTITY_ACTIVATED = "identity.activated"
    KEY_CREATED = "key.created"
    KEY_ROTATED = "key.rotated"
    DELEGATION_CREATED = "delegation.created"
    DELEGATION_REVOKED = "delegation.revoked"
    IDENTITY_SUSPENDED = "identity.suspended"
    IDENTITY_REVOKED = "identity.revoked"
    IDENTITY_RECOVERED = "identity.recovered"
    IDENTITY_MIGRATED = "identity.migrated"
    IDENTITY_RETIRED = "identity.retired"


@dataclass(frozen=True)
class IdentityLifecycleRecord:
    """Auditable identity lifecycle event.

    Audit logs must not contain raw private keys or secret material
    (IDENTITY-LIFECYCLE.md §24).
    """

    event_id: str
    event_type: LifecycleEventType
    subject_id: str
    recorded_at: datetime
    reason: Optional[str] = None
    old_key_id: Optional[str] = None
    new_key_id: Optional[str] = None
    successor_id: Optional[str] = None

    def __post_init__(self) -> None:
        if self.recorded_at.tzinfo is None:
            raise ValidationError("recorded_at must be timezone-aware.")


# ---------------------------------------------------------------------------
# Master identity — IDENTITY-MODEL.md §5.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class MasterIdentity:
    """Operational representation of the owner's identity under a protocol generation.

    master_id uses prefix ``IMPRINT-M1-``.
    """

    master_id: str
    root_id: str
    generation: int = 1
    status: IdentityStatus = IdentityStatus.ACTIVE
    created_at: datetime = field(default_factory=_utc_now)
    personas: tuple[IdentityPersona, ...] = ()
    key_bindings: tuple[KeyBinding, ...] = ()
    successor_id: Optional[str] = None
    predecessor_id: Optional[str] = None
    metadata: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _validate_id(self.master_id, "IMPRINT-M1-")
        _validate_id(self.root_id, "IMPRINT-R-")
        if self.generation < 1:
            raise ValidationError("Identity generation must be >= 1.")
        if self.created_at.tzinfo is None:
            raise ValidationError("created_at must be timezone-aware.")
        if self.successor_id and self.successor_id == self.master_id:
            raise InvariantViolation("Identity cannot be its own successor.")
        if self.predecessor_id and self.predecessor_id == self.master_id:
            raise InvariantViolation("Identity cannot be its own predecessor.")


# ---------------------------------------------------------------------------
# Root identity — IDENTITY-MODEL.md §4.
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class RootIdentity:
    """Long-lived trust anchor.

    root_id uses prefix ``IMPRINT-R-``.
    The root SHALL NOT be stored as ordinary unencrypted project metadata
    when its representation contains private trust material.
    """

    root_id: str
    current_master_id: Optional[str] = None
    created_at: datetime = field(default_factory=_utc_now)
    status: IdentityStatus = IdentityStatus.ACTIVE
    recovery_reference: Optional[str] = None
    historical_master_ids: tuple[str, ...] = ()
    metadata: Mapping[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _validate_id(self.root_id, "IMPRINT-R-")
        if self.current_master_id:
            _validate_id(self.current_master_id, "IMPRINT-M1-")
        if self.created_at.tzinfo is None:
            raise ValidationError("created_at must be timezone-aware.")
