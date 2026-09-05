"""IMPRINT-1 private registry — artifact versions and releases.

Source: REGISTRY-SPEC.md §10–§12, VERSIONING.md.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Optional

from imprint.core.artifact import ArtifactIdentity, ArtifactVersion
from imprint.core.exceptions import NotFoundError
from imprint.utils.time import utc_now
from imprint.vault.storage import VaultStorage


@dataclass
class ReleaseRecord:
    """Release record in private registry (REGISTRY-SPEC.md §12)."""

    release_id: str
    project_id: str
    version_tag: str
    manifest_id: str
    signature_id: str
    created_at: datetime = field(default_factory=utc_now)
    release_notes: Optional[str] = None
    artifacts: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        return {
            "release_id": self.release_id,
            "project_id": self.project_id,
            "version_tag": self.version_tag,
            "manifest_id": self.manifest_id,
            "signature_id": self.signature_id,
            "created_at": self.created_at.isoformat(),
            "release_notes": self.release_notes,
            "artifacts": self.artifacts,
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> ReleaseRecord:
        created_at_raw = data.get("created_at")
        created_at = datetime.fromisoformat(created_at_raw) if created_at_raw else utc_now()
        return cls(
            release_id=data["release_id"],
            project_id=data["project_id"],
            version_tag=data["version_tag"],
            manifest_id=data["manifest_id"],
            signature_id=data["signature_id"],
            created_at=created_at,
            release_notes=data.get("release_notes"),
            artifacts=data.get("artifacts", []),
        )


class VersionRegistry:
    """CRUD for artifact and version records in IMPRINT-PRIVATE/registry/."""

    def __init__(self, vault: VaultStorage) -> None:
        self._vault = vault

    def save_artifact(self, artifact: ArtifactIdentity) -> None:
        self._vault.write_json(
            f"artifacts/{artifact.artifact_id}.json",
            _artifact_to_dict(artifact),
        )

    def load_artifact(self, artifact_id: str) -> dict[str, Any]:
        try:
            return self._vault.read_json(f"artifacts/{artifact_id}.json")
        except Exception as exc:
            raise NotFoundError(f"Artifact {artifact_id!r} not found.") from exc

    def list_artifacts(self) -> list[str]:
        return self._vault.list_files("artifacts")

    def save_release(self, release: ReleaseRecord) -> None:
        self._vault.write_json(
            f"releases/{release.release_id}.json",
            release.to_dict(),
        )

    def load_release(self, release_id: str) -> ReleaseRecord:
        try:
            data = self._vault.read_json(f"releases/{release_id}.json")
            return ReleaseRecord.from_dict(data)
        except Exception as exc:
            raise NotFoundError(f"Release {release_id!r} not found.") from exc

    def list_releases(self) -> list[str]:
        return self._vault.list_files("releases")


def _artifact_to_dict(art: ArtifactIdentity) -> dict[str, Any]:
    return {
        "artifact_id": art.artifact_id,
        "project_id": art.project_id,
        "origin": art.origin.value,
        "status": art.status.value,
        "created_at": art.created_at.isoformat(),
        "versions": [
            {
                "version_id": v.version_id,
                "artifact_id": v.artifact_id,
                "content_digest": v.content_digest,
                "path": v.path,
                "timestamp": v.timestamp.isoformat(),
                "size_bytes": v.size_bytes,
            }
            for v in art.versions
        ],
        "lineage": [
            {
                "event_id": le.event_id,
                "lineage_type": le.lineage_type.value,
                "predecessor_version_id": le.predecessor_version_id,
                "successor_version_id": le.successor_version_id,
                "timestamp": le.timestamp.isoformat(),
            }
            for le in art.lineage
        ],
    }
