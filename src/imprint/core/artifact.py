"""IMPRINT-1 artifact-domain models.

Source: ARTIFACT-MODEL.md, IDENTITY-MODEL.md §11–§12, MANIFEST-SPEC.md §12–§14.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import re
from typing import Optional

from .exceptions import (
    ArtifactError,
    DuplicateIdentifierError,
    InvariantViolation,
    ValidationError,
)
from .identity import _validate_id

# SHA-256 hex digest format (MANIFEST-SPEC.md §15).
_SHA256_RE = re.compile(r"^[a-f0-9]{64}$")


# ---------------------------------------------------------------------------
# Artifact status — ARTIFACT-MODEL.md §2.
# ---------------------------------------------------------------------------

class ArtifactStatus(str, Enum):
    ACTIVE = "active"
    ARCHIVED = "archived"
    RETIRED = "retired"
    SUPERSEDED = "superseded"


# ---------------------------------------------------------------------------
# Artifact origin — ARTIFACT-MODEL.md §4.
# ---------------------------------------------------------------------------

class ArtifactOrigin(str, Enum):
    AUTHORED = "authored"
    IMPORTED = "imported"
    VENDORED = "vendored"
    GENERATED = "generated"
    DERIVED = "derived"
    COPIED = "copied"
    TRANSLATED = "translated"
    UNKNOWN = "unknown"


# ---------------------------------------------------------------------------
# Lineage type — IDENTITY-MODEL.md §12, IMPRINT-1-SPEC.md §21.
# ---------------------------------------------------------------------------

class LineageType(str, Enum):
    ORIGINAL = "original"
    CREATED = "created"
    RENAMED = "renamed"
    MOVED = "moved"
    COPIED = "copied"
    FORKED = "forked"
    REFACTORED = "refactored"
    TRANSLATED = "translated"
    GENERATED = "generated"
    DERIVED = "derived"
    MERGED = "merged"
    SPLIT = "split"
    MODIFIED = "modified"
    IMPORTED = "imported"
    VENDORED = "vendored"


# ---------------------------------------------------------------------------
# Artifact lineage event.
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class ArtifactLineageEvent:
    """A single recorded lineage relationship between artifacts.

    event_id uses prefix ``IMPRINT-L-``.
    """

    event_id: str
    lineage_type: LineageType
    source_artifact_id: str
    target_artifact_id: str
    recorded_at: datetime
    reason: Optional[str] = None

    def __post_init__(self) -> None:
        _validate_id(self.event_id, "IMPRINT-L-")
        if self.recorded_at.tzinfo is None:
            raise ValidationError("recorded_at must be timezone-aware.")
        # Self-reference cycle guard.
        if self.source_artifact_id == self.target_artifact_id:
            raise InvariantViolation(
                f"Lineage event {self.event_id!r} cannot reference the same "
                f"artifact as both source and target."
            )


# ---------------------------------------------------------------------------
# Artifact version — MANIFEST-SPEC.md §18, §12.
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class ArtifactVersion:
    """A specific immutable snapshot of an artifact.

    version_id uses prefix ``IMPRINT-V-``.
    artifact_id uses prefix ``IMPRINT-F-``.
    """

    version_id: str
    artifact_id: str
    content_digest: str
    path: str
    recorded_at: datetime
    size_bytes: Optional[int] = None
    digest_algorithm: str = "sha256"
    language_id: Optional[str] = None
    media_type: Optional[str] = None

    def __post_init__(self) -> None:
        _validate_id(self.version_id, "IMPRINT-V-")
        _validate_id(self.artifact_id, "IMPRINT-F-")
        if not _SHA256_RE.match(self.content_digest):
            raise ValidationError(
                f"Content digest must be 64-char lowercase hex, got: "
                f"{self.content_digest!r}"
            )
        if self.recorded_at.tzinfo is None:
            raise ValidationError("recorded_at must be timezone-aware.")
        # Validate safe path (no traversal).
        from imprint.utils.paths import validate_project_relative_path
        validate_project_relative_path(self.path)


# ---------------------------------------------------------------------------
# Artifact identity — IDENTITY-MODEL.md §11.
# ---------------------------------------------------------------------------

@dataclass
class ArtifactIdentity:
    """Logical artifact lineage — independent of path.

    artifact_id uses prefix ``IMPRINT-F-``.
    """

    artifact_id: str
    project_id: str
    status: ArtifactStatus = ArtifactStatus.ACTIVE
    origin: ArtifactOrigin = ArtifactOrigin.AUTHORED
    current_path: Optional[str] = None
    versions: list[ArtifactVersion] = field(default_factory=list)
    lineage_events: list[ArtifactLineageEvent] = field(default_factory=list)
    created_at: Optional[datetime] = None
    metadata: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _validate_id(self.artifact_id, "IMPRINT-F-")
        _validate_id(self.project_id, "IMPRINT-P-")

    # -- mutations ----------------------------------------------------------

    def add_version(self, version: ArtifactVersion) -> None:
        """Append a version, enforcing uniqueness on version_id."""
        if version.artifact_id != self.artifact_id:
            raise ArtifactError(
                f"Version {version.version_id!r} belongs to artifact "
                f"{version.artifact_id!r}, not {self.artifact_id!r}."
            )
        for existing in self.versions:
            if existing.version_id == version.version_id:
                raise DuplicateIdentifierError(
                    f"Version {version.version_id!r} already exists."
                )
        self.versions.append(version)
        self.current_path = version.path

    def add_lineage(self, event: ArtifactLineageEvent) -> None:
        """Record a lineage event, guarding against duplicate event IDs."""
        for existing in self.lineage_events:
            if existing.event_id == event.event_id:
                raise DuplicateIdentifierError(
                    f"Lineage event {event.event_id!r} already recorded."
                )
        self.lineage_events.append(event)

    @property
    def latest_version(self) -> Optional[ArtifactVersion]:
        """Return the most recently added version, or *None*."""
        return self.versions[-1] if self.versions else None
