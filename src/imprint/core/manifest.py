"""IMPRINT-1 manifest-domain models.

Source: MANIFEST-SPEC.md §3–§28, CANONICALIZATION.md §18.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from enum import Enum
import re
from typing import Optional

from .exceptions import (
    DuplicateIdentifierError,
    ManifestError,
    ValidationError,
)
from .identity import _validate_id

_SHA256_RE = re.compile(r"^[a-f0-9]{64}$")


def _utc_now() -> datetime:
    return datetime.now(timezone.utc)


# ---------------------------------------------------------------------------
# Manifest type — MANIFEST-SPEC.md §3.
# ---------------------------------------------------------------------------

class ManifestType(str, Enum):
    PROJECT = "project"
    ARTIFACT = "artifact"
    RELEASE = "release"
    BUILD = "build"
    EVIDENCE = "evidence"


# ---------------------------------------------------------------------------
# Artifact inclusion policy — MANIFEST-SPEC.md §9.
# ---------------------------------------------------------------------------

class InclusionPolicy(str, Enum):
    ALL_TRACKED = "all_tracked"
    ALL_PROJECT_FILES = "all_project_files"
    EXPLICIT = "explicit"
    PROFILE_DEFAULT = "profile_default"
    GIT_INDEX = "git_index"
    RELEASE_SET = "release_set"


# ---------------------------------------------------------------------------
# Digest scope — MANIFEST-SPEC.md §16.
# ---------------------------------------------------------------------------

class DigestScope(str, Enum):
    RAW_BYTES = "raw_bytes"
    CANONICAL_TEXT = "canonical_text"
    CANONICAL_JSON = "canonical_json"
    CANONICAL_MANIFEST = "canonical_manifest"
    NORMALIZED_ARTIFACT = "normalized_artifact"


# ---------------------------------------------------------------------------
# Artifact binding within a manifest — MANIFEST-SPEC.md §12.
# ---------------------------------------------------------------------------

@dataclass(frozen=True, slots=True)
class ArtifactBinding:
    """Binds an artifact version to its digest in a manifest."""

    artifact_id: str
    version_id: str
    path: str
    content_digest: str
    digest_algorithm: str = "sha256"
    digest_scope: DigestScope = DigestScope.RAW_BYTES
    artifact_type: str = "source"
    media_type: Optional[str] = None
    size_bytes: Optional[int] = None
    language_id: Optional[str] = None
    fingerprint_ref: Optional[str] = None
    marker_ref: Optional[str] = None

    def __post_init__(self) -> None:
        _validate_id(self.artifact_id, "IMPRINT-F-")
        _validate_id(self.version_id, "IMPRINT-V-")
        if self.digest_algorithm != "sha256":
            raise ValidationError(
                f"Only 'sha256' digest algorithm is supported, got: "
                f"{self.digest_algorithm!r}"
            )
        if not _SHA256_RE.match(self.content_digest):
            raise ValidationError(
                f"Content digest must be 64-char lowercase hex, got: "
                f"{self.content_digest!r}"
            )
        # Safe path validation.
        from imprint.utils.paths import validate_project_relative_path
        validate_project_relative_path(self.path)


# ---------------------------------------------------------------------------
# Manifest — MANIFEST-SPEC.md §5.
# ---------------------------------------------------------------------------

@dataclass
class Manifest:
    """Central binding object for project snapshots.

    manifest_id uses prefix ``IMPRINT-MF-``.
    protocol must be ``IMPRINT-1``.
    """

    manifest_id: str
    manifest_type: ManifestType
    project_id: str
    protocol: str = "IMPRINT-1"
    schema_version: str = "1"
    created_at: datetime = field(default_factory=_utc_now)
    subject_id: Optional[str] = None
    policy_id: Optional[str] = None
    inclusion_policy: InclusionPolicy = InclusionPolicy.PROFILE_DEFAULT
    generator: Optional[str] = None
    artifacts: list[ArtifactBinding] = field(default_factory=list)
    fingerprint_refs: list[str] = field(default_factory=list)
    marker_refs: list[str] = field(default_factory=list)
    lineage_refs: list[str] = field(default_factory=list)
    provenance_refs: list[str] = field(default_factory=list)
    metadata: dict[str, str] = field(default_factory=dict)

    def __post_init__(self) -> None:
        _validate_id(self.manifest_id, "IMPRINT-MF-")
        _validate_id(self.project_id, "IMPRINT-P-")
        if self.protocol != "IMPRINT-1":
            raise ValidationError(
                f"Protocol must be 'IMPRINT-1', got: {self.protocol!r}"
            )
        if self.created_at.tzinfo is None:
            raise ValidationError("created_at must be timezone-aware.")
        # Check initial artifacts for duplicates
        seen: set[tuple[str, str]] = set()
        for b in self.artifacts:
            key = (b.artifact_id, b.version_id)
            if key in seen:
                raise DuplicateIdentifierError(
                    f"Duplicate artifact binding ({b.artifact_id}, {b.version_id}) in manifest."
                )
            seen.add(key)

    # -- mutations ----------------------------------------------------------

    def add_artifact(self, binding: ArtifactBinding) -> None:
        """Add an artifact binding, enforcing uniqueness on (artifact_id, version_id).

        Source: MANIFEST-SPEC.md §12 — duplicate guard.
        """
        key = (binding.artifact_id, binding.version_id)
        for existing in self.artifacts:
            if (existing.artifact_id, existing.version_id) == key:
                raise DuplicateIdentifierError(
                    f"Artifact binding ({binding.artifact_id}, {binding.version_id}) "
                    f"already present in manifest {self.manifest_id!r}."
                )
        self.artifacts.append(binding)

    def to_dict(self) -> dict:
        """Serialize to a dict suitable for canonicalization and JSON output."""
        return {
            "object_type": "imprint_manifest",
            "manifest_id": self.manifest_id,
            "protocol": self.protocol,
            "schema_version": self.schema_version,
            "manifest_type": self.manifest_type.value,
            "project_id": self.project_id,
            "created_at": self.created_at.isoformat(),
            "subject_id": self.subject_id,
            "policy_id": self.policy_id,
            "inclusion_policy": self.inclusion_policy.value,
            "generator": self.generator,
            "artifacts": [
                {
                    "artifact_id": a.artifact_id,
                    "version_id": a.version_id,
                    "path": a.path,
                    "artifact_type": a.artifact_type,
                    "media_type": a.media_type,
                    "size": a.size_bytes,
                    "digest": {
                        "algorithm": a.digest_algorithm,
                        "value": a.content_digest,
                        "scope": a.digest_scope.value,
                    },
                    "language": a.language_id,
                    "fingerprint_ref": a.fingerprint_ref,
                    "marker_ref": a.marker_ref,
                }
                for a in sorted(self.artifacts, key=lambda x: x.path)
            ],
            "fingerprint_refs": sorted(self.fingerprint_refs),
            "marker_refs": sorted(self.marker_refs),
            "lineage_refs": sorted(self.lineage_refs),
            "provenance_refs": sorted(self.provenance_refs),
            "metadata": dict(sorted(self.metadata.items())),
        }
